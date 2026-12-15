package vn.doan.laptrinhmang;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/** Saves each verified block atomically. A disconnected peer never resets progress. */
final class DownloadJob {
    final Manifest manifest;
    final Path directory, output;
    private final ExecutorService tasks;
    private final Wire.Client client;
    private final TransferPolicy policy;
    private long createdAt = System.currentTimeMillis(), completedAt, totalDownloadedBytes, activeMillis, activeStartedAt, failedRequests;
    private volatile int knownAvailabilitySources;
    private final boolean[] done;
    private final AtomicBoolean running = new AtomicBoolean();
    private final ConcurrentHashMap<String, AtomicInteger> sourceBlocks = new ConcurrentHashMap<>();
    private final Deque<String> events = new ArrayDeque<>();
    private volatile List<String> peers;
    private volatile boolean pause, cancelled, removed;
    private volatile String state = "PAUSED", message = "Sẵn sàng tiếp tục";
    private volatile long sessionBytes, startedAt;
    private int round;
    private final AtomicInteger uploadedBlocks = new AtomicInteger();

    DownloadJob(Manifest manifest, Path transfers, Path downloads, List<String> peers, ExecutorService tasks) throws IOException {
        this(manifest, transfers, downloads, peers, tasks, new Wire.Client(null));
    }
    DownloadJob(Manifest manifest, Path transfers, Path downloads, List<String> peers,
                ExecutorService tasks, Wire.Client client) throws IOException {
        this(manifest, transfers, downloads, peers, tasks, client, new TransferPolicy());
    }
    DownloadJob(Manifest manifest, Path transfers, Path downloads, List<String> peers,
                ExecutorService tasks, Wire.Client client, TransferPolicy policy) throws IOException {
        this.manifest = manifest; this.tasks = tasks; this.peers = List.copyOf(peers); this.client = client; this.policy = policy;
        directory = transfers.resolve(manifest.id()); Files.createDirectories(directory);
        // Content prefix prevents different files with equal names from overwriting each other.
        String safeName = manifest.name().replaceAll("[<>:\"/\\\\|?*]", "_").replaceAll("[. ]+$", "_");
        if (safeName.length() > 180) safeName = safeName.substring(0, 180);
        output = downloads.resolve(manifest.id().substring(0, 12) + "-" + safeName);
        done = new boolean[manifest.hashes().size()];
        Wire.atomicWrite(directory.resolve("manifest.txt"), manifest.encode().getBytes(StandardCharsets.UTF_8));
        savePeers(); validateSaved(); restoreStatistics();
        cancelled = Files.exists(directory.resolve("cancelled"));
        if (Files.isRegularFile(output) && Files.size(output) == manifest.size()
                && Manifest.hashFile(output).equals(manifest.id())) {
            Arrays.fill(done, true); state = "COMPLETED"; message = "Tệp hoàn chỉnh, SHA-256 hợp lệ";
        }
        if (cancelled) { state = "CANCELLED"; message = "Phiên đã hủy; xóa phiên để tải lại từ đầu"; }
    }
    private void savePeers() throws IOException {
        Wire.atomicWrite(directory.resolve("peers.txt"), String.join("\n", peers).getBytes(StandardCharsets.UTF_8));
    }
    synchronized void setPeers(List<String> value) throws IOException {
        if (removed) return;
        peers = List.copyOf(value); savePeers();
    }
    private Path block(int index) { return directory.resolve(index + ".chunk"); }
    private synchronized void validateSaved() throws IOException {
        for (int i = 0; i < done.length; i++) {
            Path file = block(i);
            done[i] = false;
            if (Files.isRegularFile(file)) {
                done[i] = Files.size(file) == manifest.length(i) && Manifest.hashFile(file).equals(manifest.hashes().get(i));
                if (!done[i]) Files.delete(file);
            }
        }
    }
    synchronized void start() {
        if (cancelled || removed) throw new IllegalArgumentException("Phiên đã hủy; xóa phiên trước khi tải lại");
        if (state.equals("COMPLETED") || !running.compareAndSet(false, true)) return;
        pause = false; state = "DOWNLOADING"; message = "Đang tải các khối còn thiếu";
        sessionBytes = 0; startedAt = System.nanoTime(); activeStartedAt = startedAt; tasks.submit(this::run);
    }
    void pause() { pause = true; if (running.get()) message = "Đang dừng sau các khối đang xử lý"; }
    synchronized int count() { int n = 0; for (boolean value : done) if (value) n++; return n; }
    boolean isRunning() { return running.get(); }
    boolean isCompleted() { return state.equals("COMPLETED"); }
    boolean canShare() { return !cancelled && !removed && (count() > 0 || isCompleted()); }
    synchronized Map<String, Object> cancel() throws IOException {
        if (removed || isCompleted()) throw new IllegalArgumentException("Tệp đã hoàn tất; dùng Xóa phiên để bỏ lịch sử");
        Wire.atomicWrite(directory.resolve("cancelled"), new byte[]{1});
        cancelled = true; pause = true;
        state = running.get() ? "CANCELLING" : "CANCELLED";
        message = running.get() ? "Đang hủy; chờ các yêu cầu đang xử lý kết thúc" : "Đã hủy phiên tải";
        log("Đã yêu cầu hủy tải"); checkpoint();
        return json();
    }
    synchronized Map<String, Object> remove() throws IOException {
        if (running.get()) throw new IllegalArgumentException("Hãy hủy hoặc tạm dừng và chờ phiên dừng hẳn trước khi xóa");
        Path parent = directory.getParent().toRealPath();
        if (Files.isSymbolicLink(directory) || !directory.toRealPath().getParent().equals(parent))
            throw new IOException("Refuse transfer directory outside the data root");
        List<Path> files;
        try (var stream = Files.list(directory)) { files = stream.toList(); }
        for (Path file : files) {
            String name = file.getFileName().toString();
            if (!(name.matches("[0-9]+\\.chunk") || Set.of("manifest.txt", "peers.txt", "cancelled", "assembled.tmp", "statistics.properties").contains(name))
                    || Files.isDirectory(file, LinkOption.NOFOLLOW_LINKS))
                throw new IOException("Unexpected transfer entry; nothing removed: " + name);
        }
        removed = true;
        // No worker remains; peer reads and peer-list writes use the same monitor.
        // Keep the manifest until data deletion succeeds, so an I/O error remains recoverable.
        for (Path file : files) if (!file.getFileName().toString().equals("manifest.txt")) Files.deleteIfExists(file);
        Files.deleteIfExists(directory.resolve("manifest.txt"));
        Files.delete(directory);
        return Map.of("removed", true, "outputPreserved", Files.isRegularFile(output));
    }
    synchronized List<Integer> available() {
        var result = new ArrayList<Integer>();
        if (cancelled || removed) return result;
        for (int i = 0; i < done.length; i++) if (done[i]) result.add(i);
        return result;
    }
    synchronized byte[] readChunk(int index) throws IOException {
        int length = manifest.length(index);
        if (cancelled || removed || !done[index]) throw new FileNotFoundException("Chunk not available yet");
        byte[] bytes = null;
        try (var in = Files.newInputStream(block(index))) { bytes = in.readNBytes(length + 1); }
        catch (NoSuchFileException e) { /* Completed jobs can serve the final file after cleanup. */ }
        if (bytes == null && isCompleted()) {
            bytes = new byte[length];
            try (var input = new RandomAccessFile(output.toFile(), "r")) {
                input.seek((long)index * manifest.chunkSize()); input.readFully(bytes);
            }
        } else if (bytes == null) throw new FileNotFoundException("Chunk not available yet");
        if (bytes.length != length || !Manifest.hash(bytes).equals(manifest.hashes().get(index)))
            throw new IOException("Saved chunk failed verification");
        uploadedBlocks.incrementAndGet(); return bytes;
    }
    synchronized Map<String, Object> cleanupTemporary() throws IOException {
        if (running.get() || !isCompleted()) throw new IllegalArgumentException("Chỉ dọn khối khi tệp đã hoàn tất");
        if (!Files.isRegularFile(output) || Files.size(output) != manifest.size() || !Manifest.hashFile(output).equals(manifest.id()))
            throw new IOException("Tệp hoàn tất không còn đúng SHA-256; giữ nguyên các khối để phục hồi");
        int removed = 0; long freed = 0;
        for (int i = 0; i < done.length; i++) {
            Path chunk = block(i);
            if (Files.exists(chunk)) {
                long size = Files.size(chunk);
                if (Files.deleteIfExists(chunk)) { removed++; freed += size; }
            }
        }
        message = "Đã dọn " + removed + " khối tạm; giữ tệp hoàn tất và tiếp tục chia sẻ từ tệp đó.";
        return Map.of("removedChunks", removed, "freedBytes", freed);
    }
    synchronized long received() {
        long n = 0; for (int i = 0; i < done.length; i++) if (done[i]) n += manifest.length(i); return n;
    }
    private synchronized void log(String value) {
        events.addFirst(java.time.LocalTime.now().withNano(0) + " " + value);
        while (events.size() > 25) events.removeLast();
    }
    private void run() {
        try {
            // Revalidate after disk edits and before every explicit resume.
            validateSaved();
            while (!pause && !Thread.currentThread().isInterrupted()) {
                var missing = new ArrayList<Integer>();
                synchronized (this) { for (int i = 0; i < done.length; i++) if (!done[i]) missing.add(i); }
                if (missing.isEmpty()) { assemble(); return; }
                var plannedPeers = peers; String scheduledMode = policy.scheduler();
                var planner = scheduledMode.equals("rarest-first")
                        ? ChunkPlanner.refresh(plannedPeers, manifest, client, tasks, () -> pause || cancelled)
                        : ChunkPlanner.fallback(plannedPeers);
                knownAvailabilitySources = planner.knownSources();
                if (scheduledMode.equals("rarest-first")) missing = new ArrayList<>(planner.order(missing));
                long plannedAt = System.nanoTime();
                int before = count();
                for (int offset = 0; offset < missing.size() && !pause; offset += 4) {
                    if (!scheduledMode.equals(policy.scheduler()) || !plannedPeers.equals(peers)) break;
                    var batch = new ArrayList<Callable<Boolean>>();
                    for (int k = offset; k < Math.min(offset + 4, missing.size()); k++) {
                        int index = missing.get(k); batch.add(() -> fetch(index, planner.candidates(index, round)));
                    }
                    boolean any = false;
                    for (var future : tasks.invokeAll(batch)) any |= future.get();
                    checkpoint();
                    // Do not probe every remaining block when all sources are unavailable.
                    if (!any || System.nanoTime() - plannedAt >= 2_000_000_000L) break;
                }
                round++;
                if (pause) break;
                if (!scheduledMode.equals(policy.scheduler()) || !plannedPeers.equals(peers)) continue;
                if (count() == before) {
                    state = "WAITING"; message = "Nguồn chưa sẵn sàng. Tự thử lại sau 2 giây; giữ nguyên khối đã tải.";
                    Thread.sleep(2000);
                } else { state = "DOWNLOADING"; message = "Đang tải các khối còn thiếu"; }
            }
            state = "PAUSED"; message = "Đã lưu tiến độ. Nhấn Tiếp tục để tải phần còn thiếu.";
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); state = "PAUSED"; message = "Đã dừng; khối đã ghi vẫn còn trên đĩa";
        } catch (Exception e) {
            if (pause || cancelled) { state = "PAUSED"; message = "Đã dừng và giữ tiến độ"; }
            else { state = "ERROR"; message = "Lỗi: " + (e.getCause() == null ? e.getMessage() : e.getCause().getMessage()); log(message); }
        } finally {
            synchronized (this) {
                if (cancelled) { state = "CANCELLED"; message = "Đã hủy; có thể xóa phiên để dọn các khối tạm"; }
                if (activeStartedAt != 0) { activeMillis += Math.max(0, (System.nanoTime() - activeStartedAt) / 1_000_000); activeStartedAt = 0; }
                try { checkpoint(); } catch (IOException e) { System.err.println("Cannot save transfer statistics: " + e.getMessage()); }
                running.set(false);
            }
        }
    }
    private boolean fetch(int index, List<String> sources) throws IOException, InterruptedException {
        for (String peer : sources) {
            if (pause || cancelled) return false;
            byte[] bytes;
            try {
                bytes = client.get(peer + "/peer/chunk?id=" + manifest.id() + "&index=" + index, manifest.chunkSize(), () -> pause || cancelled);
                if (bytes.length != manifest.length(index) || !Manifest.hash(bytes).equals(manifest.hashes().get(index)))
                    throw new IOException("Khối sai kích thước hoặc SHA-256");
            } catch (IOException | IllegalArgumentException e) {
                synchronized (this) { failedRequests++; }
                log("Khối " + index + ": " + peer + " lỗi (" + e.getMessage() + "), thử nguồn kế tiếp"); continue;
            }
            if (cancelled || pause) return false;
            Wire.atomicWrite(block(index), bytes);
            synchronized (this) { done[index] = true; sessionBytes += bytes.length; totalDownloadedBytes += bytes.length; }
            state = "DOWNLOADING"; message = "Đang tải các khối còn thiếu";
            sourceBlocks.computeIfAbsent(peer, ignored -> new AtomicInteger()).incrementAndGet();
            log("Khối " + index + " đã xác minh từ " + peer); return true;
        }
        return false;
    }
    private void assemble() throws IOException {
        state = "VERIFYING"; message = "Ghép khối và kiểm tra SHA-256 toàn tệp";
        Path temp = directory.resolve("assembled.tmp");
        try (var out = Files.newOutputStream(temp)) {
            for (int i = 0; i < done.length; i++) Files.copy(block(i), out);
        }
        if (Files.size(temp) != manifest.size() || !Manifest.hashFile(temp).equals(manifest.id()))
            throw new IOException("SHA-256 toàn tệp không khớp. Kiểm tra nguồn và tiếp tục để xác minh lại khối.");
        synchronized (this) {
            if (cancelled) return;
            if (Files.exists(output)) {
                if (!Manifest.hashFile(output).equals(manifest.id())) throw new IOException("Tệp đích đã tồn tại với nội dung khác: " + output);
                Files.delete(temp);
            } else {
                try { Files.move(temp, output, StandardCopyOption.ATOMIC_MOVE); }
                catch (AtomicMoveNotSupportedException e) { Files.move(temp, output); }
            }
            state = "COMPLETED"; completedAt = System.currentTimeMillis(); message = "Hoàn tất. SHA-256 toàn tệp hợp lệ."; log(message);
        }
    }
    private long elapsedMillis() {
        return activeMillis + (activeStartedAt == 0 ? 0 : Math.max(0, (System.nanoTime() - activeStartedAt) / 1_000_000));
    }
    private static long number(Properties p, String key, long fallback) {
        long value = Long.parseLong(p.getProperty(key, Long.toString(fallback)));
        if (value < 0) throw new IllegalArgumentException("Negative saved statistic");
        return value;
    }
    private void restoreStatistics() {
        Path path = directory.resolve("statistics.properties");
        if (!Files.exists(path)) return;
        try {
            byte[] bytes;
            try (var in = Files.newInputStream(path)) { bytes = in.readNBytes(262145); }
            if (bytes.length > 262144) throw new IOException("Statistics file is too large");
            var p = new Properties(); p.load(new ByteArrayInputStream(bytes));
            if (!"1".equals(p.getProperty("format"))) throw new IOException("Unknown statistics format");
            long restoredCreated = number(p, "createdAt", createdAt), restoredCompleted = number(p, "completedAt", 0);
            long restoredBytes = number(p, "downloadedBytes", 0), restoredTime = number(p, "activeMillis", 0);
            long restoredFailures = number(p, "failedRequests", 0);
            int restoredUploads = Math.toIntExact(number(p, "uploadedChunks", 0));
            var restoredSources = new TreeMap<String, AtomicInteger>();
            for (String key : p.stringPropertyNames()) if (key.startsWith("source.")) {
                String peer = Wire.peer(new String(Base64.getUrlDecoder().decode(key.substring(7)), StandardCharsets.UTF_8));
                restoredSources.put(peer, new AtomicInteger(Math.toIntExact(number(p, key, 0))));
            }
            var restoredEvents = new ArrayDeque<String>();
            for (int i = 0; i < 25; i++) { String event = p.getProperty("event." + i); if (event != null) restoredEvents.addLast(event); }
            createdAt = restoredCreated; completedAt = restoredCompleted; totalDownloadedBytes = restoredBytes;
            activeMillis = restoredTime; failedRequests = restoredFailures; uploadedBlocks.set(restoredUploads);
            sourceBlocks.putAll(restoredSources); events.addAll(restoredEvents);
        } catch (Exception e) { System.err.println("Skip saved statistics (chunks are retained): " + e.getMessage()); }
    }
    synchronized void checkpoint() throws IOException {
        if (removed) return;
        var p = new Properties(); p.setProperty("format", "1");
        p.setProperty("createdAt", Long.toString(createdAt)); p.setProperty("completedAt", Long.toString(completedAt));
        p.setProperty("downloadedBytes", Long.toString(totalDownloadedBytes)); p.setProperty("activeMillis", Long.toString(elapsedMillis()));
        p.setProperty("failedRequests", Long.toString(failedRequests)); p.setProperty("uploadedChunks", Integer.toString(uploadedBlocks.get()));
        sourceBlocks.forEach((peer, n) -> p.setProperty("source." + Base64.getUrlEncoder().withoutPadding().encodeToString(peer.getBytes(StandardCharsets.UTF_8)), Integer.toString(n.get())));
        int i = 0; for (String event : events) p.setProperty("event." + i++, event);
        var out = new ByteArrayOutputStream(); p.store(out, "LAN transfer statistics");
        Wire.atomicWrite(directory.resolve("statistics.properties"), out.toByteArray());
    }
    synchronized Map<String, Object> json() {
        var result = new LinkedHashMap<String, Object>(manifest.json());
        result.put("state", state); result.put("message", message); result.put("completedChunks", count());
        result.put("received", received()); result.put("output", output.toString()); result.put("running", running.get());
        result.put("availableForPeers", canShare()); result.put("uploadedChunks", uploadedBlocks.get());
        double seconds = Math.max(0.001, (System.nanoTime() - startedAt) / 1e9);
        result.put("bytesPerSecond", running.get() ? (long)(sessionBytes / seconds) : 0);
        var usage = new TreeMap<String, Integer>(); sourceBlocks.forEach((p, n) -> usage.put(p, n.get()));
        result.put("sources", usage); result.put("events", List.copyOf(events));
        result.put("createdAt", createdAt); result.put("completedAt", completedAt);
        result.put("downloadedBytes", totalDownloadedBytes); result.put("activeMillis", elapsedMillis());
        result.put("averageBytesPerSecond", elapsedMillis() == 0 ? 0 : (long)(totalDownloadedBytes * 1000.0 / elapsedMillis()));
        result.put("failedRequests", failedRequests); result.put("scheduler", policy.scheduler());
        result.put("knownAvailabilitySources", knownAvailabilitySources);
        return result;
    }
}
