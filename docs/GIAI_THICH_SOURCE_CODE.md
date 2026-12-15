# Giải thích source code

Đường dẫn tương đối với src/main/java/vn/doan/laptrinhmang/. Mở kèm DOI_CHIEU_GIAO_THUC_VA_CODE.md để tra vị trí.
## Main

Điểm vào và CLI.

### main

Bắt đầu dòng 7.

~~~java
    public static void main(String[] args) throws Exception {
        var options = new HashMap<String, String>();
        for (int i = 0; i < args.length; i += 2) {
            if (i + 1 >= args.length || !args[i].matches("--(port|data|bind|tls-keystore|tls-truststore|tls-client-auth)")) {
~~~

### tlsSettings

Bắt đầu dòng 29.

~~~java
    static TlsSettings tlsSettings(Map<String, String> options) throws Exception {
        TlsSettings tls = null;
        boolean hasTls = options.keySet().stream().anyMatch(k -> k.startsWith("--tls-"));
        if (hasTls) {
~~~

## LanNode

HTTP server và API quản trị/peer.

### handle

Bắt đầu dòng 173.

~~~java
    private void handle(HttpExchange exchange) throws IOException {
        try {
            String path = exchange.getRequestURI().getPath();
            var query = Wire.form(exchange.getRequestURI().getRawQuery());
~~~

### handlePeer

Bắt đầu dòng 267.

~~~java
    private void handlePeer(HttpExchange ex, String path, Map<String, String> query) throws IOException {
        if (path.equals("/peer/index")) {
            send(ex, 200, "text/plain", String.join("\n", advertised().keySet())); return;
        }
~~~

### download

Bắt đầu dòng 360.

~~~java
    Object download(String id) throws IOException, InterruptedException {
        if (!Manifest.isHash(id)) throw new IllegalArgumentException("ID phải là SHA-256");
        synchronized (this) {
            if (closed) throw new IllegalArgumentException("Node is stopping");
~~~

### remoteManifest

Bắt đầu dòng 355.

~~~java
    private Manifest remoteManifest(String peer, String id) throws IOException, InterruptedException {
        networkEvent("[HTTP] GET manifest từ " + peer);
        var m = Manifest.decode(new String(client.get(peer + "/peer/manifest?id=" + id, 7 * 1024 * 1024), StandardCharsets.UTF_8));
        if (!m.id().equals(id)) throw new IOException("Manifest trả sai ID"); return m;
~~~

### discover

Bắt đầu dòng 335.

~~~java
    private Map<String, Object> discover() throws InterruptedException {
        var files = new LinkedHashMap<String, Map<String, Object>>(); var health = new ArrayList<Object>();
        for (String peer : peers) {
            try {
~~~

### startJob

Bắt đầu dòng 329.

~~~java
    private synchronized void startJob(DownloadJob job) {
        if (closed) throw new IllegalArgumentException("Node is stopping");
        if (!job.isRunning() && !job.isCompleted() && jobs.values().stream().filter(DownloadJob::isRunning).count() >= 4)
            throw new IllegalArgumentException("Tối đa 4 phiên tải đồng thời; tạm dừng một phiên trước");
~~~

### networkSnapshot

Bắt đầu dòng 35.

~~~java
    private synchronized Map<String, Object> networkSnapshot() throws SocketException {
        var ipv4 = new TreeSet<String>();
        for (var adapter : Collections.list(NetworkInterface.getNetworkInterfaces())) if (adapter.isUp())
            for (var address : Collections.list(adapter.getInetAddresses()))
~~~

### evidence

Bắt đầu dòng 386.

~~~java
    Map<String, Object> evidence() throws SocketException {
        var addresses = new TreeSet<String>();
        for (var adapter : Collections.list(NetworkInterface.getNetworkInterfaces())) if (adapter.isUp())
            for (var address : Collections.list(adapter.getInetAddresses())) if (address instanceof Inet4Address)
~~~

## PeerDiscovery

UDP broadcast, nonce và phản hồi.

### listen

Bắt đầu dòng 25.

~~~java
    private void listen() {
        byte[] bytes = new byte[128];
        while (!socket.isClosed()) {
            try {
~~~

### find

Bắt đầu dòng 52.

~~~java
    static List<String> find(List<Integer> ports, int ownPort) throws IOException {
        var targets = new LinkedHashSet<InetAddress>();
        var local = new HashSet<InetAddress>();
        targets.add(InetAddress.getByName("127.0.0.1")); local.add(InetAddress.getByName("127.0.0.1"));
~~~

### ports

Bắt đầu dòng 37.

~~~java
    static List<Integer> ports(String text) {
        var ports = new TreeSet<Integer>();
        for (String part : text.split(",")) {
            String[] range = part.strip().split("-", -1);
~~~

## Wire

HTTP client, giới hạn phản hồi, form, JSON và ghi nguyên tử.

### get

Bắt đầu dòng 15.

~~~java
        byte[] get(String url, int maxBytes) throws IOException, InterruptedException {
            return get(url, maxBytes, () -> false);
        }
        byte[] get(String url, int maxBytes, BooleanSupplier stopped) throws IOException, InterruptedException {
~~~

### peer

Bắt đầu dòng 56.

~~~java
    static String peer(String value) {
        var uri = URI.create(value.strip());
        if (!("http".equals(uri.getScheme()) || "https".equals(uri.getScheme())) || uri.getHost() == null || uri.getUserInfo() != null
                || uri.getQuery() != null || uri.getFragment() != null
~~~

### form

Bắt đầu dòng 65.

~~~java
    static Map<String, String> form(String value) {
        var result = new HashMap<String, String>();
        if (value == null || value.isEmpty()) return result;
        for (String pair : value.split("&")) {
~~~

### atomicWrite

Bắt đầu dòng 75.

~~~java
    static void atomicWrite(Path target, byte[] data) throws IOException {
        Path temp = Files.createTempFile(target.getParent(), ".writing-", ".tmp");
        try {
            Files.write(temp, data);
~~~

### json

Bắt đầu dòng 96.

~~~java
    static String json(Object value) {
        if (value == null) return "null";
        if (value instanceof Number || value instanceof Boolean) return value.toString();
        if (value instanceof Map<?, ?> map) {
~~~

## Manifest

ID toàn tệp, hash khối và metadata bất biến.

### create

Bắt đầu dòng 38.

~~~java
    public static Manifest create(Path file) throws IOException {
        long size = Files.size(file);
        var time = Files.getLastModifiedTime(file);
        if (size > MAX_SIZE) throw new IOException("Tệp vượt quá giới hạn 100 GiB");
~~~

### decode

Bắt đầu dòng 60.

~~~java
    public static Manifest decode(String text) {
        String[] lines = text.split("\n");
        if (lines.length < 5 || !lines[0].equals("LANFILE/1")) throw new IllegalArgumentException("Sai phiên bản manifest");
        return new Manifest(lines[1], new String(Base64.getDecoder().decode(lines[2]), StandardCharsets.UTF_8),
~~~

### encode

Bắt đầu dòng 56.

~~~java
    public String encode() {
        return "LANFILE/1\n" + id + "\n" + Base64.getEncoder().encodeToString(name.getBytes(StandardCharsets.UTF_8))
                + "\n" + size + "\n" + chunkSize + "\n" + String.join("\n", hashes) + "\n";
    }
~~~

### hashFile

Bắt đầu dòng 30.

~~~java
    public static String hashFile(Path file) throws IOException {
        var md = digest();
        try (var in = Files.newInputStream(file)) {
            byte[] buf = new byte[64 * 1024];
~~~

### length

Bắt đầu dòng 52.

~~~java
    public int length(int index) {
        if (index < 0 || index >= hashes.size()) throw new IllegalArgumentException("Sai chỉ số khối");
        return (int) Math.min(chunkSize, size - (long) index * chunkSize);
    }
~~~

## DownloadJob

Máy trạng thái tải, phục hồi và quan sát.

### validateSaved

Bắt đầu dòng 79.

~~~java
    private void validateSaved() throws IOException {
        for (int i = 0; i < done.length; i++) {
            Path file = block(i);
            synchronized (this) { done[i] = false; }
~~~

### start

Bắt đầu dòng 95.

~~~java
    synchronized void start() {
        if (cancelled || removed) throw new IllegalArgumentException("Phiên đã hủy; xóa phiên trước khi tải lại");
        if (state.equals("COMPLETED") || !running.compareAndSet(false, true)) return;
        pause = false; state = "DOWNLOADING"; message = "Đang tải các khối còn thiếu";
~~~

### run

Bắt đầu dòng 179.

~~~java
    private void run() {
        try {
            // Revalidate after disk edits and before every explicit resume.
            validateSaved();
~~~

### fetch

Bắt đầu dòng 231.

~~~java
    private boolean fetch(int index, List<String> sources) throws IOException, InterruptedException {
        try { return fetchObserved(index, sources); }
        finally { synchronized (this) { inFlight.remove(index); } }
    }
~~~

### fetchObserved

Bắt đầu dòng 235.

~~~java
    private boolean fetchObserved(int index, List<String> sources) throws IOException, InterruptedException {
        boolean previousFailed = false;
        for (String peer : sources) {
            if (pause || cancelled) return false;
~~~

### assemble

Bắt đầu dòng 272.

~~~java
    private void assemble() throws IOException {
        state = "VERIFYING"; message = "Ghép khối và kiểm tra SHA-256 toàn tệp";
        Path temp = directory.resolve("assembled.tmp");
        try (var out = Files.newOutputStream(temp)) {
~~~

### checkpoint

Bắt đầu dòng 203.

~~~java
                    checkpoint();
                    // Do not probe every remaining block when all sources are unavailable.
                    if (!any || System.nanoTime() - plannedAt >= 2_000_000_000L) break;
                }
~~~

### json

Bắt đầu dòng 366.

~~~java
    synchronized Map<String, Object> json() {
        var result = new LinkedHashMap<String, Object>(manifest.json());
        result.put("state", state); result.put("message", message); result.put("completedChunks", count());
        result.put("received", received()); result.put("output", output.toString()); result.put("running", running.get());
~~~

### chunkBins

Bắt đầu dòng 396.

~~~java
    private List<Map<String, Object>> chunkBins() {
        var bins = new ArrayList<Map<String, Object>>();
        int step = Math.max(1, (done.length + 255) / 256);
        for (int from = 0; from < done.length; from += step) {
~~~

## TlsSettings

KeyManager, TrustManager và SSLContext riêng từng node.

### load

Bắt đầu dòng 13.

~~~java
    public static TlsSettings load(Path keyStore, Path trustStore, char[] password,
                                   boolean requireClientCertificate) throws IOException, GeneralSecurityException {
        if (password == null || password.length == 0)
            throw new IllegalArgumentException("Set LAN_TLS_PASSWORD before starting HTTPS");
~~~

## Availability

Bitmap snapshot, kiểm ID và tổng số khối.

### encode

Bắt đầu dòng 14.

~~~java
    String encode() {
        return "LANFILE-AVAIL/1\n" + id + "\n" + total + "\n" + Base64.getEncoder().encodeToString(chunks.toByteArray()) + "\n";
    }
    static Availability decode(String text, Manifest expected) {
~~~

### decode

Bắt đầu dòng 17.

~~~java
    static Availability decode(String text, Manifest expected) {
        String[] lines = text.split("\n", -1);
        if (lines.length != 5 || !lines[0].equals("LANFILE-AVAIL/1") || !lines[1].equals(expected.id())
                || !lines[2].equals(Integer.toString(expected.hashes().size())) || !lines[4].isEmpty())
~~~

### has

Bắt đầu dòng 13.

~~~java
    boolean has(int index) { return chunks.get(index); }
    String encode() {
        return "LANFILE-AVAIL/1\n" + id + "\n" + total + "\n" + Base64.getEncoder().encodeToString(chunks.toByteArray()) + "\n";
    }
~~~

## ChunkPlanner

Snapshot nguồn, rarest-first và xoay vòng ứng viên.

### refresh

Bắt đầu dòng 17.

~~~java
    static ChunkPlanner refresh(List<String> peers, Manifest manifest, Wire.Client client,
                                ExecutorService tasks, BooleanSupplier stopped) throws InterruptedException {
        var queries = new ArrayList<Callable<Source>>();
        for (String peer : peers) queries.add(() -> {
~~~

### order

Bắt đầu dòng 41.

~~~java
    List<Integer> order(List<Integer> missing) {
        boolean unknown = sources.stream().anyMatch(s -> s.available == null);
        return missing.stream().filter(i -> unknown || copies(i) > 0)
                .sorted(Comparator.<Integer>comparingInt(i -> copies(i) == 0 ? Integer.MAX_VALUE : copies(i)).thenComparingInt(i -> i)).toList();
~~~

### candidates

Bắt đầu dòng 46.

~~~java
    List<String> candidates(int index, int round) {
        var known = new ArrayList<String>(); var unknown = new ArrayList<String>();
        for (var source : sources) {
            if (source.available == null) unknown.add(source.url);
~~~

### fallback

Bắt đầu dòng 13.

~~~java
    static ChunkPlanner fallback(List<String> peers) {
        return new ChunkPlanner(peers.stream().map(p -> new Source(p, null)).toList());
    }
    /** Hỏi snapshot song song. Nguồn legacy vẫn được thử nhưng mọi chunk nhận phải kiểm hash. */
~~~

## BandwidthLimiter

Token bucket tổng dữ liệu chunk vào node.

### configure

Bắt đầu dòng 10.

~~~java
    synchronized void configure(long bytesPerSecond) {
        if (bytesPerSecond < 0) throw new IllegalArgumentException("Negative bandwidth limit");
        this.bytesPerSecond = bytesPerSecond;
        tokens = 0; lastNanos = System.nanoTime(); notifyAll();
~~~

### acquire

Bắt đầu dòng 16.

~~~java
    void acquire(int bytes, BooleanSupplier stopped) throws InterruptedException {
        int remaining = bytes;
        while (remaining > 0) {
            if (stopped.getAsBoolean() || Thread.currentThread().isInterrupted()) throw new InterruptedException("Transfer stopped");
~~~

## TransferPolicy

Settings bất biến qua volatile và lưu trước khi áp dụng.

### update

Bắt đầu dòng 29.

~~~java
    synchronized Map<String, Object> update(int limit, String scheduler) throws IOException {
        var next = validated(limit, scheduler);
        var p = new Properties(); p.setProperty("downloadLimitKiB", Integer.toString(limit)); p.setProperty("scheduler", scheduler);
        var bytes = new ByteArrayOutputStream(); p.store(bytes, "LAN transfer settings");
~~~

### validated

Bắt đầu dòng 24.

~~~java
    private static Settings validated(int limit, String scheduler) {
        if (limit < 0 || limit > 1048576) throw new IllegalArgumentException("Giới hạn phải từ 0 đến 1048576 KiB/s; 0 là không giới hạn");
        if (!Set.of("rarest-first", "round-robin").contains(scheduler)) throw new IllegalArgumentException("Thuật toán phải là rarest-first hoặc round-robin");
        return new Settings(limit, scheduler);
~~~

### json

Bắt đầu dòng 38.

~~~java
    Map<String, Object> json() {
        var snapshot = settings;
        return Map.of("downloadLimitKiB", snapshot.limit, "scheduler", snapshot.scheduler);
    }
~~~

## SharingPreferences

Lưu ID/đường dẫn bị ngừng chia sẻ.

### enabled

Bắt đầu dòng 37.

~~~java
    boolean enabled(String id, Path path) {
        var snapshot = values;
        return !snapshot.ids.contains(id) && (path == null || !snapshot.paths.contains(path));
    }
~~~

### set

Bắt đầu dòng 41.

~~~java
    synchronized void set(String id, Path path, boolean enabled) throws IOException {
        var ids = new TreeSet<>(values.ids); var paths = new HashSet<>(values.paths);
        if (enabled) { ids.remove(id); if (path != null) paths.remove(path); }
        else { ids.add(id); if (path != null) paths.add(path); }
~~~

## Benchmark

Receiver thật từng lượt, hash độc lập, median có điều kiện.

### run

Bắt đầu dòng 47.

~~~java
    static Run run(Config config) throws Exception {
        var client = new Wire.Client(config.tls == null ? null : config.tls.context());
        Manifest file = remote(client, config.sourceA, config.id), other = remote(client, config.sourceB, config.id);
        if (file.size() == 0) throw new IllegalArgumentException("Use a non-empty file for timing");
~~~

### trial

Bắt đầu dòng 71.

~~~java
    private static Trial trial(Config config, Manifest file, Path parent, int sequence, int repetition, String mode) throws Exception {
        Path directory = parent.resolve(String.format(Locale.ROOT, "%02d-%s", sequence, mode)); Files.createDirectory(directory);
        var sourceList = switch (mode) {
            case "a" -> List.of(config.sourceA); case "b" -> List.of(config.sourceB);
~~~

### summary

Bắt đầu dòng 124.

~~~java
    private static Map<String, Object> summary(List<Trial> trials) {
        var result = new LinkedHashMap<String, Object>(); var cases = new LinkedHashMap<String, Object>();
        var rates = new HashMap<String, Double>();
        for (String mode : List.of("a", "b", "ab")) {
~~~

### writeReports

Bắt đầu dòng 66.

~~~java
                writeReports(config, file, directory, trials);
            }
        }
        return new Run(directory, List.copyOf(trials), summary(trials));
~~~

### main

Bắt đầu dòng 176.

~~~java
    public static void main(String[] args) throws Exception {
        var allowed = Set.of("--source-a", "--source-b", "--id", "--runs", "--timeout-seconds", "--limit-kib", "--scheduler", "--cases", "--out", "--tls-keystore", "--tls-truststore", "--tls-client-auth");
        var options = new HashMap<String, String>();
        for (int i = 0; i < args.length; i += 2) {
~~~


## Biến constructor và quan hệ quan trọng
LanNode giữ root/downloads/transfers, server, tasks, shared, jobs, peers, policy, sharing và token. Constructor tạo thư mục, đọc trạng thái, tạo HTTP/HTTPS rồi bind UDP. Đầu vào bind/port/root/tls, trả đối tượng node hoặc IOException.

DownloadJob giữ manifest, done, running, peers, directory/output. done biểu diễn khối đã hash đúng. sourceBlocks là lịch sử lần lưu thành công theo URL. inFlight/chunkOrigins phản ánh tiến trình, attempted là bitmap lưu checkpoint. Byte/lỗi nguồn, retry/failover và recoveryCount là tích lũy; process counters tách riêng. Constructor lưu manifest/peers, validateSaved, đọc thống kê, kiểm tệp cuối và marker hủy. validateSaved loại chunk sai. chunkBins gộp nhiều chỉ số để giới hạn 256 ô.

Wire.Client giữ context và limiter riêng, tránh đổi TLS toàn JVM. TransferPolicy.Settings và SharingPreferences.Values bất biến qua volatile giúp đọc nhất quán. BandwidthLimiter giữ tokens, bytesPerSecond và lastNanos dưới monitor. PeerDiscovery giữ socket/listener/instance/scheme. Manifest và Availability là record kiểm tra đầu vào và bảo vệ dữ liệu bất biến. ChunkPlanner giữ danh sách Source từ snapshot. Benchmark.Config/Trial/Run giữ cấu hình và bằng chứng từng lượt.

## Đọc từng bước phần nhận khối
1. fetch gọi fetchObserved trong try/finally, luôn xóa inFlight ngay cả khi interrupt hoặc ghi đĩa lỗi.
2. for đi qua sources đã được planner sắp, pause/cancelled ngăn yêu cầu mới.
3. synchronized tăng attempts. Lần thứ hai trở đi tăng retryRequests. previousFailed tăng failoverAttempts cho lần thử ứng viên kế.
4. inFlight đặt chỉ số và URL. Đây là yêu cầu đang chờ, không đo trực tiếp TCP byte.
5. client.get nhận URL chunk, maxBytes và điều kiện dừng.
6. Kiểm độ dài và SHA-256. Sai dữ liệu tạo IOException, không đặt done.
7. catch ghi failedRequests, lỗi theo nguồn và trạng thái FAILED, sau đó thử URL kế.
8. Sau nhận hợp lệ, kiểm pause/cancelled rồi Wire.atomicWrite vào index.chunk.
9. Trong monitor, đặt done, tăng byte hợp lệ, xóa màu lỗi/khôi phục, lưu nguồn mới.
10. Cập nhật sourceBlocks/log. Khi đủ done, assemble ghép, hash toàn tệp và chuyển COMPLETED.
Đầu vào là chỉ số khối và URL ứng viên, đầu ra boolean thành công hoặc ngoại lệ I/O/interrupted. File tạm tránh công bố nửa khối, kiểm hash lại khi restart bảo vệ phục hồi. Chưa có cam kết fsync trước mất điện.

## Đọc từng bước UDP
DatagramSocket(null) chưa bind. bind chọn địa chỉ/cổng. receive chờ DatagramPacket. US_ASCII và regex kiểm thông điệp trước khi trả lời. send phản hồi về địa chỉ/cổng tạm của người hỏi. find bật broadcast, gửi tới các interface/cổng, chờ đến deadline, kiểm nonce/cổng/instance và loại self. close đóng socket để giải phóng receive. Không nhận được node vẫn dùng URL thủ công.

## Đồng thời và trách nhiệm lỗi
AtomicBoolean chặn hai vòng run cùng phiên. Chỉ số được giao một worker trong mỗi batch. Monitor DownloadJob bảo vệ done và tạo snapshot. Không giữ monitor trong lúc client.get tải khối. Virtual threads chờ I/O, giới hạn phiên/batch kiểm soát mức đồng thời. finally dọn quan sát khi lỗi. Thống kê không quyết định độ đúng dữ liệu, hash mới quyết định chunk hợp lệ.

## UI và script
renderNetwork dùng status, renderChunks dùng bins/sourceDetails, eventFilter lọc log có thật. Poll 1,2 giây có thể bỏ lỡ thay đổi ngắn. build.ps1 --release 21 chạy các main kiểm thử, Maven cũng gắn chúng vào phase test. run.ps1 gọi Main. demo.ps1 quản lý handle tiến trình riêng, benchmark-lan.ps1 gọi Benchmark, collect-evidence.ps1 xuất JSON/CSV/hash, setup-tls.ps1 tạo store từng node.

## Bổ sung sau kiểm định
restoreTelemetry đọc các trường bổ sung độc lập với thống kê nền. Sai telemetry không xóa chunk. historyCoverage mô tả thiếu lịch sử. LanNode.download kiểm trước và kiểm lại sau I/O mạng ngoài monitor, tránh khóa status. Wire.atomicWrite thử lại AccessDenied ngắn hạn và vẫn truyền interrupt/lỗi cuối. LanNode.handle giới hạn16 phản hồi peer và release trong finally.
