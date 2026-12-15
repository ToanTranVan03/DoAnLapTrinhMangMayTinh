package vn.doan.laptrinhmang;

import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.Pattern;
import static vn.doan.laptrinhmang.IntegrationTest.*;

/** Exercises scheduler decisions and aggregate pacing on real HTTP streams. */
public final class TransferOptimizationTest {
    private static final class SelectivePeer implements AutoCloseable {
        final HttpServer server;
        final ExecutorService tasks = Executors.newVirtualThreadPerTaskExecutor();
        final AtomicInteger missingRequests = new AtomicInteger(), chunkRequests = new AtomicInteger();
        final BitSet bits;
        SelectivePeer(LanNode seed, Manifest manifest, BitSet bits, boolean legacy, List<Integer> requested) throws IOException {
            this.bits = (BitSet)bits.clone();
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 16);
            server.setExecutor(tasks);
            server.createContext("/", ex -> {
                try {
                    String path = ex.getRequestURI().getPath(); byte[] body;
                    if (path.equals("/peer/availability")) {
                        if (legacy) { ex.sendResponseHeaders(404, -1); return; }
                        body = new Availability(manifest.id(), manifest.hashes().size(), this.bits).encode().getBytes(StandardCharsets.UTF_8);
                    } else {
                        if (path.equals("/peer/chunk")) {
                            int index = Integer.parseInt(Wire.form(ex.getRequestURI().getRawQuery()).get("index"));
                            chunkRequests.incrementAndGet(); requested.add(index);
                            if (!this.bits.get(index)) { missingRequests.incrementAndGet(); ex.sendResponseHeaders(404, -1); return; }
                        }
                        body = Wire.get(base(seed) + ex.getRequestURI(), 7 * 1024 * 1024);
                    }
                    if (body.length == 0) ex.sendResponseHeaders(200, -1);
                    else { ex.sendResponseHeaders(200, body.length); ex.getResponseBody().write(body); }
                } catch (Exception e) { try { ex.sendResponseHeaders(500, -1); } catch (IOException ignored) {} }
                finally { ex.close(); }
            });
            server.start();
        }
        String url() { return "http://127.0.0.1:" + server.getAddress().getPort(); }
        public void close() { server.stop(0); tasks.shutdownNow(); }
    }
    private static BitSet all(Manifest m) { var bits = new BitSet(); bits.set(0, m.hashes().size()); return bits; }
    private static int completedCount(LanNode node) {
        var matcher = Pattern.compile("\"state\":\"COMPLETED\"").matcher(status(node));
        int count = 0; while (matcher.find()) count++; return count;
    }
    private static Properties stats(Path receiver, Manifest m) throws IOException {
        var p = new Properties();
        try (var in = Files.newInputStream(receiver.resolve("transfers").resolve(m.id()).resolve("statistics.properties"))) { p.load(in); }
        return p;
    }
    private static void scheduling(Path root) throws Exception {
        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("schedule-seed"))) {
            seed.start();
            Manifest file = seed.addShare(create(root, "rare.bin", 8 * Manifest.CHUNK_SIZE + 17), true);
            var complete = all(file); var common = all(file); common.clear(8);
            var requests = Collections.synchronizedList(new ArrayList<Integer>());
            try (var a = new SelectivePeer(seed, file, common, false, requests);
                 var b = new SelectivePeer(seed, file, complete, false, requests);
                 var receiver = new LanNode("127.0.0.1", 0, root.resolve("rare-receiver"))) {
                receiver.start(); peers(receiver, a.url(), b.url()); download(receiver, file); completed(receiver, "rarest-first transfer"); verifyOutput(receiver, file);
                check(requests.subList(0, 4).contains(8), "The last block with one copy is requested in the first batch");
                check(a.missingRequests.get() == 0 && b.missingRequests.get() == 0, "Do not request blocks missing from known peer snapshots");
                check(requests.size() == file.hashes().size(), "Every block is fetched once when peer hints are correct");
                check(status(receiver).contains("\"knownAvailabilitySources\":2"), "Status counts sources with valid snapshots");
                var bitmap = request(seed, "/peer/availability?id=" + file.id() + "&format=bitmap", null, false);
                check(Availability.decode(bitmap.body(), file).chunks().equals(complete), "Peer bitmap describes the complete source");
            }
            requests.clear();
            try (var legacy = new SelectivePeer(seed, file, complete, true, requests);
                 var receiver = new LanNode("127.0.0.1", 0, root.resolve("legacy-receiver"))) {
                receiver.start(); peers(receiver, legacy.url()); download(receiver, file); completed(receiver, "legacy fallback"); verifyOutput(receiver, file);
                check(requests.size() == file.hashes().size(), "A peer without availability support still serves every block");
                check(status(receiver).contains("\"knownAvailabilitySources\":0"), "Legacy peer is reported as unknown availability");
            }
            String encoded = new Availability(file.id(), file.hashes().size(), complete).encode();
            try { Availability.decode(encoded.replace(file.id(), "0".repeat(64)), file); throw new AssertionError("Wrong ID accepted"); }
            catch (IllegalArgumentException expected) { check(true, "Reject wrong availability identity"); }
            var beyond = new BitSet(); beyond.set(file.hashes().size());
            try { new Availability(file.id(), file.hashes().size(), beyond); throw new AssertionError("Out of bounds accepted"); }
            catch (IllegalArgumentException expected) { check(true, "Reject out of range advertised indices"); }
        }
        System.out.println("PASS: rarest-first priority, holder selection, compact snapshots and legacy peers");
    }
    private static void pacingAndHistory(Path root) throws Exception {
        Path receiverRoot = root.resolve("paced-receiver"); Manifest first, second;
        Properties firstSaved;
        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("paced-seed"));
             var receiver = new LanNode("127.0.0.1", 0, receiverRoot)) {
            seed.start(); receiver.start();
            first = seed.addShare(create(root, "paced-a.bin", 2 * Manifest.CHUNK_SIZE + 3), true);
            second = seed.addShare(create(root, "paced-b.bin", 2 * Manifest.CHUNK_SIZE + 7), true);
            check(request(receiver, "/api/settings", Map.of("downloadLimitKiB", "1024", "scheduler", "rarest-first"), false).statusCode() == 403, "Changing settings requires token");
            for (String invalid : List.of("-1", "1048577", "1.5", "99999999999999"))
                check(request(receiver, "/api/settings", Map.of("downloadLimitKiB", invalid, "scheduler", "rarest-first"), true).statusCode() == 400, "Reject invalid limit " + invalid);
            check(request(receiver, "/api/settings", Map.of("downloadLimitKiB", "0", "scheduler", "random"), true).statusCode() == 400, "Reject unknown scheduler");
            post(receiver, "/api/settings", Map.of("downloadLimitKiB", "1024", "scheduler", "rarest-first"));
            peers(receiver, base(seed));
            long start = System.nanoTime(); download(receiver, first); download(receiver, second);
            await(() -> completedCount(receiver) == 2 && !status(receiver).contains("\"running\":true"), 30, "both limited jobs complete");
            double seconds = (System.nanoTime() - start) / 1e9;
            double expectedMinimum = (first.size() + second.size()) / (1024.0 * 1024);
            check(seconds >= expectedMinimum * .85, "The bandwidth ceiling applies to both jobs together: " + seconds);
            verifyOutput(receiver, first); verifyOutput(receiver, second);
            firstSaved = stats(receiverRoot, first);
            check(Long.parseLong(firstSaved.getProperty("downloadedBytes")) == first.size(), "Persist accepted bytes");
            check(Long.parseLong(firstSaved.getProperty("activeMillis")) > 0, "Persist active duration");
            check(Long.parseLong(firstSaved.getProperty("completedAt")) > 0, "Persist completion timestamp");
            check(firstSaved.stringPropertyNames().stream().anyMatch(k -> k.startsWith("source.")), "Persist source contributions");
            check(firstSaved.stringPropertyNames().stream().anyMatch(k -> k.startsWith("event.")), "Persist event log");
            check(request(receiver, "/api/report", null, false).statusCode() == 403, "Evidence export requires token");
            var report = request(receiver, "/api/report", null, true);
            check(report.statusCode() == 200 && report.body().contains("LANFILE-EVIDENCE/1"), "Export structured evidence");
            check(report.body().contains(first.id()) && report.body().contains(second.id()), "Evidence contains both transfers");
            check(!report.body().contains(receiver.token()), "Evidence never contains the administration token");
            post(receiver, "/api/settings", Map.of("downloadLimitKiB", "256", "scheduler", "round-robin"));
        }
        try (var restored = new LanNode("127.0.0.1", 0, receiverRoot)) {
            restored.start(); String report = status(restored);
            check(report.contains("\"downloadLimitKiB\":256") && report.contains("\"scheduler\":\"round-robin\""), "Restore node transfer settings");
            check(completedCount(restored) == 2, "Restore completed jobs");
            check(report.contains("\"downloadedBytes\":" + first.size()) && report.contains("\"downloadedBytes\":" + second.size()), "Restore counters across restart");
            check(report.contains("\"activeMillis\":" + firstSaved.getProperty("activeMillis")), "Downtime does not increase active duration");
            check(report.contains("Hoàn tất. SHA-256"), "Restore previous event log");
            post(restored, "/api/cleanup", Map.of("id", first.id()));
            verifyOutput(restored, first);
            post(restored, "/api/remove", Map.of("id", first.id()));
            check(!Files.exists(receiverRoot.resolve("transfers").resolve(first.id())), "Removal also clears new statistics metadata");
        }
        // Optional history damage must not discard a valid downloaded file.
        Files.writeString(receiverRoot.resolve("transfers").resolve(second.id()).resolve("statistics.properties"), "format=1\ndownloadedBytes=broken\n");
        try (var restored = new LanNode("127.0.0.1", 0, receiverRoot)) {
            restored.start(); check(completedCount(restored) == 1, "A damaged statistics file does not discard the transfer"); verifyOutput(restored, second);
        }
        System.out.println("PASS: node-wide pacing, saved settings, durable statistics, evidence and history recovery");
    }
    private static void liveControls(Path root) throws Exception {
        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("live-seed"));
             var receiver = new LanNode("127.0.0.1", 0, root.resolve("live-receiver"))) {
            seed.start(); receiver.start();
            Manifest file = seed.addShare(create(root, "live.bin", 2 * Manifest.CHUNK_SIZE + 23), true);
            var requests = Collections.synchronizedList(new ArrayList<Integer>());
            try (var source = new SelectivePeer(seed, file, all(file), false, requests)) {
                peers(receiver, source.url());
                post(receiver, "/api/settings", Map.of("downloadLimitKiB", "1", "scheduler", "rarest-first"));
                download(receiver, file); await(() -> source.chunkRequests.get() > 0, 10, "rate-limited requests begin");
                long stoppedAt = System.nanoTime(); post(receiver, "/api/cancel", Map.of("id", file.id()));
                await(() -> status(receiver).contains("\"state\":\"CANCELLED\"") && !status(receiver).contains("\"running\":true"), 3, "limiter observes cancellation");
                check((System.nanoTime() - stoppedAt) / 1e9 < 3, "Cancellation does not wait for a long bandwidth reservation");
                post(receiver, "/api/remove", Map.of("id", file.id()));
                int previousRequests = source.chunkRequests.get();
                download(receiver, file); await(() -> source.chunkRequests.get() > previousRequests, 10, "second set of requests begins");
                post(receiver, "/api/settings", Map.of("downloadLimitKiB", "0", "scheduler", "round-robin"));
                completed(receiver, "remove rate limit during transfer"); verifyOutput(receiver, file);
                check(!status(receiver).contains("\"state\":\"ERROR\""), "Changing rate and scheduler live preserves the job");
            }
        }
        System.out.println("PASS: prompt cancellation while throttled and live settings changes");
    }
    public static void main(String[] args) throws Exception {
        assertions = 0;
        Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "optimization-");
        System.out.println("Optimization data: " + root);
        scheduling(root); pacingAndHistory(root); liveControls(root);
        System.out.println("TRANSFER OPTIMIZATION TESTS PASSED (" + assertions + " assertions)");
    }
}
