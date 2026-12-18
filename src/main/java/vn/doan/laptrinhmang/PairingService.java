package vn.doan.laptrinhmang;

import java.io.*;
import com.sun.net.httpserver.HttpsExchange;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.security.cert.*;
import java.time.Clock;
import java.util.*;
import javax.net.ssl.*;

/** Pairing runs only through mutually authenticated TLS. All decisions are local-admin actions. */
final class PairingService {
    private static final long TTL = 120_000;
    private static final int LIMIT = 64;
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final class Request {
        final String id, code, device, instance, name, endpoint;
        final X509Certificate certificate;
        final long expires;
        final boolean incoming;
        String state = "PENDING";
        int attempts;
        Request(String id,String code,String device,String instance,String name,String endpoint,
                X509Certificate certificate,long expires,boolean incoming) {
            this.id=id;this.code=code;this.device=device;this.instance=instance;this.name=name;
            this.endpoint=endpoint;this.certificate=certificate;this.expires=expires;this.incoming=incoming;
        }
    }
    private final NodeIdentity identity;
    private final TlsSettings tls;
    private final TrustedDevices trusted;
    private final Clock clock;
    private final Path policy;
    private final Map<String,Request> requests = new LinkedHashMap<>();
    private boolean restricted;
    PairingService(NodeIdentity identity,TlsSettings tls,Path root,Clock clock) throws IOException {
        this.identity=identity;this.tls=tls;this.clock=clock;trusted=new TrustedDevices(root);
        policy=root.resolve("trusted-only.txt");
        if (Files.exists(policy)) {
            String value=Files.readString(policy).strip();
            if (!Set.of("true","false").contains(value)) throw new IOException("Invalid access policy");
            restricted=Boolean.parseBoolean(value);
        }
        if (restricted && !enabled()) throw new IOException("Trusted-only mode requires mutual TLS");
    }
    boolean enabled() { return tls!=null && tls.requireClientCertificate(); }
    private void requireTls() {
        if (!enabled()) throw new IllegalArgumentException("Ghép nối cần HTTPS và mTLS. Hãy cấu hình chứng thư hai máy.");
    }
    static X509Certificate certificate(HttpsExchange exchange) throws SSLPeerUnverifiedException {
        return (X509Certificate)exchange.getSSLSession().getPeerCertificates()[0];
    }
    synchronized boolean allowed(com.sun.net.httpserver.HttpExchange exchange) {
        if (!restricted) return true;
        if (!(exchange instanceof HttpsExchange secure)) return false;
        try { return trusted.contains(certificate(secure)); }
        catch (Exception invalid) { return false; }
    }
    synchronized void restrict(boolean enabled) throws IOException {
        if (enabled) requireTls();
        Wire.atomicWrite(policy,Boolean.toString(enabled).getBytes(StandardCharsets.US_ASCII));
        restricted=enabled;
    }
    private void expire() {
        for (Request r:requests.values())
            if (r.state.equals("PENDING") && clock.millis()>=r.expires) r.state="EXPIRED";
    }
    private void capacity() {
        // Keep processed IDs until restart so they cannot be submitted again within this process.
        if (requests.size()>=LIMIT) throw new IllegalArgumentException("Đã đạt giới hạn yêu cầu phiên này. Hãy khởi động lại sau khi xử lý.");
    }
    private Map<String,String> local() {
        return Map.of("device",identity.deviceId.toString(),"instance",identity.instanceId.toString(),"name",identity.name());
    }
    private static String encode(Map<String,String> values) {
        var encoded=new StringJoiner("&");
        values.forEach((k,v)->encoded.add(URLEncoder.encode(k,StandardCharsets.UTF_8)+"="+URLEncoder.encode(v,StandardCharsets.UTF_8)));
        return encoded.toString();
    }
    private record Reply(Map<String,String> values,X509Certificate certificate) {}
    private Reply call(String endpoint,String operation,Map<String,String> values) throws IOException {
        requireTls();
        String peer=Wire.peer(endpoint);
        if (!peer.startsWith("https://")) throw new IllegalArgumentException("Ghép nối cần địa chỉ https://");
        var connection=(HttpsURLConnection)URI.create(peer+"/peer/pair/"+operation).toURL().openConnection();
        connection.setSSLSocketFactory(tls.context().getSocketFactory());
        connection.setConnectTimeout(2500);connection.setReadTimeout(4000);connection.setInstanceFollowRedirects(false);
        connection.setRequestMethod("POST");connection.setDoOutput(true);
        connection.setRequestProperty("Content-Type","application/x-www-form-urlencoded");
        try {
            try(var body=connection.getOutputStream()){body.write(encode(values).getBytes(StandardCharsets.UTF_8));}
            if(connection.getResponseCode()!=200) throw new IOException("Peer từ chối ghép nối: HTTP "+connection.getResponseCode());
            X509Certificate cert=(X509Certificate)connection.getServerCertificates()[0];
            byte[] data;
            try(var body=connection.getInputStream()){data=body.readNBytes(8193);}
            if(data.length>8192)throw new IOException("Pair response too large");
            return new Reply(Wire.form(new String(data,StandardCharsets.UTF_8)),cert);
        } finally {connection.disconnect();}
    }
    synchronized Map<String,String> receive(String operation,Map<String,String> form,X509Certificate cert)
            throws IOException,CertificateException {
        requireTls();expire();cert.checkValidity();
        if(operation.equals("request")) {
            capacity();
            String id=UUID.fromString(required(form,"request")).toString();
            UUID.fromString(required(form,"device"));UUID.fromString(required(form,"instance"));
            String name=NodeIdentity.validate(required(form,"name"));
            if(requests.containsKey(id))throw new IllegalArgumentException("Yêu cầu đã tồn tại");
            // Client supplies a nonce, not the confirmation code. Fresh receiver state is mandatory.
            String code=String.format(Locale.ROOT,"%06d",RANDOM.nextInt(1_000_000));
            Request r=new Request(id,code,form.get("device"),form.get("instance"),name,"",cert,clock.millis()+TTL,true);
            requests.put(id,r);
            var result=new HashMap<>(local());result.put("request",id);result.put("code",code);
            result.put("expires",Long.toString(r.expires));return result;
        }
        if (!operation.equals("status")) throw new IllegalArgumentException("Unknown pairing operation");
        Request r=requests.get(required(form,"request"));
        if(r==null || !r.incoming || !MessageDigest.isEqual(r.certificate.getPublicKey().getEncoded(),cert.getPublicKey().getEncoded()))
            throw new IllegalArgumentException("Yêu cầu không hợp lệ");
        if(!r.instance.equals(required(form,"instance")))throw new IllegalArgumentException("Sai phiên");
        return Map.of("state",r.state,"device",identity.deviceId.toString(),"instance",identity.instanceId.toString());
    }
    synchronized void begin(String endpoint) throws IOException {
        requireTls();capacity();
        String id=UUID.randomUUID().toString();
        var form=new HashMap<>(local());form.put("request",id);
        Reply reply=call(endpoint,"request",form);
        String device=UUID.fromString(required(reply.values,"device")).toString();
        String instance=UUID.fromString(required(reply.values,"instance")).toString();
        String code=required(reply.values,"code");
        if(!code.matches("[0-9]{6}") || !id.equals(reply.values.get("request")))throw new IOException("Invalid pairing response");
        String name=NodeIdentity.validate(required(reply.values,"name"));
        requests.put(id,new Request(id,code,device,instance,name,Wire.peer(endpoint),reply.certificate,clock.millis()+TTL,false));
    }
    synchronized void decide(String id,String code,boolean accept) throws IOException,CertificateException {
        expire();Request r=requests.get(id);
        if(r==null || !r.incoming || !r.state.equals("PENDING"))throw new IllegalArgumentException("Yêu cầu đã xử lý hoặc hết hạn");
        if(!accept){r.state="REJECTED";return;}
        r.attempts++;
        if(!MessageDigest.isEqual(r.code.getBytes(StandardCharsets.US_ASCII),code.getBytes(StandardCharsets.US_ASCII))) {
            if(r.attempts>=3)r.state="REJECTED";
            throw new IllegalArgumentException("Mã không khớp. Tối đa ba lần thử.");
        }
        String old=trusted.snapshot().get(r.device);
        if(old!=null && !old.equals(TrustedDevices.fingerprint(r.certificate)))
            throw new IllegalArgumentException("Khóa đã thay đổi. Hủy tin cậy cũ trước khi ghép lại.");
        trusted.approve(UUID.fromString(r.device),r.certificate);r.state="ACCEPTED";
    }
    synchronized void poll(String id) throws IOException,CertificateException {
        expire();Request r=requests.get(id);
        if(r==null || r.incoming || !r.state.equals("PENDING"))throw new IllegalArgumentException("Yêu cầu không còn chờ");
        Reply reply=call(r.endpoint,"status",Map.of("request",id,"instance",identity.instanceId.toString()));
        if(!MessageDigest.isEqual(r.certificate.getPublicKey().getEncoded(),reply.certificate.getPublicKey().getEncoded()) ||
                !r.device.equals(reply.values.get("device")) || !r.instance.equals(reply.values.get("instance")))
            throw new IllegalArgumentException("Danh tính máy nhận đã thay đổi");
        String state=required(reply.values,"state");
        if(state.equals("ACCEPTED")) {
            String old=trusted.snapshot().get(r.device);
            if(old!=null && !old.equals(TrustedDevices.fingerprint(r.certificate)))
                throw new IllegalArgumentException("Khóa đã thay đổi. Hủy tin cậy cũ trước khi ghép lại.");
            trusted.approve(UUID.fromString(r.device),r.certificate);
        }
        if(!Set.of("PENDING","ACCEPTED","REJECTED","EXPIRED").contains(state))throw new IOException("Invalid state");
        r.state=state;
    }
    synchronized void revoke(String device) throws IOException {
        trusted.revoke(UUID.fromString(device));
        for(Request r:requests.values())if(r.device.equals(device))r.state="REVOKED";
    }
    synchronized Map<String,Object> snapshot() throws CertificateEncodingException {
        expire();var rows=new ArrayList<Map<String,Object>>();
        for(Request r:requests.values()) {
            var row=new LinkedHashMap<String,Object>();
            row.put("id",r.id);row.put("device",r.device);row.put("name",r.name);row.put("instance",r.instance);
            row.put("fingerprint",TrustedDevices.fingerprint(r.certificate));row.put("state",r.state);
            row.put("incoming",r.incoming);row.put("expires",r.expires);
            // Code exists only in local authenticated response while pending, never in events.
            if(r.state.equals("PENDING"))row.put("code",r.code);
            rows.add(row);
        }
        return Map.of("enabled",enabled(),"restricted",restricted,"trusted",trusted.snapshot(),"requests",rows);
    }
    private static String required(Map<String,String> form,String key) {
        String value=form.get(key);if(value==null || value.isBlank())throw new IllegalArgumentException("Missing "+key);return value;
    }
}
