package vn.doan.laptrinhmang;

import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.time.Duration;
import java.util.*;
import javax.net.ssl.*;
import static vn.doan.laptrinhmang.IntegrationTest.*;

/** Real TLS handshakes, HTTP transfers and durable cancellation; no mock TLS verifier. */
public final class SecurityLifecycleTest {
    private static final char[] PASSWORD = "test-only-password".toCharArray();
    private static void keytool(String... args) throws Exception {
        var command = new ArrayList<String>();
        command.add(Path.of(System.getProperty("java.home"), "bin", "keytool").toString());
        command.addAll(List.of(args));
        var process = new ProcessBuilder(command).redirectErrorStream(true).start();
        String log = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        if (process.waitFor() != 0) throw new IOException("keytool failed: " + log);
    }
    private static Path identity(Path root, String name, String san) throws Exception {
        Path store = root.resolve(name + ".p12");
        keytool("-genkeypair", "-alias", "node", "-keyalg", "RSA", "-keysize", "2048", "-validity", "2",
                "-dname", "CN=" + name, "-ext", "SAN=" + san, "-storetype", "PKCS12",
                "-keystore", store.toString(), "-storepass", new String(PASSWORD), "-keypass", new String(PASSWORD));
        keytool("-exportcert", "-alias", "node", "-keystore", store.toString(), "-storepass", new String(PASSWORD),
                "-file", root.resolve(name + ".cer").toString());
        return store;
    }
    private static Path trust(Path root, String name, String... peers) throws Exception {
        Path store = root.resolve(name + ".p12");
        for (String peer : peers) keytool("-importcert", "-noprompt", "-alias", peer,
                "-file", root.resolve(peer + ".cer").toString(), "-storetype", "PKCS12", "-keystore", store.toString(),
                "-storepass", new String(PASSWORD));
        return store;
    }
    private static SSLContext withoutIdentity(Path trust) throws Exception {
        var store = KeyStore.getInstance("PKCS12");
        try (var in = Files.newInputStream(trust)) { store.load(in, PASSWORD); }
        var managers = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
        managers.init(store);
        var context = SSLContext.getInstance("TLS"); context.init(new KeyManager[0], managers.getTrustManagers(), null);
        return context;
    }
    private static String url(LanNode n) { return n.scheme() + "://localhost:" + n.port(); }
    private static HttpResponse<String> secureRequest(LanNode node, SSLContext context,
            String path, Map<String, String> data, boolean authenticated) throws Exception {
        try (var client = HttpClient.newBuilder().sslContext(context).connectTimeout(Duration.ofSeconds(3)).build()) {
            var request = HttpRequest.newBuilder(URI.create(url(node) + path)).timeout(Duration.ofSeconds(15));
            if (authenticated) request.header("X-Lan-Token", node.token());
            if (data != null) {
                var form = new StringJoiner("&");
                data.forEach((k,v) -> form.add(URLEncoder.encode(k, StandardCharsets.UTF_8) + "=" + URLEncoder.encode(v, StandardCharsets.UTF_8)));
                request.header("Content-Type", "application/x-www-form-urlencoded").POST(HttpRequest.BodyPublishers.ofString(form.toString()));
            }
            return client.send(request.build(), HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        }
    }
    @FunctionalInterface private interface Attempt { void run() throws Exception; }
    private static void rejects(Attempt attempt, String message) throws Exception {
        try { attempt.run(); } catch (IOException e) { check(true, message); return; }
        throw new AssertionError(message);
    }
    // Port 0 reserves TCP only; discovery additionally needs the same numeric UDP port.
    private static LanNode tlsDiscoveryNode(Path root, TlsSettings tls) throws Exception {
        var diagnostic = LanNode.class.getDeclaredField("discoveryMessage");
        diagnostic.setAccessible(true);
        String last = "";
        for (int attempt = 0; attempt < 32; attempt++) {
            int port = 20000 + java.util.concurrent.ThreadLocalRandom.current().nextInt(24000);
            var address = new InetSocketAddress("127.0.0.1", port);
            try (var tcp = new ServerSocket(); var udp = new DatagramSocket(null)) {
                tcp.bind(address); udp.bind(address);
            } catch (BindException busy) { last = busy.toString(); continue; }
            LanNode node;
            try { node = new LanNode("127.0.0.1", port, root, tls); }
            catch (BindException race) { last = race.toString(); continue; }
            node.start(); last = String.valueOf(diagnostic.get(node));
            if (last.equals("UDP discovery ready")) return node;
            node.close();
        }
        throw new AssertionError("No joint TCP/UDP fixture port: " + last);
    }
    private static void tls(Path root) throws Exception {
        Path aKey = identity(root, "a", "dns:localhost,ip:127.0.0.1");
        Path bKey = identity(root, "b", "dns:localhost,ip:127.0.0.1");
        Path otherKey = identity(root, "other", "dns:wrong.invalid");
        Path ab = trust(root, "trusted-ab", "a", "b");
        Path abc = trust(root, "trusted-abc", "a", "b", "other");
        var aTls = TlsSettings.load(aKey, ab, PASSWORD, false);
        var bTls = TlsSettings.load(bKey, ab, PASSWORD, true);
        var otherTls = TlsSettings.load(otherKey, ab, PASSWORD, false);
        var expanded = TlsSettings.load(aKey, abc, PASSWORD, false);
        try (var a = tlsDiscoveryNode(root.resolve("tls-a"), aTls);
             var b = tlsDiscoveryNode(root.resolve("tls-b"), bTls);
             var other = tlsDiscoveryNode(root.resolve("tls-other"), otherTls)) {
            var dashboard = secureRequest(a, aTls.context(), "/", null, false);
            check(dashboard.statusCode() == 200 && dashboard.body().contains("LAN Transfer"), "HTTPS dashboard is served");
            check(Set.of("TLSv1.2", "TLSv1.3").contains(dashboard.sslSession().orElseThrow().getProtocol()), "Modern TLS was negotiated");
            check(secureRequest(a, aTls.context(), "/api/status", null, false).statusCode() == 403, "TLS does not bypass the administration token");
            rejects(() -> new Wire.Client(null).get(url(a) + "/peer/index", 100), "Reject a self-signed server outside default trust");
            rejects(() -> new Wire.Client(aTls.context()).get(url(other) + "/peer/index", 100), "Reject an untrusted server certificate");
            rejects(() -> new Wire.Client(expanded.context()).get(url(other) + "/peer/index", 100), "Reject hostname mismatch even with a trusted certificate");
            rejects(() -> secureRequest(b, withoutIdentity(ab), "/peer/index", null, false), "mTLS refuses clients without a certificate");
            rejects(() -> secureRequest(b, otherTls.context(), "/peer/index", null, false), "mTLS refuses an untrusted client certificate");
            check(secureRequest(b, aTls.context(), "/peer/index", null, false).statusCode() == 200, "mTLS accepts a trusted peer certificate");
            check(secureRequest(b, bTls.context(), "/api/peers", Map.of("peers", "http://127.0.0.1:8080"), true).statusCode() == 400, "HTTPS mode refuses HTTP peer configuration");
            rejects(() -> new Wire.Client(aTls.context()).get("http://127.0.0.1:1", 100), "HTTPS client refuses plaintext transport");
            var found = PeerDiscovery.find(List.of(a.port(), b.port()), other.port());
            var listenerDiagnostic=LanNode.class.getDeclaredField("discoveryMessage");listenerDiagnostic.setAccessible(true);
            check(found.contains("https://127.0.0.1:" + a.port()) && found.contains("https://127.0.0.1:" + b.port()), "UDP preserves HTTPS scheme; expected=" + List.of("https://127.0.0.1:" + a.port(), "https://127.0.0.1:" + b.port()) + "; actual=" + found + "; listenerA=" + listenerDiagnostic.get(a) + "; listenerB=" + listenerDiagnostic.get(b));
            Manifest file = a.addShare(create(root, "tls-transfer.bin", 4 * Manifest.CHUNK_SIZE + 19), true);
            check(secureRequest(b, bTls.context(), "/api/peers", Map.of("peers", url(a)), true).statusCode() == 200, "Save HTTPS sources");
            check(secureRequest(b, bTls.context(), "/api/discover", Map.of(), true).body().contains(file.id()), "Discover manifests over TLS");
            check(secureRequest(b, bTls.context(), "/api/download", Map.of("id", file.id()), true).statusCode() == 200, "Start HTTPS transfer");
            await(() -> {
                try { return secureRequest(b, bTls.context(), "/api/status", null, true).body().contains("\"state\":\"COMPLETED\""); }
                catch (Exception e) { throw new RuntimeException(e); }
            }, 30, "TLS download completes");
            verifyOutput(b, file);
            byte[] block = new Wire.Client(aTls.context()).get(url(b) + "/peer/chunk?id=" + file.id() + "&index=0", Manifest.CHUNK_SIZE);
            check(Manifest.hash(block).equals(file.hashes().getFirst()), "Completed receiver forwards chunks over mTLS");
            check(secureRequest(b, bTls.context(), "/api/status", null, true).body().contains("\"mutualTls\":true"), "Status reports mTLS");
        }
        try { TlsSettings.load(aKey, ab, new char[0], false); throw new AssertionError("Empty password accepted"); }
        catch (IllegalArgumentException expected) { check(true, "Reject empty TLS password"); }
        System.out.println("PASS: HTTPS transfer, certificate trust, hostname verification, mTLS and HTTPS discovery");
    }
    private static void lifecycle(Path root) throws Exception {
        Path receiverRoot = root.resolve("cancel-receiver");
        Manifest file;
        Path completedOutput;
        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("cancel-seed"));
             var receiver = new LanNode("127.0.0.1", 0, receiverRoot)) {
            seed.start(); receiver.start();
            file = seed.addShare(create(root, "cancel.bin", 12 * Manifest.CHUNK_SIZE + 9), true);
            try (var slow = new IntegrationTest.Proxy(base(seed), 0, 200, false)) {
                peers(receiver, slow.url()); download(receiver, file);
                await(() -> received(receiver) > 0, 15, "some verified chunks arrive");
                check(request(receiver, "/api/remove", Map.of("id", file.id()), true).statusCode() == 400, "Cannot remove an active job");
                check(request(receiver, "/api/cancel", Map.of("id", file.id()), false).statusCode() == 403, "Cancel requires an administration token");
                post(receiver, "/api/cancel", Map.of("id", file.id()));
                await(() -> status(receiver).contains("\"state\":\"CANCELLED\"") && status(receiver).contains("\"running\":false"), 15, "cancellation settles");
                long bytes = received(receiver); Thread.sleep(350);
                check(received(receiver) == bytes, "Cancelled jobs stop receiving bytes");
                check(!request(receiver, "/peer/index", null, false).body().contains(file.id()), "Cancelled jobs stop advertising blocks");
                check(request(receiver, "/api/resume", Map.of("id", file.id()), true).statusCode() == 400, "Cancelled job cannot resume");
                check(Files.exists(receiverRoot.resolve("transfers").resolve(file.id()).resolve("cancelled")), "Cancellation checkpoint exists");
            }
        }
        try (var restored = new LanNode("127.0.0.1", 0, receiverRoot)) {
            restored.start();
            check(status(restored).contains("\"state\":\"CANCELLED\""), "Cancellation survives node restart");
            check(request(restored, "/api/download", Map.of("id", file.id()), true).statusCode() == 400, "Repeated download does not revive cancelled job");
            check(request(restored, "/api/remove", Map.of("id", "../outside"), true).statusCode() == 400, "Remove rejects unsafe IDs");
            check(request(restored, "/api/remove", Map.of("id", file.id()), false).statusCode() == 403, "Remove requires token");
            // An unexpected directory must not be recursively deleted.
            Path unexpected = receiverRoot.resolve("transfers").resolve(file.id()).resolve("keep-me");
            Files.createDirectory(unexpected);
            check(request(restored, "/api/remove", Map.of("id", file.id()), true).statusCode() == 500, "Refuse unexpected directory without deleting checkpoints");
            check(Files.exists(unexpected.getParent().resolve("manifest.txt")), "Failed removal keeps the manifest");
            Files.delete(unexpected);
            post(restored, "/api/remove", Map.of("id", file.id()));
            check(!Files.exists(receiverRoot.resolve("transfers").resolve(file.id())), "Remove deletes only the selected transfer directory");
            check(!status(restored).contains(file.id()), "Remove drops job from status");
        }
        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("final-seed"));
             var receiver = new LanNode("127.0.0.1", 0, receiverRoot)) {
            seed.start(); receiver.start(); seed.addShare(root.resolve("cancel.bin"), true);
            peers(receiver, base(seed)); download(receiver, file); completed(receiver, "redownload removed job");
            verifyOutput(receiver, file);
            try (var files = Files.list(receiverRoot.resolve("downloads"))) { completedOutput = files.findFirst().orElseThrow(); }
            check(request(receiver, "/api/cancel", Map.of("id", file.id()), true).statusCode() == 400, "A completed file is not cancelled");
            post(receiver, "/api/remove", Map.of("id", file.id()));
            check(Files.exists(completedOutput) && Manifest.hashFile(completedOutput).equals(file.id()), "Removal preserves the completed output");
        }
        try (var restored = new LanNode("127.0.0.1", 0, receiverRoot)) {
            restored.start();
            check(!status(restored).contains(file.id()), "Deleted jobs do not reappear on restart");
            check(Files.exists(completedOutput), "Completed output remains after restart");
        }
        System.out.println("PASS: cancellation, restart, guarded removal and preservation of completed files");
    }
    public static void main(String[] args) throws Exception {
        assertions = 0;
        Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "security-lifecycle-");
        System.out.println("Security and lifecycle data: " + root);
        tls(root); lifecycle(root);
        System.out.println("SECURITY AND LIFECYCLE TESTS PASSED (" + assertions + " assertions)");
    }
}
