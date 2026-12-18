package vn.doan.laptrinhmang;

import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import static vn.doan.laptrinhmang.IntegrationTest.*;

/** Exercises discovery, partial-file forwarding, automatic seeding and resume admission. */
public final class NetworkExtensionTest {
    private static List<Integer> available(LanNode node, String id) throws Exception {
        var response = request(node, "/peer/availability?id=" + id, null, false);
        check(response.statusCode() == 200, "Availability is served");
        var match = Pattern.compile("\"chunks\":\\[([^]]*)]").matcher(response.body());
        if (!match.find()) throw new AssertionError(response.body());
        return match.group(1).isBlank() ? List.of() : Arrays.stream(match.group(1).split(",")).map(Integer::parseInt).toList();
    }
    private static int active(LanNode node) {
        var match = Pattern.compile("\"running\":true").matcher(status(node));
        int count = 0; while (match.find()) count++; return count;
    }
    // TCP port 0 không bảo đảm cùng số cổng UDP còn trống trên máy chạy test.
    private static LanNode discoveryNode(Path root) throws Exception {
        String last = "";
        for (int attempt = 0; attempt < 32; attempt++) {
            // Avoid Windows dynamic/excluded ranges and verify both transports.
            int candidate=20000+java.util.concurrent.ThreadLocalRandom.current().nextInt(24000);
            try(var tcp=new ServerSocket();var udp=new DatagramSocket(null)){
                var address=new InetSocketAddress("127.0.0.1",candidate);
                tcp.bind(address);udp.bind(address);
            }catch(BindException busy){last="candidate "+candidate+": "+busy.getMessage();continue;}
            LanNode node;
            try{node=new LanNode("127.0.0.1",candidate,root);}
            catch(BindException race){last="candidate "+candidate+": "+race.getMessage();continue;}
            node.start(); last = status(node);
            if (last.contains("UDP discovery ready")) return node;
            node.close();
        }
        throw new AssertionError("Could not allocate a TCP/UDP discovery node: " + last);
    }
    public static void main(String[] args) throws Exception {
        Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "network-extension-");
        System.out.println("Network extension data: " + root);
        try (var a = discoveryNode(root.resolve("discovery-a"));
             var b = discoveryNode(root.resolve("discovery-b"));
             var receiver = discoveryNode(root.resolve("discovery-r"))) {
            check(status(a).contains("UDP discovery ready"), "UDP listener bound");
            var portList = a.port() + "," + b.port() + "," + receiver.port();
            var found = request(receiver, "/api/discover-peers", Map.of("ports", portList), true);
            check(found.statusCode() == 200, "Discovery API succeeds");
            check(found.body().contains(base(a)) && found.body().contains(base(b)), "Find both nodes via UDP");
            check(!found.body().contains(base(receiver)), "Do not discover this node as its own peer");
            check(request(receiver, "/api/discover-peers", Map.of("ports", "1-65535"), true).statusCode() == 400, "Bound discovery to 32 ports");
            check(request(receiver, "/api/discover-peers", Map.of("ports", portList), false).statusCode() == 403, "Discovery needs admin token");
            try (var socket = new DatagramSocket()) {
                socket.setSoTimeout(250);
                byte[] bad = "LANFILE-DISCOVER/1 invalid".getBytes(StandardCharsets.US_ASCII);
                socket.send(new DatagramPacket(bad, bad.length, InetAddress.getByName("127.0.0.1"), a.port()));
                try { socket.receive(new DatagramPacket(new byte[128], 128)); throw new AssertionError("Answered invalid nonce"); }
                catch (SocketTimeoutException expected) { check(true, "Ignore invalid discovery nonce"); }
            }
            a.close();
            found = request(receiver, "/api/discover-peers", Map.of("ports", portList), true);
            check(!found.body().contains(base(a)) && found.body().contains(base(b)), "Closed node releases UDP listener");
        }
        System.out.println("PASS: UDP discovery, self exclusion, token, input limits and shutdown");

        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("seed"))) {
            seed.start();
            Manifest file = seed.addShare(create(root, "swarm.bin", 12 * Manifest.CHUNK_SIZE + 17), true);
            Path relayRoot = root.resolve("relay");
            try (var slow = new IntegrationTest.Proxy(base(seed), 0, 350, false);
                 var relay = new LanNode("127.0.0.1", 0, relayRoot);
                 var consumer = new LanNode("127.0.0.1", 0, root.resolve("consumer"))) {
                relay.start(); consumer.start();
                peers(relay, slow.url()); download(relay, file);
                await(() -> received(relay) >= 4L * Manifest.CHUNK_SIZE, 30, "relay has first blocks");
                post(relay, "/api/pause", Map.of("id", file.id()));
                await(() -> active(relay) == 0, 20, "relay paused");
                check(received(relay) < file.size(), "Relay still has only a partial file");
                check(request(relay, "/api/cleanup", Map.of("id", file.id()), true).statusCode() == 400, "Do not clean an incomplete file");
                check(request(relay, "/peer/index", null, false).body().contains(file.id()), "Partial file is advertised");
                Manifest metadata = Manifest.decode(request(relay, "/peer/manifest?id=" + file.id(), null, false).body());
                check(metadata.equals(file), "Partial relay serves the original manifest");
                List<Integer> indices = available(relay, file.id());
                int have = indices.getFirst();
                int missing = java.util.stream.IntStream.range(0, file.hashes().size()).filter(i -> !indices.contains(i)).findFirst().orElseThrow();
                byte[] block = Wire.get(base(relay) + "/peer/chunk?id=" + file.id() + "&index=" + have, Manifest.CHUNK_SIZE);
                check(Manifest.hash(block).equals(file.hashes().get(have)), "Relay returns a verified saved block");
                check(request(relay, "/peer/chunk?id=" + file.id() + "&index=" + missing, null, false).statusCode() == 404, "Missing partial chunk returns 404");
                Path saved = relayRoot.resolve("transfers").resolve(file.id()).resolve(have + ".chunk");
                Files.write(saved, new byte[]{3, 2, 1});
                check(request(relay, "/peer/chunk?id=" + file.id() + "&index=" + have, null, false).statusCode() == 409, "Refuse corrupt saved chunk");
                Wire.atomicWrite(saved, block);
                peers(consumer, base(relay)); download(consumer, file);
                await(() -> received(consumer) > 0 && status(consumer).contains("\"state\":\"WAITING\""), 30, "consumer obtains partial blocks then waits");
                check(received(consumer) < file.size(), "Consumer cannot claim completion from a partial source");
                check(status(relay).contains("\"uploadedChunks\":"), "Relay exposes upload counter");
                // Model a second machine whose saved checkpoint contains the complementary blocks.
                Path complementary = root.resolve("complementary/transfers").resolve(file.id());
                Files.createDirectories(complementary);
                Files.writeString(complementary.resolve("manifest.txt"), file.encode(), StandardCharsets.UTF_8);
                try (var input = new java.io.RandomAccessFile(root.resolve("swarm.bin").toFile(), "r")) {
                    for (int i = 0; i < file.hashes().size(); i++) if (!indices.contains(i)) {
                        byte[] data = new byte[file.length(i)]; input.seek((long)i * file.chunkSize()); input.readFully(data);
                        Wire.atomicWrite(complementary.resolve(i + ".chunk"), data);
                    }
                }
                try (var other = new LanNode("127.0.0.1", 0, root.resolve("complementary"))) {
                    other.start(); seed.close();
                    peers(consumer, base(relay), base(other));
                    completed(consumer, "two complementary partial sources with original source offline"); verifyOutput(consumer, file);
                    check(status(consumer).contains(base(other) + "\":"), "Consumer obtains the missing part from another partial source");
                }
                check(request(consumer, "/peer/index", null, false).body().contains(file.id()), "Completed download seeds automatically");
                // Exercise serving from the final file after a retained chunk was removed.
                post(consumer, "/api/cleanup", Map.of("id", file.id()));
                check(!Files.exists(consumer.root().resolve("transfers").resolve(file.id()).resolve("0.chunk")), "Cleanup removes temporary blocks");
                check(request(consumer, "/api/cleanup", Map.of("id", file.id()), true).body().contains("\"removedChunks\":0"), "Cleanup is idempotent");
                block = Wire.get(base(consumer) + "/peer/chunk?id=" + file.id() + "&index=0", Manifest.CHUNK_SIZE);
                check(Manifest.hash(block).equals(file.hashes().getFirst()), "Completed file supplies a removed chunk");
                seed.close(); relay.close();
                try (var downstream = new LanNode("127.0.0.1", 0, root.resolve("downstream"))) {
                    downstream.start(); peers(downstream, base(consumer)); download(downstream, file);
                    completed(downstream, "download from a former receiver with original seed offline"); verifyOutput(downstream, file);
                    Path output = downstream.root().resolve("downloads").resolve(file.id().substring(0, 12) + "-" + file.name());
                    try (var bytes = new java.io.RandomAccessFile(output.toFile(), "rw")) {
                        int first = bytes.read(); bytes.seek(0); bytes.write(first ^ 255);
                    }
                    check(request(downstream, "/api/cleanup", Map.of("id", file.id()), true).statusCode() == 500, "Refuse cleanup when output hash is wrong");
                    check(Files.exists(downstream.root().resolve("transfers").resolve(file.id()).resolve("0.chunk")), "Keep recovery blocks after unsafe cleanup request");
                }
            }
            try (var restored = new LanNode("127.0.0.1", 0, relayRoot)) {
                restored.start(); check(request(restored, "/peer/index", null, false).body().contains(file.id()), "Restarted partial receiver remains a source");
                check(!available(restored, file.id()).isEmpty(), "Restart restores verified availability");
            }
        }
        System.out.println("PASS: partial forwarding, corrupt block rejection, automatic seeding, restart and full-file fallback");

        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("cap-seed"))) {
            seed.start();
            var files = new ArrayList<Manifest>();
            for (int i = 0; i < 5; i++) files.add(seed.addShare(create(root, "cap-" + i + ".bin", Manifest.CHUNK_SIZE + i + 1), true));
            try (var bad = new IntegrationTest.Proxy(base(seed), 0, 0, true);
                 var receiver = new LanNode("127.0.0.1", 0, root.resolve("cap-receiver"))) {
                receiver.start(); peers(receiver, bad.url());
                for (int i = 0; i < 4; i++) download(receiver, files.get(i));
                check(request(receiver,"/api/queue",null,true).body().contains("\"total\":4"), "Four jobs queued");
                check(request(receiver, "/api/download", Map.of("id", files.get(4).id()), true).statusCode() == 200, "Fifth file queued instead of rejected (CK04)");
                post(receiver,"/api/pause",Map.of("id",files.getFirst().id()));
                await(()->status(receiver).contains("\"state\":\"PAUSED\""),20,"explicit queue pause");
                check(request(receiver,"/api/queue",null,true).body().contains("\"total\":5"),"Pause preserves all queue entries");
                check(request(receiver, "/api/resume", Map.of("id", files.getFirst().id()), true).statusCode() == 200, "Resume queues within bounded concurrency");
                check(request(receiver, "/api/download", Map.of("id", files.getFirst().id()), true).statusCode() == 200, "Repeated download remains idempotent");
                check(request(receiver,"/api/queue",null,true).body().contains("\"total\":5"),"Repeated download does not duplicate queue");
                post(receiver,"/api/queue/settings",Map.of("maxConcurrent","4"));
                check(active(receiver)<=4,"Queue bounds active work to four files");

            }
        }
        System.out.println("PASS: concurrent job admission remains bounded through resume");
        System.out.println("NETWORK EXTENSION TESTS PASSED (" + assertions + " assertions)");
    }
}
