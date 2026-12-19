package vn.doan.laptrinhmang;

import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.BooleanSupplier;
import java.util.regex.*;

/** End-to-end tests use real HTTP sockets, temporary data and no external dependency. */
public final class IntegrationTest {
    static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2)).build();
    static int assertions;
    static void check(boolean value, String message) { assertions++; if (!value) throw new AssertionError(message); }
    static String base(LanNode node) { return "http://127.0.0.1:" + node.port(); }
    static String status(LanNode node) {
        try { return request(node, "/api/status", null, true).body(); }
        catch (Exception e) { throw new RuntimeException(e); }
    }
    static HttpResponse<String> request(LanNode node, String path, Map<String, String> data, boolean token) throws Exception {
        var request = HttpRequest.newBuilder(URI.create(base(node) + path)).timeout(Duration.ofSeconds(20));
        if (token) request.header("X-Lan-Token", node.token());
        if(data!=null&&(path.startsWith("/api/queue")||path.startsWith("/api/history")))request.header("Origin",base(node));
        if (data != null) {
            var form = new StringJoiner("&");
            data.forEach((k, v) -> form.add(URLEncoder.encode(k, StandardCharsets.UTF_8) + "=" + URLEncoder.encode(v, StandardCharsets.UTF_8)));
            request.header("Content-Type", "application/x-www-form-urlencoded").POST(HttpRequest.BodyPublishers.ofString(form.toString()));
        }
        return HTTP.send(request.build(), HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
    }
    static void post(LanNode node, String path, Map<String, String> data) throws Exception {
        var response = request(node, path, data, true);
        check(response.statusCode() == 200, path + ": " + response.body());
    }
    static void peers(LanNode node, String... urls) throws Exception { post(node, "/api/peers", Map.of("peers", String.join("\n", urls))); }
    static void download(LanNode node, Manifest m) throws Exception { post(node, "/api/download", Map.of("id", m.id())); }
    static void await(BooleanSupplier condition, int seconds, String message) throws Exception {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(seconds);
        while (!condition.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new AssertionError("Timeout: " + message);
            Thread.sleep(50);
        }
    }
    static long received(LanNode n) {
        var match = Pattern.compile("\"received\":(\\d+)").matcher(status(n));
        return match.find() ? Long.parseLong(match.group(1)) : 0;
    }
    static void completed(LanNode node, String label) throws Exception {
        try {
            await(() -> {
                String report = status(node);
                if (report.contains("\"state\":\"ERROR\"")) throw new AssertionError(label + ": " + report);
                return report.contains("\"state\":\"COMPLETED\"");
            }, 60, label);
        } catch (AssertionError failure) {
            System.err.println("Status at failure: " + status(node)); throw failure;
        }
    }
    static Path create(Path root, String name, int length) throws IOException {
        byte[] bytes = new byte[length]; new Random(1234L + length).nextBytes(bytes);
        Path path = root.resolve(name); Files.write(path, bytes); return path;
    }
    static void verifyOutput(LanNode receiver, Manifest m) throws IOException {
        try (var files = Files.list(receiver.root().resolve("downloads"))) {
            var output = files.filter(p -> p.getFileName().toString().startsWith(m.id().substring(0, 12))).findFirst().orElseThrow();
            check(Files.size(output) == m.size(), "File size matches");
            check(Manifest.hashFile(output).equals(m.id()), "Full SHA-256 matches original");
        }
    }
    /** Slow or corrupt sources make fault injection deterministic. Metadata comes from a real node. */
    static final class Proxy implements AutoCloseable {
        final HttpServer server; final ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();
        Proxy(String source, int port, int delayMs, boolean corrupt) throws IOException {
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 16); server.setExecutor(pool);
            server.createContext("/", ex -> {
                try {
                    boolean chunk = ex.getRequestURI().getPath().equals("/peer/chunk");
                    if (chunk && delayMs > 0) Thread.sleep(delayMs);
                    byte[] body = chunk && corrupt ? new byte[128] : Wire.get(source + ex.getRequestURI(), 7 * 1024 * 1024);
                    ex.sendResponseHeaders(200, body.length); ex.getResponseBody().write(body);
                } catch (Exception ignored) { } finally { ex.close(); }
            }); server.start();
        }
        String url() { return "http://127.0.0.1:" + port(); }
        int port() { return server.getAddress().getPort(); }
        public void close() { server.stop(0); pool.shutdownNow(); }
    }
    public static void main(String[] args) throws Exception {
        Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "integration-");
        System.out.println("Test data: " + root);
        try (var a = new LanNode("127.0.0.1", 0, root.resolve("a"));
             var b = new LanNode("127.0.0.1", 0, root.resolve("b"));
             var c = new LanNode("127.0.0.1", 0, root.resolve("c"))) {
            a.start(); b.start(); c.start();
            check(request(c, "/", null, false).body().contains("LAN Transfer"), "Dashboard resource is served");
            check(request(c, "/api/status", null, false).statusCode() == 403, "Control API requires token");
            check(request(c, "/api/share", Map.of("path", "missing"), false).statusCode() == 403, "Writes require token");
            check(request(c, "/api/download", Map.of("id", "../escape"), true).statusCode() == 400, "Reject unsafe IDs");
            Path original = create(root, "Tài liệu nhóm 1.bin", 8 * Manifest.CHUNK_SIZE + 37);
            Manifest m = a.addShare(original, true); b.addShare(original, true);
            check(Manifest.decode(m.encode()).equals(m), "UTF-8 manifest round-trip");
            peers(c, base(a), base(b));
            var discovery = request(c, "/api/discover", Map.of(), true);
            check(discovery.body().contains(m.id()) && discovery.body().contains(base(a)) && discovery.body().contains(base(b)), "Discovery merges matching content from two sources");
            download(c, m);
            completed(c, "multi-source download");
            verifyOutput(c, m);
            String report = status(c);
            check(Pattern.compile(Pattern.quote(base(a)) + "\":\\d+").matcher(report).find(), "Source A delivered chunks");
            check(Pattern.compile(Pattern.quote(base(b)) + "\":\\d+").matcher(report).find(), "Source B delivered chunks");
            check(request(a, "/peer/chunk?id=" + m.id() + "&index=999", null, false).statusCode() == 400, "Reject out-of-range chunk");
            check(!request(a, "/peer/catalog", null, false).body().contains(original.toString()), "Peer catalog hides local paths");
            System.out.println("PASS: two-source transfer, discovery, UTF-8, control guards, chunk bounds");

            Path second = create(root, "corruption.bin", 5 * Manifest.CHUNK_SIZE + 19);
            Manifest badTest = a.addShare(second, true); b.addShare(second, true);
            try (var corrupt = new Proxy(base(a), 0, 0, true); var receiver = new LanNode("127.0.0.1", 0, root.resolve("corrupt-receiver"))) {
                receiver.start(); peers(receiver, corrupt.url(), base(b)); download(receiver, badTest);
                completed(receiver, "corrupt source fallback");
                verifyOutput(receiver, badTest);
                check(status(receiver).contains("Khối sai kích thước"), "Corrupt chunk rejection is visible");
            }
            System.out.println("PASS: reject corrupt source and switch to healthy source");

            Manifest large = a.addShare(create(root, "resume.bin", 20 * Manifest.CHUNK_SIZE + 7), true);
            b.addShare(root.resolve("resume.bin"), true);
            Path receiverRoot = root.resolve("resume-receiver");
            Proxy slowA = new Proxy(base(a), 0, 350, false), slowB = new Proxy(base(b), 0, 350, false);
            int peerPortB = slowB.port(); String urlA = slowA.url(), urlB = slowB.url();
            LanNode interrupted = new LanNode("127.0.0.1", 0, receiverRoot); interrupted.start();
            int receiverPort = interrupted.port();
            try {
                peers(interrupted, urlA, urlB); download(interrupted, large);
                await(() -> received(interrupted) >= 4L * Manifest.CHUNK_SIZE, 15, "initial chunks");
                slowA.close(); slowB.close();
                await(() -> status(interrupted).contains("\"state\":\"WAITING\""), 20, "all sources offline");
                long saved = received(interrupted);
                check(saved > 0 && saved < large.size(), "Offline download retains partial progress");
                try (var returned = new Proxy(base(b), peerPortB, 350, false)) {
                    await(() -> received(interrupted) > saved, 20, "automatically resume when a source returns");
                    check(received(interrupted) > saved, "Active job recovers without a resume click");
                }
                await(() -> status(interrupted).contains("\"state\":\"WAITING\""), 20, "offline again before restart");
                post(interrupted, "/api/pause", Map.of("id", large.id()));
                await(() -> status(interrupted).contains("\"state\":\"PAUSED\""), 15, "explicit pause");
            } finally { slowA.close(); slowB.close(); interrupted.close(); }
            Path transfer = receiverRoot.resolve("transfers").resolve(large.id());
            Path savedChunk;
            try (var stream = Files.list(transfer)) { savedChunk = stream.filter(p -> p.toString().endsWith(".chunk")).findFirst().orElseThrow(); }
            Files.write(savedChunk, new byte[]{1, 2, 3});
            try (var restored = new LanNode("127.0.0.1", receiverPort, receiverRoot);
                 var returnedSource = new Proxy(base(b), peerPortB, 20, false)) {
                restored.start();
                check(status(restored).contains("\"state\":\"PAUSED\""), "Restart restores paused job");
                check(!Files.exists(savedChunk), "Restart discards corrupted saved block");
                peers(restored, returnedSource.url());
                post(restored, "/api/resume", Map.of("id", large.id()));
                completed(restored, "resume after process restart");
                verifyOutput(restored, large);
            }
            System.out.println("PASS: all sources offline, persisted progress, restart, repair bad saved chunk, resume");

            Manifest empty = a.addShare(create(root, "empty.txt", 0), true);
            try (var receiver = new LanNode("127.0.0.1", 0, root.resolve("empty-receiver"))) {
                receiver.start(); peers(receiver, base(a)); download(receiver, empty);
                completed(receiver, "empty file"); verifyOutput(receiver, empty);
            }
            Files.write(original, new byte[]{9, 8, 7});
            check(request(a, "/peer/chunk?id=" + m.id() + "&index=8", null, false).statusCode() != 200, "Source modified after sharing cannot serve a stale chunk");
            System.out.println("PASS: empty file and modified source detection");
        }
        System.out.println("ALL TESTS PASSED (" + assertions + " assertions)");
    }
}
