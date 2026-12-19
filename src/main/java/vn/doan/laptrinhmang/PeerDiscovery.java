package vn.doan.laptrinhmang;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** IPv4 UDP discovery. Each node listens on the same numeric UDP port as its HTTP port. */
final class PeerDiscovery implements AutoCloseable {
    private static final String REQUEST = "LANFILE-DISCOVER/1 ", RESPONSE = "LANFILE-NODE/1 ";
    private final DatagramSocket socket;
    private final Thread listener;
    private final String instance = UUID.randomUUID().toString().replace("-", "");
    private final NodeIdentity identity;
    private final String scheme;
    PeerDiscovery(String bind, int port) throws IOException { this(bind, port, "http"); }
    PeerDiscovery(String bind, int port, String scheme) throws IOException {
        this(bind,port,scheme,null);
    }
    PeerDiscovery(String bind,int port,String scheme,NodeIdentity identity) throws IOException {
        this.identity=identity;
        if (!Set.of("http", "https").contains(scheme)) throw new IllegalArgumentException("Invalid scheme");
        this.scheme = scheme;
        socket = new DatagramSocket(null);
        try { socket.bind(new InetSocketAddress(bind, port)); }
        catch (IOException e) { socket.close(); throw e; }
        listener = new Thread(this::listen, "lan-discovery-" + port);
        listener.setDaemon(true); listener.start();
    }
    private void listen() {
        byte[] bytes = new byte[128];
        while (!socket.isClosed()) {
            try {
                var packet = new DatagramPacket(bytes, bytes.length); socket.receive(packet);
                String text = new String(packet.getData(), packet.getOffset(), packet.getLength(), StandardCharsets.US_ASCII);
                boolean modern = text.matches("LANFILE-DISCOVER/2 [0-9a-f]{32}") && identity != null;
                if (!modern && !text.matches("LANFILE-DISCOVER/1 [0-9a-f]{32}")) continue;
                byte[] reply = (RESPONSE + text.substring(REQUEST.length()) + " " + socket.getLocalPort() + " " + (identity==null?instance:identity.instanceId.toString().replace("-","")) + (scheme.equals("https") ? " https" : "")).getBytes(StandardCharsets.US_ASCII);
                if (modern) reply = ("LANFILE-NODE/2 " + text.substring(REQUEST.length()) + " " + socket.getLocalPort() + " " + identity.instanceId + " " + scheme + " " + identity.deviceId + " " + Base64.getUrlEncoder().withoutPadding().encodeToString(identity.name().getBytes(StandardCharsets.UTF_8))).getBytes(StandardCharsets.US_ASCII);
                socket.send(new DatagramPacket(reply, reply.length, packet.getAddress(), packet.getPort()));
            } catch (IOException ignored) { /* Closing the socket unblocks receive. Discovery is best effort. */ }
        }
    }
    static List<Integer> ports(String text) {
        var ports = new TreeSet<Integer>();
        for (String part : text.split(",")) {
            String[] range = part.strip().split("-", -1);
            if (range.length > 2 || range[0].isBlank()) throw new IllegalArgumentException("Cổng: 8080-8090 hoặc 8080,9000");
            int first = Integer.parseInt(range[0].strip());
            int last = range.length == 1 ? first : Integer.parseInt(range[1].strip());
            if (first < 1 || last > 65535 || last < first || last - first >= 32)
                throw new IllegalArgumentException("Cổng phải từ 1 đến 65535; tối đa 32 cổng mỗi lần tìm");
            for (int port = first; port <= last; port++) ports.add(port);
            if (ports.size() > 32) throw new IllegalArgumentException("Tối đa 32 cổng mỗi lần tìm");
        }
        return List.copyOf(ports);
    }
    /** Tìm tốt nhất có thể qua UDP IPv4. Nonce chỉ ghép lượt tìm, không xác thực peer. */
    static List<String> find(List<Integer> ports, int ownPort) throws IOException {
        return scan(ports,ownPort,false).stream().map(DeviceRegistry.Peer::endpoint).sorted().toList();
    }
    static List<DeviceRegistry.Peer> scan(List<Integer> ports,int ownPort,boolean modern) throws IOException {
        var targets = new LinkedHashSet<InetAddress>();
        var local = new HashSet<InetAddress>();
        targets.add(InetAddress.getByName("127.0.0.1")); local.add(InetAddress.getByName("127.0.0.1"));
        for (var network : Collections.list(NetworkInterface.getNetworkInterfaces())) {
            if (!network.isUp()) continue;
            for (var address : network.getInterfaceAddresses()) {
                local.add(address.getAddress());
                if (address.getBroadcast() != null && targets.size() < 16) targets.add(address.getBroadcast());
            }
        }
        String nonce = UUID.randomUUID().toString().replace("-", "");
        byte[] request = (REQUEST + nonce).getBytes(StandardCharsets.US_ASCII);
        var found = new LinkedHashMap<String, DeviceRegistry.Peer>();
        try (var client = new DatagramSocket(new InetSocketAddress("0.0.0.0", 0))) {
            client.setBroadcast(true); client.setSoTimeout(150);
            for (var address : targets) for (int port : ports) {
                try { client.send(new DatagramPacket(request, request.length, address, port));
                    if (modern) { byte[] v2=("LANFILE-DISCOVER/2 "+nonce).getBytes(StandardCharsets.US_ASCII); client.send(new DatagramPacket(v2,v2.length,address,port)); } }
                catch (IOException ignored) { /* An unavailable interface must not hide other results. */ }
            }
            long deadline = System.nanoTime() + 1_200_000_000L;
            while (System.nanoTime() < deadline) {
                var reply = new DatagramPacket(new byte[513],513);
                try { client.receive(reply); } catch (SocketTimeoutException e) { continue; }
                var peer = parse(reply,nonce,ports);
                if (peer==null || (reply.getPort()==ownPort && local.contains(reply.getAddress()))) continue;
                String key=peer.instanceId();
                var old=found.get(key);
                if (old==null || peer.version()>old.version() || (peer.version()==old.version() && reply.getAddress().isLoopbackAddress()))
                    found.put(key,peer);
            }
        }
        return List.copyOf(found.values());
    }
    static DeviceRegistry.Peer parse(DatagramPacket reply,String nonce,List<Integer> ports) {
        if (!(reply.getAddress() instanceof Inet4Address) || reply.getLength()>512) return null;
        String[] f=new String(reply.getData(),reply.getOffset(),reply.getLength(),StandardCharsets.US_ASCII).split(" ",-1);
        try {
            boolean v2=f[0].equals("LANFILE-NODE/2");
            if (v2 ? f.length!=7 : !f[0].equals("LANFILE-NODE/1") || (f.length!=4 && f.length!=5)) return null;
            int port=Integer.parseInt(f[2]);
            if (!f[1].equals(nonce) || port!=reply.getPort() || !ports.contains(port)) return null;
            String scheme=f.length>=5?f[4]:"http";
            if (!Set.of("http","https").contains(scheme)) return null;
            String endpoint=scheme+"://"+reply.getAddress().getHostAddress()+":"+port;
            if (!v2) {
                if (!f[3].matches("[a-f0-9]{32}")) return null;
                return new DeviceRegistry.Peer("legacy-"+f[3],f[3],"Node v1",endpoint,1);
            }
            UUID id=UUID.fromString(f[5]), instance=UUID.fromString(f[3]);
            if (!id.toString().equals(f[5]) || !instance.toString().equals(f[3])) return null;
            String name=NodeIdentity.validate(new String(Base64.getUrlDecoder().decode(f[6]),StandardCharsets.UTF_8));
            return new DeviceRegistry.Peer(f[5],f[3].replace("-",""),name,endpoint,2);
        } catch (IllegalArgumentException invalid) { return null; }
    }
    @Override public void close() {
        socket.close();
        try { listener.join(1000); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}
