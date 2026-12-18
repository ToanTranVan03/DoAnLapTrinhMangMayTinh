package vn.doan.laptrinhmang;

import com.sun.net.httpserver.*;
import java.io.*;
import java.math.BigInteger;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.security.cert.*;
import java.time.Clock;
import java.util.*;
import java.util.concurrent.*;
import org.bouncycastle.crypto.CryptoException;
import org.bouncycastle.crypto.agreement.jpake.*;

/** J-PAKE authenticates public certificate bindings before ordinary mTLS is enabled. */
final class PakeService implements AutoCloseable {
    private record Peer(String device,String instance,String name,X509Certificate certificate,int port) {}
    private static final class Session {
        final String id,remoteAddress,callback;
        final long expires;
        final boolean incoming;
        Peer peer;
        String code,attempt="",state="PENDING",reason="";
        JPAKEParticipant participant;
        JPAKERound1Payload roundOne;
        BigInteger key;
        int failures;
        Session(String id,String address,String callback,Peer peer,String code,long expires,boolean incoming) {
            this.id=id;remoteAddress=address;this.callback=callback;this.peer=peer;this.code=code;
            this.expires=expires;this.incoming=incoming;
        }
        void clearAttempt(){participant=null;roundOne=null;key=null;}
    }
    private final AutoIdentity automatic;
    private final PairingService pairing;
    private final NodeIdentity identity;
    private final PairingGuard guard;
    private final Clock clock=Clock.systemUTC();
    private final int securePort,bootstrapPort;
    private final HttpServer server;
    private final ExecutorService workers;
    private final Map<String,Session> sessions=new LinkedHashMap<>();
    PakeService(String bind,int securePort,int bootstrapPort,AutoIdentity automatic,PairingService pairing) throws IOException {
        this.automatic=automatic;this.pairing=pairing;identity=pairing.identity();guard=pairing.guard();
        this.securePort=securePort;this.bootstrapPort=bootstrapPort;
        server=HttpServer.create(new InetSocketAddress(bind,bootstrapPort),16);
        workers=new ThreadPoolExecutor(2,4,30,TimeUnit.SECONDS,new ArrayBlockingQueue<>(16),
                Thread.ofPlatform().daemon().name("jpake-",0).factory(),new ThreadPoolExecutor.AbortPolicy());
        server.setExecutor(workers);server.createContext("/bootstrap/",this::handle);
    }
    void start(){server.start();}
    private Map<String,String> local(String id) throws CertificateEncodingException {
        return Map.of("request",id,"device",identity.deviceId.toString(),"instance",identity.instanceId.toString(),
                "name",identity.name(),"cert",Base64.getEncoder().encodeToString(automatic.certificate.getEncoded()),
                "port",Integer.toString(securePort),"bootstrap",Integer.toString(bootstrapPort));
    }
    private static int port(Map<String,String> values,String key) {
        int value=Integer.parseInt(required(values,key));
        if(value<1 || value>65535)throw new IllegalArgumentException("Cổng không hợp lệ");
        return value;
    }
    private Peer peer(Map<String,String> values,String address) throws Exception {
        String device=UUID.fromString(required(values,"device")).toString();
        String instance=UUID.fromString(required(values,"instance")).toString();
        String encoded=required(values,"cert");
        if(encoded.length()>8192)throw new IllegalArgumentException("Chứng thư quá lớn");
        byte[] bytes=Base64.getDecoder().decode(encoded);
        X509Certificate cert=(X509Certificate)CertificateFactory.getInstance("X.509")
                .generateCertificate(new ByteArrayInputStream(bytes));
        cert.checkValidity();cert.verify(cert.getPublicKey());
        var names=cert.getSubjectAlternativeNames();
        if(names==null || names.stream().noneMatch(n->n.get(0).equals(7) && address.equals(n.get(1))))
            throw new IllegalArgumentException("Chứng thư chưa khớp IP LAN. Hãy khởi động lại node sau khi kết nối Wi-Fi.");
        if(!cert.getIssuerX500Principal().equals(cert.getSubjectX500Principal()))
            throw new IllegalArgumentException("Bootstrap cần chứng thư riêng tự ký");
        if(device.equals(identity.deviceId.toString()) ||
                TrustedDevices.fingerprint(cert).equals(TrustedDevices.fingerprint(automatic.certificate)))
            throw new IllegalArgumentException("Thiết bị trùng danh tính. Mỗi node cần kho riêng.");
        pairing.checkIdentity(device,cert);
        guard.check("pake-"+TrustedDevices.fingerprint(cert));
        return new Peer(device,instance,NodeIdentity.validate(required(values,"name")),cert,port(values,"port"));
    }
    private String participantId(Session session,boolean own) throws CertificateEncodingException {
        String device=own?identity.deviceId.toString():session.peer.device;
        String instance=own?identity.instanceId.toString():session.peer.instance;
        X509Certificate cert=own?automatic.certificate:session.peer.certificate;
        return "LAN-PAIR/1:"+session.id+":"+session.attempt+":"+device+":"+instance+":"+TrustedDevices.fingerprint(cert);
    }
    private JPAKEParticipant participant(Session session,String code) throws CertificateEncodingException {
        char[] password=code.toCharArray();
        try{return new JPAKEParticipant(participantId(session,true),password,JPAKEPrimeOrderGroups.NIST_3072);}
        finally{Arrays.fill(password,'\0');}
    }
    private static String endpoint(String host,int port,String scheme) {
        return scheme+"://"+(host.contains(":")?"["+host+"]":host)+":"+port;
    }
    private synchronized void prune() {
        for(Session session:sessions.values())synchronized(session){
            if(session.state.equals("PENDING") && clock.millis()>=session.expires) {
                session.state="EXPIRED";session.code="";session.clearAttempt();
            }
        }
        sessions.values().removeIf(s->clock.millis()-s.expires>=600_000);
    }
    private synchronized void add(Session session) {
        prune();
        if(sessions.size()>=64)throw new PairingGuard.Limited(60_000);
        sessions.put(session.id,session);
    }
    private synchronized Session get(String id) {
        prune();Session session=sessions.get(id);
        if(session==null)throw new IllegalArgumentException("Yêu cầu không tồn tại hoặc đã hết hạn");
        return session;
    }
    private void pending(Session session) throws CertificateEncodingException {
        if(!session.state.equals("PENDING") || clock.millis()>=session.expires)
            throw new IllegalArgumentException("Yêu cầu đã xử lý hoặc hết hạn");
        guard.check("pake-"+TrustedDevices.fingerprint(session.peer.certificate));
    }
    void begin(String secureEndpoint) throws Exception {
        String peerUrl=Wire.peer(secureEndpoint);var uri=URI.create(peerUrl);
        if(!uri.getScheme().equals("https") || uri.getPort()>55535)
            throw new IllegalArgumentException("Chọn thiết bị HTTPS hợp lệ trong LAN");
        String id=UUID.randomUUID().toString();
        String code=String.format(Locale.ROOT,"%06d",new SecureRandom().nextInt(1_000_000));
        String address=Arrays.stream(InetAddress.getAllByName(uri.getHost())).filter(Inet4Address.class::isInstance)
                .findFirst().orElseThrow(()->new IOException("Cần địa chỉ IPv4 LAN")).getHostAddress();
        String callback=endpoint(address,uri.getPort()+10000,"http");
        guard.request("pake-out-"+uri.getHost(),id);
        Map<String,String> reply=PakeWire.call(callback,"hello",local(id));
        Peer remote=peer(reply,address);
        if(!id.equals(reply.get("request")) || remote.port!=uri.getPort())
            throw new IllegalArgumentException("Danh tính phản hồi không khớp");
        add(new Session(id,address,callback,remote,code,clock.millis()+120_000,false));
    }
    void decide(String id,String code,boolean accept) throws Exception {
        Session session=get(id);
        synchronized(session) {
            pending(session);
            if(!session.incoming)throw new IllegalArgumentException("Chỉ máy nhận được xác nhận");
            if(!accept) {
                PakeWire.call(session.callback,"reject",Map.of("request",id,"targetInstance",session.peer.instance));
                session.state="REJECTED";session.code="";return;
            }
            if(!code.matches("[0-9]{6}"))throw new IllegalArgumentException("Nhập đúng 6 chữ số từ máy gửi");
            Map<String,String> round=PakeWire.call(session.callback,"prepare",
                    Map.of("request",id,"targetInstance",session.peer.instance));
            session.attempt=UUID.fromString(required(round,"attempt")).toString();
            JPAKERound1Payload remoteOne=PakeWire.one(required(round,"one"));
            if(!remoteOne.getParticipantId().equals(participantId(session,false)))
                throw new IllegalArgumentException("Danh tính J-PAKE không khớp");
            session.participant=participant(session,code);
            JPAKERound1Payload ownOne=session.participant.createRound1PayloadToSend();
            session.participant.validateRound1PayloadReceived(remoteOne);
            JPAKERound2Payload ownTwo=session.participant.createRound2PayloadToSend();
            var second=PakeWire.call(session.callback,"advance",Map.of("request",id,"attempt",session.attempt,
                    "one",PakeWire.one(ownOne),"two",PakeWire.two(ownTwo),"targetInstance",session.peer.instance));
            session.participant.validateRound2PayloadReceived(PakeWire.two(required(second,"two")));
            session.key=session.participant.calculateKeyingMaterial();
            JPAKERound3Payload confirmation=session.participant.createRound3PayloadToSend(session.key);
            boolean confirmed=true;
            try {session.participant.validateRound3PayloadReceived(PakeWire.three(required(second,"three")),session.key);}
            catch(CryptoException mismatch){confirmed=false;}
            try {
                PakeWire.call(session.callback,"finish",Map.of("request",id,"attempt",session.attempt,
                        "three",PakeWire.three(confirmation),"targetInstance",session.peer.instance));
            } catch(IOException mismatch) {
                fail(session);throw new IllegalArgumentException("Mã không khớp hoặc xác nhận bị gián đoạn");
            }
            if(!confirmed){fail(session);throw new IllegalArgumentException("Mã xác nhận không khớp");}
            grant(session);session.state="ACCEPTED";session.code="";session.clearAttempt();
        }
    }
    private void grant(Session session) throws Exception {
        pairing.checkIdentity(session.peer.device,session.peer.certificate);
        automatic.trust(session.peer.certificate);
        pairing.approveAutomatic(session.peer.device,session.peer.certificate,
                endpoint(session.remoteAddress,session.peer.port,"https"),session.id);
        guard.success("pake-"+TrustedDevices.fingerprint(session.peer.certificate));
    }
    private void fail(Session session) throws Exception {
        session.failures++;session.clearAttempt();
        boolean locked=guard.failure("pake-"+TrustedDevices.fingerprint(session.peer.certificate));
        session.reason="Mã không khớp";
        if(locked || session.failures>=3){session.state="REJECTED";session.code="";}
    }
    private Map<String,String> exchange(String operation,Map<String,String> values,String address) throws Exception {
        String id=UUID.fromString(required(values,"request")).toString();
        if(operation.equals("hello")) {
            Peer remote=peer(values,address);
            guard.request("pake-in-"+address,id);
            Session incoming=new Session(id,address,endpoint(address,port(values,"bootstrap"),"http"),
                    remote,"",clock.millis()+120_000,true);
            synchronized(this){if(sessions.containsKey(id))throw new IllegalArgumentException("Yêu cầu đã tồn tại");add(incoming);}
            return local(id);
        }
        Session session=get(id);
        synchronized(session) {
            pending(session);
            if(session.incoming || !session.remoteAddress.equals(address) ||
                    !identity.instanceId.toString().equals(required(values,"targetInstance")))
                throw new IllegalArgumentException("Sai nguồn hoặc phiên ghép nối");
            if(operation.equals("reject")) {
                session.state="REJECTED";session.code="";return Map.of("state","REJECTED");
            }
            if(operation.equals("prepare")) {
                if(session.participant!=null)throw new IllegalArgumentException("Một lượt xác nhận đang chạy");
                session.attempt=UUID.randomUUID().toString();session.participant=participant(session,session.code);
                session.roundOne=session.participant.createRound1PayloadToSend();
                return Map.of("attempt",session.attempt,"one",PakeWire.one(session.roundOne));
            }
            if(!session.attempt.equals(required(values,"attempt")) || session.participant==null)
                throw new IllegalArgumentException("Lượt xác nhận không hợp lệ");
            if(operation.equals("advance")) {
                try {
                    var one=PakeWire.one(required(values,"one"));
                    if(!one.getParticipantId().equals(participantId(session,false)))throw new CryptoException("Binding mismatch");
                    session.participant.validateRound1PayloadReceived(one);
                    var two=session.participant.createRound2PayloadToSend();
                    session.participant.validateRound2PayloadReceived(PakeWire.two(required(values,"two")));
                    session.key=session.participant.calculateKeyingMaterial();
                    var three=session.participant.createRound3PayloadToSend(session.key);
                    return Map.of("two",PakeWire.two(two),"three",PakeWire.three(three));
                } catch(CryptoException|IllegalStateException invalid) {
                    fail(session);throw new IllegalArgumentException("Chứng minh J-PAKE không hợp lệ");
                }
            }
            if(operation.equals("finish")) {
                try {session.participant.validateRound3PayloadReceived(PakeWire.three(required(values,"three")),session.key);}
                catch(CryptoException|IllegalStateException invalid){fail(session);throw new IllegalArgumentException("Mã xác nhận không khớp");}
                grant(session);session.state="ACCEPTED";session.code="";session.clearAttempt();
                return Map.of("state","ACCEPTED");
            }
            throw new IllegalArgumentException("Thao tác bootstrap không hợp lệ");
        }
    }
    List<Map<String,Object>> snapshot() throws CertificateEncodingException {
        List<Session> copy;
        synchronized(this){prune();copy=new ArrayList<>(sessions.values());}
        var rows=new ArrayList<Map<String,Object>>();
        for(Session s:copy)synchronized(s) {
            if(s.state.equals("ACCEPTED") && !pairing.trusted(s.peer.device,s.peer.certificate))s.state="REVOKED";
            var row=new LinkedHashMap<String,Object>();
            row.put("id",s.id);row.put("device",s.peer.device);row.put("instance",s.peer.instance);row.put("name",s.peer.name);
            row.put("fingerprint",TrustedDevices.fingerprint(s.peer.certificate));row.put("state",s.state);
            row.put("incoming",s.incoming);row.put("expires",s.expires);row.put("automatic",true);
            row.put("remainingAttempts",Math.min(3-s.failures,guard.remaining("pake-"+TrustedDevices.fingerprint(s.peer.certificate))));
            row.put("lockedUntil",guard.lockedUntil("pake-"+TrustedDevices.fingerprint(s.peer.certificate)));
            row.put("reason",s.reason);
            if(!s.incoming && s.state.equals("PENDING"))row.put("code",s.code);
            rows.add(row);
        }
        return rows;
    }
    boolean owns(String id){synchronized(this){return sessions.containsKey(id);}}
    private void handle(HttpExchange exchange) throws IOException {
        try {
            if(exchange.getRequestHeaders().getFirst("Origin")!=null){
                respond(exchange,403,Map.of("error","Bootstrap dành cho giao thức ứng dụng, không nhận form từ website"));return;
            }
            if(!exchange.getRequestMethod().equals("POST")){respond(exchange,405,Map.of("error","POST required"));return;}
            byte[] data=exchange.getRequestBody().readNBytes(32769);
            if(data.length>32768){respond(exchange,413,Map.of("error","Too large"));return;}
            String operation=exchange.getRequestURI().getPath().substring("/bootstrap/".length());
            var result=exchange(operation,Wire.form(new String(data,StandardCharsets.UTF_8)),
                    exchange.getRemoteAddress().getAddress().getHostAddress());
            respond(exchange,200,result);
        } catch(PairingGuard.Limited limited){
            exchange.getResponseHeaders().set("Retry-After",Long.toString(limited.retryAfterSeconds));
            respond(exchange,429,Map.of("error",limited.getMessage()));
        } catch(Exception invalid){respond(exchange,400,Map.of("error","Yêu cầu hoặc chứng minh ghép nối không hợp lệ"));}
        finally{exchange.close();}
    }
    private static void respond(HttpExchange exchange,int status,Map<String,String> values) throws IOException {
        byte[] body=PakeWire.form(values).getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type","application/x-www-form-urlencoded");
        exchange.getResponseHeaders().set("Cache-Control","no-store");
        exchange.sendResponseHeaders(status,body.length);exchange.getResponseBody().write(body);
    }
    private static String required(Map<String,String> values,String key) {
        String value=values.get(key);
        if(value==null || value.isBlank())throw new IllegalArgumentException("Thiếu "+key);
        return value;
    }
    public void close(){server.stop(0);workers.shutdownNow();}
}
