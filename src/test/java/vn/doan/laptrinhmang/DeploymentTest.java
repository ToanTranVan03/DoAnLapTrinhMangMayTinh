package vn.doan.laptrinhmang;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import static vn.doan.laptrinhmang.IntegrationTest.*;

/** Persistent sharing choices plus measurements through real production receivers. */
public final class DeploymentTest {
    private static void sharing(Path root) throws Exception {
        Path sourceRoot = root.resolve("sharing-source"), original = sourceRoot.resolve("shared/original.bin");
        Files.createDirectories(original.getParent()); create(original.getParent(), "original.bin", 2 * Manifest.CHUNK_SIZE + 17);
        Manifest before = Manifest.create(original);
        try (var source = new LanNode("127.0.0.1", 0, sourceRoot)) {
            source.start();
            check(request(source, "/peer/index", null, false).body().contains(before.id()), "Files in shared are advertised initially");

            Path renamed = original.resolveSibling("renamed.bin");
            Files.move(original, renamed);
            check(!request(source, "/peer/index", null, false).body().contains(before.id()), "Moved or renamed file is not advertised");
            check(request(source, "/peer/availability?id=" + before.id(), null, false).statusCode() == 404, "Moved file has no availability");
            check(status(source).contains("\"availableForPeers\":false"), "Missing share reports unavailable");
            Files.move(renamed, original);
            check(request(source, "/peer/index", null, false).body().contains(before.id()), "Restored source is advertised");
            Files.copy(original, renamed);
            Files.delete(original);
            check(!request(source, "/peer/catalog", null, false).body().contains(before.id()), "Deleted file is not advertised");
            Files.move(renamed, original);
            source.addShare(original, true);
            byte[] originalBytes = Files.readAllBytes(original);
            byte[] modifiedBytes = originalBytes.clone(); modifiedBytes[0] ^= 1;
            Files.write(original, modifiedBytes);
            Files.setLastModifiedTime(original, java.nio.file.attribute.FileTime.fromMillis(System.currentTimeMillis() + 2000));
            check(!request(source, "/peer/index", null, false).body().contains(before.id()), "Same-sized changed content is not advertised");
            check(request(source, "/peer/chunk?id=" + before.id() + "&index=0", null, false).statusCode() == 404, "Changed file cannot serve old manifest");
            Manifest changed = source.addShare(original, true);
            check(!changed.id().equals(before.id()) && request(source, "/peer/index", null, false).body().contains(changed.id()), "Changed file can be explicitly republished");
            Files.write(original, originalBytes);
            source.addShare(original, true);
            check(request(source, "/peer/index", null, false).body().contains(before.id()), "Original content can be republished");

            check(request(source, "/api/sharing", Map.of("id", before.id(), "enabled", "false"), false).statusCode() == 403, "Sharing control requires token");
            check(request(source, "/api/sharing", Map.of("id", before.id(), "enabled", "maybe"), true).statusCode() == 400, "Reject invalid sharing flag");
            check(request(source, "/api/sharing", Map.of("id", "../outside", "enabled", "false"), true).statusCode() == 400, "Reject invalid sharing ID");
            check(request(source, "/api/sharing", Map.of("id", "0".repeat(64), "enabled", "false"), true).statusCode() == 400, "Unknown files cannot create sharing preferences");
            post(source, "/api/sharing", Map.of("id", before.id(), "enabled", "false"));
            post(source, "/api/sharing", Map.of("id", before.id(), "enabled", "false"));
            check(!request(source, "/peer/index", null, false).body().contains(before.id()), "Disabled ID is omitted from peer index");
            check(!request(source, "/peer/catalog", null, false).body().contains(before.id()), "Disabled ID is omitted from peer catalog");
            for (String endpoint : List.of("manifest", "availability", "chunk"))
                check(request(source, "/peer/" + endpoint + "?id=" + before.id() + "&index=0", null, false).statusCode() == 404, "Disabled file refuses " + endpoint);
            check(Files.exists(original) && Manifest.hashFile(original).equals(before.id()), "Unsharing preserves original bytes");
            Path updatedPath = create(root, "republish.bin", Manifest.CHUNK_SIZE + 3);
            Manifest oldMetadata = source.addShare(updatedPath, true);
            Files.write(updatedPath, new byte[]{7}, StandardOpenOption.APPEND);
            Manifest newMetadata = source.addShare(updatedPath, true);
            String refreshedIndex = request(source, "/peer/index", null, false).body();
            check(!refreshedIndex.contains(oldMetadata.id()), "Republishing a changed path removes stale metadata");
            check(refreshedIndex.contains(newMetadata.id()), "Republishing advertises the updated identity");
            source.addShare(original, true);
            check(request(source, "/peer/index", null, false).body().contains(before.id()), "Explicit publish enables sharing again");
            post(source, "/api/sharing", Map.of("id", before.id(), "enabled", "false"));
        }
        // A changed file at the same path must not become public after restarting.
        Files.write(original, new byte[]{1,2,3}, StandardOpenOption.APPEND);
        Manifest current = Manifest.create(original); Path receiverRoot = root.resolve("sharing-receiver");
        try (var source = new LanNode("127.0.0.1", 0, sourceRoot);
             var receiver = new LanNode("127.0.0.1", 0, receiverRoot)) {
            source.start(); receiver.start();
            check(!request(source, "/peer/index", null, false).body().contains(current.id()), "Disabled path stays private when content changes");
            check(status(source).contains("\"sharingEnabled\":false"), "Status retains disabled sharing across restart");
            post(source, "/api/sharing", Map.of("id", current.id(), "enabled", "true"));
            check(request(source, "/peer/index", null, false).body().contains(current.id()), "Sharing can be re-enabled without copying or deleting the file");
            peers(receiver, base(source)); download(receiver, current); completed(receiver, "sharing receiver"); verifyOutput(receiver, current);
            post(receiver, "/api/sharing", Map.of("id", current.id(), "enabled", "false"));
            check(!request(receiver, "/peer/index", null, false).body().contains(current.id()), "Unsharing blocks automatic seeding too");
            check(status(receiver).contains("\"availableForPeers\":false") && status(receiver).contains("\"canProvideChunks\":true"), "Disabled seeding keeps verified data");
            Path output;
            try (var files = Files.list(receiverRoot.resolve("downloads"))) { output = files.findFirst().orElseThrow(); }
            receiver.addShare(output, true);
            post(receiver, "/api/sharing", Map.of("id", current.id(), "enabled", "false"));
            check(!request(receiver, "/peer/index", null, false).body().contains(current.id()), "A manual share cannot bypass a disabled auto-seed of the same ID");
            verifyOutput(receiver, current);
        }
        try (var receiver = new LanNode("127.0.0.1", 0, receiverRoot)) {
            receiver.start();
            check(!request(receiver, "/peer/index", null, false).body().contains(current.id()), "Disabled manual share and job remain disabled after restart");
            post(receiver, "/api/sharing", Map.of("id", current.id(), "enabled", "true"));
            byte[] block = Wire.get(base(receiver) + "/peer/chunk?id=" + current.id() + "&index=0", Manifest.CHUNK_SIZE);
            check(Manifest.hash(block).equals(current.hashes().getFirst()), "Re-enabled receiver still serves verified bytes");
        }
        System.out.println("PASS: durable sharing controls, changed paths, automatic seeds and original file preservation");
    }
    private static void benchmarks(Path root) throws Exception {
        try (var a = new LanNode("127.0.0.1", 0, root.resolve("bench-a"));
             var b = new LanNode("127.0.0.1", 0, root.resolve("bench-b"))) {
            a.start(); b.start();
            Path sample = create(root, "=benchmark.bin", 2 * Manifest.CHUNK_SIZE + 33);
            Manifest file = a.addShare(sample, true); b.addShare(sample, true);
            Path output = root.resolve("bench-results"); Files.createDirectory(output);
            Path sentinel = output.resolve("keep.txt"); Files.writeString(sentinel, "keep");
            var config = new Benchmark.Config(base(a), base(b), file.id(), 2, 20, 0, "rarest-first", List.of("a", "ab"), output, null);
            var result = Benchmark.run(config);
            check(result.successful() && result.trials().size() == 4, "Benchmark repeats both cases");
            check(result.trials().stream().map(Benchmark.Trial::mode).toList().equals(List.of("a","ab","ab","a")), "Benchmark rotates case order across repetitions");
            check(result.trials().stream().map(Benchmark.Trial::directory).distinct().count() == 4, "Each trial uses fresh receiver storage");
            check(result.trials().stream().allMatch(t -> t.success() && file.id().equals(t.actualSha256())), "Every benchmark output is independently rehashed");
            check(result.trials().stream().allMatch(Benchmark.Trial::comparisonEligible), "Both sources actually contribute in eligible two-source trials");
            check(result.trials().stream().allMatch(t -> t.elapsedSeconds() > 0 && t.mibPerSecond() > 0), "Successful benchmark timings and throughput are populated");
            check(result.summary().get("twoSourceSpeedupVsA") instanceof Number, "Report compares medians when both conditions are eligible");
            String report = Files.readString(result.directory().resolve("report.json"));
            check(report.contains("\"complete\":true") && report.contains("\"plannedTrials\":4"), "Report distinguishes a complete repeated run");
            check(report.contains("\"scope\":\"loopback-addresses\"") && report.contains("\"physicalHostsVerified\":false"), "Loopback results are not marked as physical LAN results");
            check(Files.readString(result.directory().resolve("trials.csv"), StandardCharsets.UTF_8).contains("'=benchmark.bin"), "CSV protects a filename beginning with a formula character");
            check(Files.readString(sentinel).equals("keep"), "Benchmark never overwrites existing output files");
            for (var trial : result.trials()) check(Files.exists(trial.directory().resolve("trial.json")), "Per-trial evidence is saved");
            var again = Benchmark.run(new Benchmark.Config(base(a), base(b), file.id(), 1, 20, 0, "round-robin", List.of("a"), output, null));
            check(!again.directory().equals(result.directory()) && Files.exists(result.directory().resolve("report.json")), "Later benchmarks use another directory");
            try (var corrupt = new IntegrationTest.Proxy(base(a), 0, 0, true)) {
                var failed = Benchmark.run(new Benchmark.Config(corrupt.url(), base(b), file.id(), 1, 1, 0, "rarest-first", List.of("a","ab"), output, null));
                check(!failed.successful() && failed.trials().size() == 2, "A failed trial does not prevent later evidence collection");
                var first = failed.trials().getFirst(); var fallback = failed.trials().getLast();
                check(!first.success() && first.mibPerSecond() == null && first.actualSha256() == null, "Failed trials never have successful throughput/hash fields");
                check(Files.readString(first.directory().resolve("trial.json")).contains("\"independentHashMatches\":null"), "A timeout is not reported as a performed hash comparison");
                check(fallback.success() && fallback.chunksA() == 0 && fallback.chunksB() > 0 && !fallback.comparisonEligible(), "Two configured sources with one actual contributor are ineligible for comparison");
                check(failed.summary().get("twoSourceSpeedupVsA") == null, "Do not calculate a speedup from failed or ineligible cases");
                check(((Number)failed.summary().get("failedTrials")).intValue() == 1, "Count failed trials in the summary");
            }
            try { new Benchmark.Config(base(a), base(a), file.id(), 1, 10, 0, "rarest-first", List.of("a"), output, null); throw new AssertionError("Duplicate peer accepted"); }
            catch (IllegalArgumentException expected) { check(true, "Reject duplicate source URLs"); }
            try { new Benchmark.Config(base(a), base(b), "../outside", 1, 10, 0, "rarest-first", List.of("a"), output, null); throw new AssertionError("Invalid ID accepted"); }
            catch (IllegalArgumentException expected) { check(true, "Reject unsafe benchmark IDs"); }
        }
        System.out.println("PASS: repeated measurements, fresh data, independent hashes and honest failure/source reporting");
    }
    public static void main(String[] args) throws Exception {
        assertions = 0; Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "deployment-");
        System.out.println("Deployment test data: " + root); sharing(root); benchmarks(root);
        System.out.println("DEPLOYMENT TESTS PASSED (" + assertions + " assertions)");
    }
}
