package vn.doan.laptrinhmang;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;

/** Repeated transfers through production nodes, with isolated receiver storage per trial. */
public final class Benchmark {
    record Config(String sourceA, String sourceB, String id, int runs, int timeoutSeconds,
                  int limitKiB, String scheduler, List<String> cases, Path output, TlsSettings tls) {
        Config {
            sourceA = Wire.peer(sourceA); sourceB = Wire.peer(sourceB);
            cases = cases.stream().map(String::strip).toList();
            if (sourceA.equals(sourceB)) throw new IllegalArgumentException("Use two different source URLs");
            if (!Manifest.isHash(id) || runs < 1 || runs > 20 || timeoutSeconds < 1 || timeoutSeconds > 86400
                    || limitKiB < 0 || limitKiB > 1048576 || !Set.of("rarest-first", "round-robin").contains(scheduler)
                    || cases.isEmpty() || new HashSet<>(cases).size() != cases.size()
                    || !Set.of("a", "b", "ab").containsAll(cases)) throw new IllegalArgumentException("Invalid benchmark options");
            Objects.requireNonNull(output);
            if (tls != null && (!sourceA.startsWith("https://") || !sourceB.startsWith("https://")))
                throw new IllegalArgumentException("TLS benchmark requires HTTPS sources");
        }
    }
    record Trial(int sequence, int repetition, String mode, boolean success, boolean comparisonEligible,
                 double elapsedSeconds, Double mibPerSecond, long bytes, int chunksA, int chunksB,
                 String actualSha256, String error, Path directory) {
        Map<String, Object> json() {
            var row = new LinkedHashMap<String, Object>();
            row.put("sequence", sequence); row.put("repetition", repetition); row.put("case", mode);
            row.put("success", success); row.put("comparisonEligible", comparisonEligible);
            row.put("elapsedSeconds", elapsedSeconds); row.put("miBPerSecond", mibPerSecond); row.put("fileBytes", bytes);
            row.put("chunksA", chunksA); row.put("chunksB", chunksB); row.put("actualSha256", actualSha256);
            row.put("error", error); row.put("directory", directory.toString()); return row;
        }
    }
    record Run(Path directory, List<Trial> trials, Map<String, Object> summary) {
        boolean successful() { return trials.stream().allMatch(Trial::success); }
    }
    private static Manifest remote(Wire.Client client, String source, String id) throws Exception {
        var m = Manifest.decode(new String(client.get(source + "/peer/manifest?id=" + id, 7 * 1024 * 1024), StandardCharsets.UTF_8));
        if (!m.id().equals(id)) throw new IOException("Source returned a different file ID");
        return m;
    }
    static Run run(Config config) throws Exception {
        var client = new Wire.Client(config.tls == null ? null : config.tls.context());
        Manifest file = remote(client, config.sourceA, config.id), other = remote(client, config.sourceB, config.id);
        if (file.size() == 0) throw new IllegalArgumentException("Use a non-empty file for timing");
        if (file.size() != other.size() || !file.hashes().equals(other.hashes())) throw new IOException("Sources disagree on file metadata");
        Path base = config.output.toAbsolutePath().normalize(); Files.createDirectories(base);
        long required = Math.multiplyExact(2 * file.size(), (long)config.runs * config.cases.size());
        if (Files.getFileStore(base).getUsableSpace() < required + 16 * 1024 * 1024L)
            throw new IOException("Insufficient space for isolated trials; reduce the file size or number of runs");
        Path directory = Files.createTempDirectory(base, "run-");
        var trials = new ArrayList<Trial>(); int sequence = 0;
        for (int repetition = 1; repetition <= config.runs; repetition++) {
            var order = new ArrayList<>(config.cases); Collections.rotate(order, -(repetition - 1) % order.size());
            for (String mode : order) {
                Trial trial = trial(config, file, directory, ++sequence, repetition, mode);
                trials.add(trial);
                System.out.printf(Locale.ROOT, "%d/%d %s: %s, %.3f s, A=%d B=%d chunks%n", sequence,
                        config.runs * config.cases.size(), mode, trial.success ? "PASS" : "FAIL", trial.elapsedSeconds, trial.chunksA, trial.chunksB);
                // Write after every trial so a later failure does not erase earlier evidence.
                writeReports(config, file, directory, trials);
            }
        }
        return new Run(directory, List.copyOf(trials), summary(trials));
    }
    private static Trial trial(Config config, Manifest file, Path parent, int sequence, int repetition, String mode) throws Exception {
        Path directory = parent.resolve(String.format(Locale.ROOT, "%02d-%s", sequence, mode)); Files.createDirectory(directory);
        var sourceList = switch (mode) {
            case "a" -> List.of(config.sourceA); case "b" -> List.of(config.sourceB);
            default -> List.of(config.sourceA, config.sourceB);
        };
        LanNode node = null; Thread hook = null; boolean success = false;
        String actual = null, error = null; double elapsed = 0; long started = 0;
        Map<String, Object> snapshot = Map.of(), evidence = Map.of();
        try {
            node = new LanNode("127.0.0.1", 0, directory.resolve("node"), config.tls); node.start();
            LanNode owned = node; hook = new Thread(owned::close); Runtime.getRuntime().addShutdownHook(hook);
            node.setPeers(String.join("\n", sourceList)); node.configureTransfer(config.limitKiB, config.scheduler);
            started = System.nanoTime(); long deadline = started + config.timeoutSeconds * 1_000_000_000L;
            node.download(file.id());
            while (true) {
                snapshot = node.transferSnapshot(file.id()); String state = (String)snapshot.get("state");
                if (state.equals("COMPLETED") && Boolean.FALSE.equals(snapshot.get("running"))) break;
                if (Set.of("ERROR", "CANCELLED").contains(state)) throw new IOException("Transfer state " + state + ": " + snapshot.get("message"));
                if (System.nanoTime() >= deadline) throw new java.net.SocketTimeoutException("Trial completion timeout");
                Thread.sleep(25);
            }
            elapsed = (System.nanoTime() - started) / 1e9;
            Path output = Path.of((String)snapshot.get("output")); actual = Manifest.hashFile(output);
            if (!actual.equals(file.id()) || Files.size(output) != file.size()) throw new IOException("Independent output verification failed");
            success = true;
        } catch (InterruptedException e) { Thread.currentThread().interrupt(); throw e; }
        catch (Exception e) {
            if (elapsed == 0 && started != 0) elapsed = (System.nanoTime() - started) / 1e9;
            error = Objects.toString(e.getMessage(), e.getClass().getSimpleName());
        } finally {
            if (node != null) {
                node.close();
                try { snapshot = node.transferSnapshot(file.id()); } catch (IllegalArgumentException ignored) { }
                evidence = node.evidence();
            }
            if (hook != null) try { Runtime.getRuntime().removeShutdownHook(hook); } catch (IllegalStateException ignored) { }
        }
        @SuppressWarnings("unchecked") var sources = (Map<String, Integer>)snapshot.getOrDefault("sources", Map.of());
        int a = sources.getOrDefault(config.sourceA, 0), b = sources.getOrDefault(config.sourceB, 0);
        boolean eligible = success && switch (mode) { case "a" -> a > 0 && b == 0; case "b" -> b > 0 && a == 0; default -> a > 0 && b > 0; };
        var trial = new Trial(sequence, repetition, mode, success, eligible, elapsed,
                success ? file.size() / 1048576.0 / Math.max(elapsed, .000000001) : null, file.size(), a, b, actual, error, directory);
        var details = new LinkedHashMap<String, Object>(trial.json()); details.put("evidence", evidence);
        details.put("expectedSha256", file.id()); details.put("independentHashMatches", actual == null ? null : success);
        write(directory.resolve("trial.json"), Wire.json(details));
        return trial;
    }
    private static Double median(List<Double> values) {
        if (values.isEmpty()) return null;
        var sorted = values.stream().sorted().toList(); int mid = sorted.size() / 2;
        return sorted.size() % 2 == 0 ? (sorted.get(mid - 1) + sorted.get(mid)) / 2 : sorted.get(mid);
    }
    private static Map<String, Object> summary(List<Trial> trials) {
        var result = new LinkedHashMap<String, Object>(); var cases = new LinkedHashMap<String, Object>();
        var rates = new HashMap<String, Double>();
        for (String mode : List.of("a", "b", "ab")) {
            var selected = trials.stream().filter(t -> t.mode.equals(mode)).toList();
            if (selected.isEmpty()) continue;
            var eligible = selected.stream().filter(Trial::comparisonEligible).toList();
            Double rate = median(eligible.stream().map(Trial::mibPerSecond).toList());
            var row = new LinkedHashMap<String, Object>();
            row.put("trials", selected.size()); row.put("successful", selected.stream().filter(Trial::success).count());
            row.put("comparisonEligible", eligible.size()); row.put("medianMiBPerSecond", rate);
            row.put("medianElapsedSeconds", median(eligible.stream().map(Trial::elapsedSeconds).toList()));
            cases.put(mode, row); if (rate != null) rates.put(mode, rate);
        }
        result.put("cases", cases);
        result.put("twoSourceSpeedupVsA", rates.containsKey("a") && rates.containsKey("ab") && rates.get("a") > 0 ? rates.get("ab") / rates.get("a") : null);
        result.put("failedTrials", trials.stream().filter(t -> !t.success).count()); return result;
    }
    private static void writeReports(Config config, Manifest file, Path directory, List<Trial> trials) throws IOException {
        var report = new LinkedHashMap<String, Object>();
        report.put("format", "LANFILE-BENCHMARK/1"); report.put("updatedAt", Instant.now().toString()); report.put("file", file.json());
        report.put("sources", Map.of("a", config.sourceA, "b", config.sourceB));
        report.put("scope", loopback(config.sourceA) && loopback(config.sourceB) ? "loopback-addresses" : "user-configured-addresses");
        report.put("physicalHostsVerified", false);
        report.put("settings", Map.of("scheduler", config.scheduler, "downloadLimitKiB", config.limitKiB, "runs", config.runs, "cases", config.cases));
        report.put("timing", "From download request through COMPLETED and saved checkpoint; includes manifest, transfer, assembly and application hashing, excludes independent rehash; polling interval 25 ms");
        report.put("plannedTrials", config.runs * config.cases.size()); report.put("finishedTrials", trials.size());
        report.put("complete", trials.size() == config.runs * config.cases.size());
        report.put("summary", summary(trials)); report.put("trials", trials.stream().map(Trial::json).toList());
        write(directory.resolve("report.json"), Wire.json(report));
        var csv = new StringBuilder("Sequence,Repetition,Case,Name,Success,ComparisonEligible,ElapsedSeconds,MiBPerSecond,FileBytes,ChunksA,ChunksB,ActualSha256,Error\r\n");
        for (var t : trials) {
            List<Object> cells = Arrays.asList(t.sequence, t.repetition, t.mode, file.name(), t.success, t.comparisonEligible,
                    t.elapsedSeconds, t.mibPerSecond, t.bytes, t.chunksA, t.chunksB, t.actualSha256, t.error);
            csv.append(String.join(",", cells.stream().map(Benchmark::csv).toList())).append("\r\n");
        }
        write(directory.resolve("trials.csv"), "\ufeff" + csv);
    }
    private static boolean loopback(String url) {
        String host = URI.create(url).getHost();
        return host.equalsIgnoreCase("localhost") || host.startsWith("127.") || host.equals("[::1]") || host.equals("::1");
    }
    private static String csv(Object value) {
        if (value == null) return "";
        String text = value.toString();
        if (value instanceof String && !text.stripLeading().isEmpty() && "=+-@".indexOf(text.stripLeading().charAt(0)) >= 0) text = "'" + text;
        return "\"" + text.replace("\"", "\"\"") + "\"";
    }
    private static void write(Path path, String text) throws IOException { Wire.atomicWrite(path, text.getBytes(StandardCharsets.UTF_8)); }
    private static String required(Map<String, String> options, String name) {
        String value = options.get(name); if (value == null || value.isBlank()) throw new IllegalArgumentException("Missing " + name); return value;
    }
    public static void main(String[] args) throws Exception {
        var allowed = Set.of("--source-a", "--source-b", "--id", "--runs", "--timeout-seconds", "--limit-kib", "--scheduler", "--cases", "--out", "--tls-keystore", "--tls-truststore", "--tls-client-auth");
        var options = new HashMap<String, String>();
        for (int i = 0; i < args.length; i += 2) {
            if (i + 1 >= args.length || !allowed.contains(args[i]) || options.putIfAbsent(args[i], args[i + 1]) != null)
                throw new IllegalArgumentException("Invalid/duplicate benchmark argument: " + args[i]);
        }
        var config = new Config(required(options, "--source-a"), required(options, "--source-b"), required(options, "--id"),
                Integer.parseInt(options.getOrDefault("--runs", "3")), Integer.parseInt(options.getOrDefault("--timeout-seconds", "300")),
                Integer.parseInt(options.getOrDefault("--limit-kib", "0")), options.getOrDefault("--scheduler", "rarest-first"),
                Arrays.asList(options.getOrDefault("--cases", "a,b,ab").split(",", -1)), Path.of(options.getOrDefault("--out", "benchmark-results")), Main.tlsSettings(options));
        Run result = run(config); System.out.println("Benchmark results: " + result.directory);
        System.out.println(Wire.json(result.summary));
        if (!result.successful()) System.exit(1);
    }
}
