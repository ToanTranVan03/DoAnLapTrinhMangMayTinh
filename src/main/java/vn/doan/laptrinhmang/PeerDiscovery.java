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
    private final String scheme;
    PeerDiscovery(String bind, int port) throws IOException { this(bind, port, "http"); }
    PeerDiscovery(String bind, int port, String scheme) throws IOException {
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
                if (!text.matches("LANFILE-DISCOVER/1 [0-9a-f]{32}")) continue;
                byte[] reply = (RESPONSE + text.substring(REQUEST.length()) + " " + socket.getLocalPort() + " " + instance + (scheme.equals("https") ? " https" : "")).getBytes(StandardCharsets.US_ASCII);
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
        var found = new LinkedHashMap<String, String>();
        try (var client = new DatagramSocket(new InetSocketAddress("0.0.0.0", 0))) {
            client.setBroadcast(true); client.setSoTimeout(150);
            for (var address : targets) for (int port : ports) {
                try { client.send(new DatagramPacket(request, request.length, address, port)); }
                catch (IOException ignored) { /* An unavailable interface must not hide other results. */ }
            }
            long deadline = System.nanoTime() + 1_200_000_000L;
            while (System.nanoTime() < deadline) {
                var reply = new DatagramPacket(new byte[128], 128);
                try { client.receive(reply); } catch (SocketTimeoutException e) { continue; }
                String text = new String(reply.getData(), reply.getOffset(), reply.getLength(), StandardCharsets.US_ASCII);
                if (!text.startsWith(RESPONSE + nonce + " ") || !(reply.getAddress() instanceof Inet4Address)) continue;
                try {
                    String[] parts = text.split(" ");
                    if ((parts.length != 4 && parts.length != 5) || !parts[3].matches("[0-9a-f]{32}")) continue;
                    int port = Integer.parseInt(parts[2]);
                    if (port != reply.getPort() || !ports.contains(port) || (port == ownPort && local.contains(reply.getAddress()))) continue;
                    String scheme = parts.length == 5 ? parts[4] : "http";
                    if (!Set.of("http", "https").contains(scheme)) continue;
                    String url = scheme + "://" + reply.getAddress().getHostAddress() + ":" + port;
                    if (reply.getAddress().isLoopbackAddress()) found.put(parts[3], url);
                    else found.putIfAbsent(parts[3], url);
                } catch (NumberFormatException ignored) { }
            }
        }
        return List.copyOf(new TreeSet<>(found.values()));
    }
    @Override public void close() {
        socket.close();
        try { listener.join(1000); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}
