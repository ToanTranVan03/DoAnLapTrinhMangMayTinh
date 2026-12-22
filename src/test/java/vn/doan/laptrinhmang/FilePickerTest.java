package vn.doan.laptrinhmang;

import java.net.URI;
import java.net.http.*;
import java.nio.file.*;
import java.util.*;
import static vn.doan.laptrinhmang.IntegrationTest.*;

public final class FilePickerTest {
    public static void main(String[] args) throws Exception {
        System.setProperty("java.awt.headless", "true");
        Path dir = Files.createTempDirectory("picker-");
        try (var node = new LanNode("127.0.0.1", 0, dir.resolve("node"))) {
            node.start();
            String route = "/api/pick-file";
            check(request(node, route, Map.of(), false).statusCode() == 403, "requires token");
            check(request(node, route, null, true).statusCode() == 405, "requires POST");
            check(request(node, route, Map.of(), true).statusCode() == 403, "requires origin");
            for (String origin : List.of("null", "https://example.invalid", base(node))) {
                var request = HttpRequest.newBuilder(URI.create(base(node) + route))
                    .header("X-Lan-Token", node.token()).header("Origin", origin)
                    .header("Sec-Fetch-Site", "same-origin").POST(HttpRequest.BodyPublishers.noBody()).build();
                var response = HTTP.send(request, HttpResponse.BodyHandlers.ofString());
                check(response.statusCode() == (origin.equals(base(node)) ? 400 : 403), "origin or headless");
            }
            check(LocalFilePicker.describe(null).equals(Map.of("cancelled", true)), "cancel");
            for (Path path : List.of(dir, dir.resolve("missing"))) {
                try { LocalFilePicker.describe(path); throw new AssertionError("invalid file"); }
                catch (IllegalArgumentException expected) { check(true, "invalid file rejected"); }
            }
            for (Path invalid : List.of(dir.resolve("missing-share.bin"), dir)) {
                var rejected = request(node, "/api/share", Map.of("path", invalid.toString()), true);
                check(rejected.statusCode() == 400, "invalid manual share is a client error, not HTTP 500");
            }
            for (String type : List.of("mp4", "mkv", "png", "mp3", "pdf", "docx", "xlsx", "pptx", "zip", "bin")) {
                String name = "Tệp kiểm thử có dấu." + type;
                Path file = Files.writeString(dir.resolve(name), "fixture " + type);
                var info = LocalFilePicker.describe(file);
                check(name.equals(info.get("name")) && info.get("size").equals(Files.size(file)), "metadata");
                String before = request(node, "/peer/catalog", null, false).body();
                check(!before.contains(name), "no publication on select");
                post(node, "/api/share", Map.of("path", info.get("path").toString()));
                String after = request(node, "/peer/catalog", null, false).body();
                check(after.contains(name) && !after.contains(dir.getFileName().toString()), "peer metadata");
                check(!Files.exists(dir.resolve("node/shared").resolve(name)), "no shared copy");
            }
            System.out.println("FILE PICKER TESTS PASSED (" + assertions + " assertions)");
        }
    }
}
