package vn.doan.laptrinhmang;

import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import static vn.doan.laptrinhmang.IntegrationTest.*;

/** Real HTTP evidence and bounded visualization, including corrupt-source fallback. */
public final class ObservabilityTest {
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Path root = Files.createTempDirectory(Path.of("target").toAbsolutePath(), "observability-");
        try (var seed = new LanNode("127.0.0.1", 0, root.resolve("seed"));
             var receiver = new LanNode("127.0.0.1", 0, root.resolve("receiver"))) {
            seed.start(); receiver.start();
            Manifest file = seed.addShare(create(root, "observed.bin", 3 * Manifest.CHUNK_SIZE + 7), true);
            try (var bad = new Proxy(base(seed), 0, 0, true)) {
                receiver.configureTransfer(0, "round-robin");
                peers(receiver, bad.url(), base(seed)); download(receiver, file);
                completed(receiver, "observed fallback"); verifyOutput(receiver, file);
                var report = receiver.transferSnapshot(file.id());
                var bins = (List<Map<String,Object>>)report.get("chunkBins");
                check(bins.size() == 4, "Small file has one cell per chunk");
                check(bins.stream().mapToInt(b -> (Integer)b.get("verified")).sum() == 4, "Every completed cell verified");
                check(bins.stream().mapToInt(b -> (Integer)b.get("active")).sum() == 0, "No stale in-flight cells");
                check(((Number)report.get("retryRequests")).longValue() > 0, "Corrupt requests counted as retries");
                check(((Number)report.get("failoverAttempts")).longValue() > 0, "Same-chunk fallback counted");
                var details = (List<Map<String,Object>>)report.get("sourceDetails");
                check(details.stream().mapToLong(d -> ((Number)d.get("bytes")).longValue()).sum() == file.size(), "Valid bytes match file including short last chunk");
                check(details.stream().anyMatch(d -> d.get("peer").equals(bad.url()) && ((Number)d.get("failures")).longValue() > 0), "Bad source has observed failures");
                check(status(receiver).contains("current-process"), "Observation scope exposed");
                check(status(receiver).contains("network"), "Network metadata present");
                check(request(receiver, "/api/status", null, false).statusCode() == 403, "Observation stays token guarded");
            }
        }
        var executor = Executors.newVirtualThreadPerTaskExecutor();
        try {
            String hash = "a".repeat(64);
            var huge = new Manifest(hash, "huge.bin", 100L * 1024 * 1024 * 1024, Manifest.CHUNK_SIZE,
                    Collections.nCopies(102400, hash));
            Path transfers = root.resolve("synthetic-metadata"), downloads = root.resolve("unused-output");
            Files.createDirectories(transfers); Files.createDirectories(downloads);
            var job = new DownloadJob(huge, transfers, downloads, List.of(), executor);
            var bins = (List<Map<String,Object>>)job.json().get("chunkBins");
            check(bins.size() <= 256, "100 GiB metadata remains bounded at 256 cells");
            check(bins.stream().mapToInt(b -> (Integer)b.get("total")).sum() == 102400, "Every chunk covered by bins");
            check((Integer)bins.get(0).get("from") == 0, "First bin starts at zero");
            check((Integer)bins.get(bins.size()-1).get("to") == 102399, "Last bin includes final chunk");
            var small = new Manifest(Manifest.hash(new byte[]{7}), "saved.bin", 1, Manifest.CHUNK_SIZE, List.of(Manifest.hash(new byte[]{7})));
            var original = new DownloadJob(small, transfers, downloads, List.of(), executor);
            Files.write(original.directory.resolve("0.chunk"), new byte[]{7});
            var restored = new DownloadJob(small, transfers, downloads, List.of(), executor);
            var restoredBins = (List<Map<String,Object>>)restored.json().get("chunkBins");
            check((Integer)restoredBins.get(0).get("restored") == 1, "Verified saved chunk is marked recovered");
            check(((List<?>)restored.json().get("sourceDetails")).isEmpty(), "Restored source is not invented");
        } finally { executor.shutdownNow(); }
        System.out.println("OBSERVABILITY TESTS PASSED (" + assertions + " assertions)");
    }
}
