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
    private static final int LIMIT = 256;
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
    private final PairingGuard guard;
    private final TrustJournal journal;
    private volatile int servicePort;
    void servicePort(int port) { servicePort=port; }
    private final Map<String,Request> requests = new LinkedHashMap<>();
    private boolean restricted;
    PairingService(NodeIdentity identity,TlsSettings tls,Path root,Clock clock) throws IOException {
        this.identity=identity;this.tls=tls;this.clock=clock;trusted=new TrustedDevices(root);
        guard=new PairingGuard(root,clock);
        journal=new TrustJournal(root);
        policy=root.resolve("trusted-only.txt");
        if (Files.exists(policy)) {
            String value=Files.readString(policy).strip();
            if (!Set.of("true","false").contains(value)) throw new IOException("Invalid access policy");
            restricted=Boolean.parseBoolean(value);
        }
        if (restricted && !enabled()) throw new IOException("Trusted-only mode requires mutual TLS");
    }
    NodeIdentity identity(){return identity;}
    PairingGuard guard(){return guard;}
    synchronized void checkIdentity(String device,X509Certificate cert) throws CertificateEncodingException {
        String old=trusted.snapshot().get(device);
        if(old!=null && !old.equals(TrustedDevices.fingerprint(cert)))
            throw new IllegalArgumentException("Khóa thiết bị đã thay đổi. Hãy thu hồi bản cũ trước khi ghép lại.");
    }
    synchronized boolean trusted(String device,X509Certificate cert) throws CertificateEncodingException {
        return !journal.denies(TrustedDevices.fingerprint(cert)) && trusted.matches(UUID.fromString(device),cert);
    }
    synchronized void approveAutomatic(String device,X509Certificate cert,String endpoint,String generation) throws Exception {
        checkIdentity(device,cert);
        trusted.approve(UUID.fromString(device),cert);
        journal.put(new TrustJournal.Grant(device,endpoint,TrustedDevices.fingerprint(cert),generation,"ACTIVE"));
    }
    boolean enabled() { return tls!=null && tls.requireClientCertificate(); }
    private void requireTls() {
        if (!enabled()) throw new IllegalArgumentException("Ghép nối cần HTTPS và mTLS. Hãy cấu hình chứng thư hai máy.");
    }
    static X509Certificate certificate(HttpsExchange exchange) throws SSLPeerUnverifiedException {
        return (X509Certificate)exchange.getSSLSession().getPeerCertificates()[0];
    }
    boolean allowed(com.sun.net.httpserver.HttpExchange exchange) {
        TrustJournal.Grant grant;
        try {
            synchronized(this) {
                if(!restricted) {
                    if(exchange instanceof HttpsExchange secure) {
                        try {if(journal.denies(TrustedDevices.fingerprint(certificate(secure))))return false;}
                        catch(SSLPeerUnverifiedException optionalClientCertificate){return true;}
                    }
                    return true;
                }
                if(!(exchange instanceof HttpsExchange secure))return false;
                var cert=certificate(secure);String pin=TrustedDevices.fingerprint(cert);
                if(journal.denies(pin) || !trusted.contains(cert))return false;
                grant=journal.snapshot().stream().filter(g->g.state().equals("ACTIVE") && g.fingerprint().equals(pin)).findFirst().orElse(null);
                if(grant==null || grant.endpoint().isEmpty())return false;
            }
            String nonce=UUID.randomUUID().toString();
            var response=call(grant.endpoint(),"access",Map.of("target",grant.device(),"device",identity.deviceId.toString(),
                    "generation",grant.generation(),"challenge",nonce));
            if(!grant.fingerprint().equals(TrustedDevices.fingerprint(response.certificate())) ||
                    !"ACTIVE".equals(response.values().get("state")) || !nonce.equals(response.values().get("challenge")))return false;
            synchronized(this) {
                return grant.equals(journal.get(grant.device())) && !journal.denies(grant.fingerprint()) &&
                        trusted.snapshot().containsValue(grant.fingerprint());
            }
        }catch(Exception denied){return false;}
    }
    synchronized void verifyServer(String url,X509Certificate certificate) throws IOException {
        try {
            if(journal.denies(TrustedDevices.fingerprint(certificate)))throw new IOException("Quyền của nguồn đã bị thu hồi");
        }catch(CertificateEncodingException invalid){throw new IOException("Không kiểm tra được chứng thư nguồn",invalid);}
        if(!restricted)return;
        var uri=URI.create(url);
        String endpoint=uri.getScheme()+"://"+uri.getRawAuthority();
        var grant=journal.snapshot().stream().filter(g->g.state().equals("ACTIVE") && g.endpoint().equals(endpoint)).findFirst().orElse(null);
        try {
            if(grant==null || !grant.fingerprint().equals(TrustedDevices.fingerprint(certificate)) ||
                    journal.denies(grant.fingerprint()) || !trusted.matches(UUID.fromString(grant.device()),certificate))
                throw new IOException("Khóa hoặc quyền của nguồn không khớp. Hãy kiểm tra ghép nối.");
        }catch(CertificateEncodingException invalid){throw new IOException("Không kiểm tra được khóa nguồn",invalid);}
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
        expire();
        requests.values().removeIf(r->!r.state.equals("PENDING") && clock.millis()-r.expires>=600_000);
        if(requests.values().stream().filter(r->r.state.equals("PENDING")).count()>=32)
            throw new PairingGuard.Limited(30_000);
        // Persistent replay IDs and per-peer/global quotas bound recent request admission.
        if (requests.size()>=LIMIT) throw new IllegalArgumentException("Đã đạt giới hạn yêu cầu phiên này. Hãy khởi động lại sau khi xử lý.");
    }
    private Map<String,String> local() {
        return Map.of("device",identity.deviceId.toString(),"instance",identity.instanceId.toString(),"name",identity.name(),"port",Integer.toString(servicePort));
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
        if(operation.equals("access")) {
            if(!identity.deviceId.toString().equals(required(form,"target")))throw new IllegalArgumentException("Sai máy nhận");
            String device=UUID.fromString(required(form,"device")).toString();
            var grant=journal.get(device);
            String state="REVOKED";
            if(grant!=null && grant.state().equals("ACTIVE") &&
                    grant.generation().equals(required(form,"generation")) &&
                    grant.fingerprint().equals(TrustedDevices.fingerprint(cert)) &&
                    !journal.denies(grant.fingerprint()) && trusted.matches(UUID.fromString(device),cert))state="ACTIVE";
            return Map.of("state",state,"challenge",UUID.fromString(required(form,"challenge")).toString());
        }
        if(operation.equals("revoke")) {
            if(!identity.deviceId.toString().equals(required(form,"target")))throw new IllegalArgumentException("Sai máy nhận");
            String device=UUID.fromString(required(form,"device")).toString();
            var grant=journal.get(device);
            if(grant==null || !grant.fingerprint().equals(TrustedDevices.fingerprint(cert)))
                throw new IllegalArgumentException("Không có quan hệ tin cậy khớp khóa");
            if(!grant.generation().equals(required(form,"generation")))
                return Map.of("state","SUPERSEDED");
            journal.put(new TrustJournal.Grant(device,grant.endpoint(),grant.fingerprint(),grant.generation(),"REVOKED"));
            trusted.revoke(UUID.fromString(device));
            for(Request r:requests.values())if(r.device.equals(device))r.state="REVOKED";
            return Map.of("state","REVOKED");
        }
        if(operation.equals("request")) {
            capacity();
            String id=UUID.fromString(required(form,"request")).toString();
            UUID.fromString(required(form,"device"));UUID.fromString(required(form,"instance"));
            String name=NodeIdentity.validate(required(form,"name"));
            guard.request(TrustedDevices.fingerprint(cert),id);
            if(requests.containsKey(id))throw new IllegalArgumentException("Yêu cầu đã tồn tại");
            // Client supplies a nonce, not the confirmation code. Fresh receiver state is mandatory.
            String code=String.format(Locale.ROOT,"%06d",RANDOM.nextInt(1_000_000));
            Request r=new Request(id,code,form.get("device"),form.get("instance"),name,callback(form),cert,clock.millis()+TTL,true);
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
    private static String callback(Map<String,String> form) {
        if(!form.containsKey("_remoteAddress") || !form.containsKey("port"))return "";
        int port=Integer.parseInt(form.get("port"));
        if(port<1 || port>65535)throw new IllegalArgumentException("Cổng đối tác không hợp lệ");
        return Wire.peer("https://"+form.get("_remoteAddress")+":"+port);
    }
    void begin(String endpoint) throws IOException {
        requireTls();
        String id=UUID.randomUUID().toString();
        synchronized(this) {
            capacity();
            guard.request("out-"+Integer.toUnsignedString(endpoint.hashCode()),id);
        }
        var form=new HashMap<>(local());form.put("request",id);
        Reply reply=call(endpoint,"request",form);
        String device=UUID.fromString(required(reply.values,"device")).toString();
        String instance=UUID.fromString(required(reply.values,"instance")).toString();
        String code=required(reply.values,"code");
        if(!code.matches("[0-9]{6}") || !id.equals(reply.values.get("request")))throw new IOException("Invalid pairing response");
        String name=NodeIdentity.validate(required(reply.values,"name"));
        synchronized(this) {
            capacity();
            requests.put(id,new Request(id,code,device,instance,name,Wire.peer(endpoint),reply.certificate,clock.millis()+TTL,false));
        }
    }
    synchronized void decide(String id,String code,boolean accept) throws IOException,CertificateException {
        expire();Request r=requests.get(id);
        if(r==null || !r.incoming || !r.state.equals("PENDING"))throw new IllegalArgumentException("Yêu cầu đã xử lý hoặc hết hạn");
        if(!accept){r.state="REJECTED";return;}
        String pin=TrustedDevices.fingerprint(r.certificate);
        guard.check(pin);
        r.attempts++;
        if(!MessageDigest.isEqual(r.code.getBytes(StandardCharsets.US_ASCII),code.getBytes(StandardCharsets.US_ASCII))) {
            if(guard.failure(pin) || r.attempts>=3)r.state="REJECTED";
            throw new IllegalArgumentException("Mã không khớp. Tối đa ba lần thử.");
        }
        String old=trusted.snapshot().get(r.device);
        if(old!=null && !old.equals(TrustedDevices.fingerprint(r.certificate)))
            throw new IllegalArgumentException("Khóa đã thay đổi. Hủy tin cậy cũ trước khi ghép lại.");
        trusted.approve(UUID.fromString(r.device),r.certificate);
        journal.put(new TrustJournal.Grant(r.device,r.endpoint,pin,r.id,"ACTIVE"));
        guard.success(pin);r.state="ACCEPTED";
    }
    void poll(String id) throws IOException,CertificateException {
        Request r;
        synchronized(this) {
            expire();r=requests.get(id);
            if(r==null || r.incoming || !r.state.equals("PENDING"))throw new IllegalArgumentException("Yêu cầu không còn chờ");
        }
        Reply reply=call(r.endpoint,"status",Map.of("request",id,"instance",identity.instanceId.toString()));
        if(!MessageDigest.isEqual(r.certificate.getPublicKey().getEncoded(),reply.certificate.getPublicKey().getEncoded()) ||
                !r.device.equals(reply.values.get("device")) || !r.instance.equals(reply.values.get("instance")))
            throw new IllegalArgumentException("Danh tính máy nhận đã thay đổi");
        synchronized(this) {
        expire();
        if(!r.state.equals("PENDING"))throw new IllegalArgumentException("Yêu cầu đã thay đổi trong khi kết nối");
        String state=required(reply.values,"state");
        if(state.equals("ACCEPTED")) {
            String old=trusted.snapshot().get(r.device);
            if(old!=null && !old.equals(TrustedDevices.fingerprint(r.certificate)))
                throw new IllegalArgumentException("Khóa đã thay đổi. Hủy tin cậy cũ trước khi ghép lại.");
            trusted.approve(UUID.fromString(r.device),r.certificate);
            journal.put(new TrustJournal.Grant(r.device,r.endpoint,TrustedDevices.fingerprint(r.certificate),r.id,"ACTIVE"));
        }
        if(!Set.of("PENDING","ACCEPTED","REJECTED","EXPIRED").contains(state))throw new IOException("Invalid state");
        r.state=state;
        }
    }
    synchronized void revoke(String device) throws IOException {
        UUID.fromString(device);
        var grant=journal.get(device);
        String pin=trusted.snapshot().get(device);
        if(grant!=null) {
            journal.put(new TrustJournal.Grant(device,grant.endpoint(),grant.fingerprint(),grant.generation(),
                    grant.endpoint().isEmpty()?"REVOKED":"PENDING"));
        } else if(pin!=null) {
            journal.put(new TrustJournal.Grant(device,"",pin,UUID.randomUUID().toString(),"REVOKED"));
        }
        trusted.revoke(UUID.fromString(device));
        for(Request r:requests.values())if(r.device.equals(device))r.state="REVOKED";
    }
    void retryRevocations() {
        List<TrustJournal.Grant> pending;
        synchronized(this) {pending=journal.snapshot().stream().filter(g->g.state().equals("PENDING")).limit(2).toList();}
        for(var grant:pending) {
            try {
                var response=call(grant.endpoint(),"revoke",Map.of("target",grant.device(),
                        "device",identity.deviceId.toString(),"generation",grant.generation()));
                if(!grant.fingerprint().equals(TrustedDevices.fingerprint(response.certificate())))continue;
                if(!Set.of("REVOKED","SUPERSEDED").contains(response.values().get("state")))continue;
                synchronized(this) {
                    var current=journal.get(grant.device());
                    if(current!=null && current.equals(grant))
                        journal.put(new TrustJournal.Grant(grant.device(),grant.endpoint(),grant.fingerprint(),grant.generation(),"REVOKED"));
                }
            } catch(Exception unavailable) {
                // Durable outbox remains pending. No credentials or message bodies enter logs.
            }
        }
    }
    synchronized Map<String,Object> snapshot() throws CertificateEncodingException {
        expire();var rows=new ArrayList<Map<String,Object>>();
        for(Request r:requests.values()) {
            var row=new LinkedHashMap<String,Object>();
            row.put("id",r.id);row.put("device",r.device);row.put("name",r.name);row.put("instance",r.instance);
            row.put("fingerprint",TrustedDevices.fingerprint(r.certificate));row.put("state",r.state);
            row.put("incoming",r.incoming);row.put("expires",r.expires);
            String pin=TrustedDevices.fingerprint(r.certificate);
            row.put("remainingAttempts",Math.min(3-r.attempts,guard.remaining(pin)));
            row.put("lockedUntil",guard.lockedUntil(pin));
            // Code exists only in local authenticated response while pending, never in events.
            if(r.state.equals("PENDING"))row.put("code",r.code);
            rows.add(row);
        }
        return Map.of("enabled",enabled(),"restricted",restricted,"trusted",trusted.snapshot(),"requests",rows,"revocations",journal.snapshot().stream().filter(g->!g.state().equals("ACTIVE")).map(g->Map.of("device",g.device(),"state",g.state(),"endpoint",g.endpoint())).toList(),"serverTime",clock.millis(),"locks",guard.locks());
    }
    private static String required(Map<String,String> form,String key) {
        String value=form.get(key);if(value==null || value.isBlank())throw new IllegalArgumentException("Missing "+key);return value;
    }
}
