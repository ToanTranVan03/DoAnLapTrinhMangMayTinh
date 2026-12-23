package vn.doan.laptrinhmang;

import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

/** HTTP peer service plus a local-only administration API. */
public final class LanNode implements AutoCloseable {
    private record Shared(Path path, Manifest manifest, java.nio.file.attribute.BasicFileAttributes attributes) {}
    private final Path root, downloads, transfers;
    private final HttpServer server;
    private final TlsSettings tls;
    private final Wire.Client client;
    private final TransferPolicy policy;
    private final TransferStore transferStore;
    private final TransferQueue transferQueue;
    private final TransferApi transferApi;
    private final NodeIdentity identity;
    private final PairingService pairing;
    private PakeService bootstrap;
    private Runnable shutdownAction;
    void shutdownAction(Runnable action){shutdownAction=action;}
    private int bootstrapPort;
    void automatic(AutoIdentity keys,String bind,int port) throws IOException {
        bootstrapPort=port;
        bootstrap=new PakeService(bind,port(),port,keys,pairing);
        pairing.restrict(true);
    }
    private Map<String,Object> pairingSnapshot() throws java.security.cert.CertificateEncodingException {
        var state=new LinkedHashMap<String,Object>(pairing.snapshot());
        if(bootstrap!=null) {
            var requests=new ArrayList<Object>((List<?>)state.get("requests"));
            requests.addAll(bootstrap.snapshot());
            state.put("requests",requests);state.put("automatic",true);
        }
        return state;
    }
    private final DeviceRegistry devices = new DeviceRegistry(java.time.Clock.systemUTC(),256);
    private final ScheduledExecutorService scans = Executors.newSingleThreadScheduledExecutor(
            Thread.ofPlatform().daemon().name("device-directory").factory());
    private SessionArchive sessionArchive;
    private final ScheduledExecutorService liveSamples=Executors.newSingleThreadScheduledExecutor(Thread.ofPlatform().daemon().name("dashboard-samples").factory());
    private volatile Map<String,Object> liveState=Map.of();
    private String lastDevices="",lastPairing="";
    private final Map<String,String> observedStates=new HashMap<>();
    private final Semaphore scanSlot = new Semaphore(1);
    private volatile boolean autoScan;
    private volatile List<Integer> scanPorts = PeerDiscovery.ports("8081-8083");
    private void scanDevices() throws IOException {
        if (!scanSlot.tryAcquire()) return;
        try {
            policy.realtime.publish("DISCOVERY_STARTED","",Map.of("protocol","UDP","ports",scanPorts));
            var replies=PeerDiscovery.scan(scanPorts,port(),true);
            replies.forEach(peer->{devices.observe(peer);policy.realtime.publish("DISCOVERY_RESPONSE","",Map.of("deviceId",peer.deviceId(),"name",peer.name(),"endpoint",peer.endpoint(),"protocol","UDP"));});
            policy.realtime.publish("DISCOVERY_FINISHED","",Map.of("responses",replies.size()));
        }
        catch(IOException failed){policy.realtime.publish("DISCOVERY_FAILED","",Map.of("reasonCategory","IO_ERROR"));throw failed;}
        finally { scanSlot.release(); }
    }
    private final PeerDiscovery discovery;
    private final String discoveryMessage;
    private final ExecutorService tasks = Executors.newVirtualThreadPerTaskExecutor();
    // HttpsServer performs the TLS handshake before handle(). SSLStreams can pin a
    // virtual carrier on JDK21. Isolate TLS exchanges on bounded, lazy platform workers.
    // The unencrypted HTTP teaching path and other virtual tasks remain unchanged.
    private final ThreadPoolExecutor tlsExchanges = new ThreadPoolExecutor(0,
            Math.max(16,Math.min(64,Runtime.getRuntime().availableProcessors()*4)),30,TimeUnit.SECONDS,
            new SynchronousQueue<>(),Thread.ofPlatform().daemon().name("tls-exchange-",0).factory(),
            new ThreadPoolExecutor.AbortPolicy());
    // Only whole-archive TLS output needs these bounded platform workers on JDK21.
    private final ThreadPoolExecutor replayResponses = new ThreadPoolExecutor(0,2,30,TimeUnit.SECONDS,
            new SynchronousQueue<>(),Thread.ofPlatform().daemon().name("replay-response-",0).factory(),
            new ThreadPoolExecutor.AbortPolicy());
    // Giới hạn số phản hồi peer đang xử lý để bộ nhớ byte[] không tăng theo số client.
    private final Semaphore peerRequests = new Semaphore(16);
    private final Map<String, Shared> shared = new ConcurrentHashMap<>();
    private final Map<String, DownloadJob> jobs = new ConcurrentHashMap<>();
    private volatile List<String> peers = List.of();
    private final SharingPreferences sharing;
    private final LocalFilePicker picker = new LocalFilePicker();
    private final String token = UUID.randomUUID().toString();
    private volatile boolean closed;
    private final Deque<String> networkEvents = new ArrayDeque<>();
    private synchronized void networkEvent(String event) {
        networkEvents.addFirst(java.time.Instant.now() + " " + event);
        while (networkEvents.size() > 60) networkEvents.removeLast();
    }
    private synchronized Map<String, Object> networkSnapshot() throws SocketException {
        var ipv4 = new TreeSet<String>();
        for (var adapter : Collections.list(NetworkInterface.getNetworkInterfaces())) if (adapter.isUp())
            for (var address : Collections.list(adapter.getInetAddresses()))
                if (address instanceof Inet4Address) ipv4.add(address.getHostAddress());
        return Map.of("bind", server.getAddress().getAddress().getHostAddress(), "ipv4", ipv4,
                "events", List.copyOf(networkEvents));
    }

    public LanNode(String bind, int port, Path root) throws IOException {
        this(bind, port, root, null);
    }
    public LanNode(String bind, int port, Path root, TlsSettings tls) throws IOException {
        this.tls = tls;
        this.root = root.toAbsolutePath().normalize();
        downloads = this.root.resolve("downloads"); transfers = this.root.resolve("transfers");
        Files.createDirectories(downloads); Files.createDirectories(transfers); Files.createDirectories(this.root.resolve("shared"));
        identity = new NodeIdentity(this.root);
        pairing = new PairingService(identity,tls,this.root,java.time.Clock.systemUTC());
        sharing = new SharingPreferences(this.root);
        policy = new TransferPolicy(this.root);
        policy.realtime.identity(identity.deviceId.toString());
        client = new Wire.Client(tls == null ? null : tls.context(), policy.limiter,pairing::verifyServer);
        sessionArchive=new SessionArchive(this.root);
        policy.realtime.recorder=sessionArchive::observe;
        restore();
        transferStore=new TransferStore(this.root);
        // Reconstruct missing checkpoint metadata from SQLite, then validate actual disk bytes.
        for(var row:transferStore.queue())if(!jobs.containsKey(row.get("id"))){
            var m=Manifest.decode((String)row.get("manifest"));
            var job=new DownloadJob(m,transfers,downloads,peers,tasks,client,policy);
            String saved=(String)row.get("output");
            if(saved!=null&&!saved.isBlank())job.chooseOutput(Path.of(saved).getFileName().toString(),false);
            jobs.put(m.id(),job);
        }
        transferStore.node(identity.deviceId.toString(),identity.name());
        transferQueue=new TransferQueue(transferStore,jobs);
        transferApi=new TransferApi(transferStore,transferQueue,jobs);
        if (tls == null) server = HttpServer.create(new InetSocketAddress(bind, port), 32);
        else {
            var secure = HttpsServer.create(new InetSocketAddress(bind, port), 32);
            secure.setHttpsConfigurator(new HttpsConfigurator(tls.context()) {
                @Override public void configure(HttpsParameters params) {
                    var ssl = getSSLContext().getDefaultSSLParameters();
                    ssl.setProtocols(new String[]{"TLSv1.3", "TLSv1.2"});
                    ssl.setNeedClientAuth(tls.requireClientCertificate());
                    params.setSSLParameters(ssl);
                }
            });
            server = secure;
        }
        pairing.servicePort(port());
        server.setExecutor(tls==null?tasks:tlsExchanges); server.createContext("/", this::handle);
        PeerDiscovery listener = null;
        String listenerMessage = "UDP discovery ready";
        try { listener = new PeerDiscovery(bind, port(), scheme(),identity); }
        catch (IOException e) { listenerMessage = "UDP discovery unavailable: " + e.getMessage(); }
        discovery = listener; discoveryMessage = listenerMessage;
    }
    public void start() {
        sampleDashboard();
        server.start();
        liveSamples.scheduleWithFixedDelay(this::sampleDashboard,1,1,TimeUnit.SECONDS);
        transferQueue.start();
        if(bootstrap!=null)bootstrap.start();
        scans.scheduleWithFixedDelay(pairing::retryRevocations,5,5,TimeUnit.SECONDS);
        scans.scheduleWithFixedDelay(() -> {
            if (autoScan) try { scanDevices(); } catch (IOException e) { networkEvent("UDP "+e.getMessage()); }
        },10,10,TimeUnit.SECONDS);
    }
    private void sampleDashboard(){
        try{
            var state=new LinkedHashMap<String,Object>();
            state.put("port",port());state.put("deviceId",identity.deviceId.toString());state.put("instanceId",identity.instanceId.toString());state.put("name",identity.name());
            state.put("peers",peers);state.put("discovery",discoveryMessage);state.put("settings",policy.json());
            var network=new LinkedHashMap<>(networkSnapshot());network.put("events",List.of());state.put("network",network);
            state.put("transport",Map.of("scheme",scheme(),"mutualTls",tls!=null&&tls.requireClientCertificate()));
            state.put("root","Quản trị cục bộ");state.put("timestamp",System.currentTimeMillis());
            state.put("shared",shared.values().stream().limit(64).map(this::sharedJson).toList());
            var all=jobs.values().stream().map(this::jobJson).toList();
            long valid=0,complete=0;double throughput=0,goodput=0;
            var safe=new ArrayList<Map<String,Object>>();
            for(var raw:all){
                var job=DashboardState.job(raw);String id=Objects.toString(job.get("id"),"");
                String current=Objects.toString(job.get("state"),"UNKNOWN");
                if(!Objects.equals(observedStates.put(id,current),current))
                    policy.realtime.publish("TRANSFER_STATE",id,Map.of("state",current));
                valid+=((Number)job.getOrDefault("received",0)).longValue();
                if(current.equals("COMPLETED"))complete++;
                var perf=(Map<?,?>)job.get("performance");
                throughput+=((Number)perf.getOrDefault("throughput",null)==null?0:((Number)perf.get("throughput")).doubleValue());
                goodput+=((Number)perf.getOrDefault("goodput",null)==null?0:((Number)perf.get("goodput")).doubleValue());
                safe.add(job);
            }
            observedStates.keySet().retainAll(jobs.keySet());
            state.put("jobs",DashboardState.visibleJobs(safe));state.put("jobCount",all.size());
            state.put("jobsTruncated",safe.size()>8);
            state.put("nodeStats",Map.of("jobs",all.size(),"completed",complete,"validBytes",valid,"throughput",throughput,"goodput",goodput,
                "scope","all retained jobs; rates: process HTTP payload 5-second window, disk recovery excluded",
                "processRetries",all.stream().mapToLong(j->((Number)j.getOrDefault("processRetryRequests",0)).longValue()).sum(),
                "processFailovers",all.stream().mapToLong(j->((Number)j.getOrDefault("processFailoverAttempts",0)).longValue()).sum()));
            state.put("devices",devices.snapshot().stream().limit(64).toList());
            state.put("pairing",DashboardState.pairing(pairingSnapshot()));
            String deviceSignature=Wire.json(state.get("devices")),pairSignature=Wire.json(state.get("pairing"));
            if(!deviceSignature.equals(lastDevices)){policy.realtime.publish("DEVICE_DIRECTORY_CHANGED","",Map.of("count",((List<?>)state.get("devices")).size()));lastDevices=deviceSignature;}
            if(!pairSignature.equals(lastPairing)){policy.realtime.publish("PAIRING_STATE_CHANGED","",Map.of("state",state.get("pairing")));lastPairing=pairSignature;}
            state.put("sources",policy.sources.snapshot().stream().limit(16).map(DashboardState::source).toList());
            var queue=new LinkedHashMap<>(transferQueue.snapshot());
            queue.remove("databaseError");
            queue.put("items",DashboardState.maps(queue.get("items")).stream().limit(64).map(r->DashboardState.pick(r,"id","name","state","intent","priority","position","size","received","sources","etaSeconds","workers","limitKiB","pipeline","completedChunks","chunks","bytesPerSecond")).toList());
            state.put("queue",queue);state.put("events",policy.realtime.health());
            DashboardState.bound(state);liveState=state;
            policy.realtime.publish("SNAPSHOT","",state);
        }catch(Exception unavailable){
            policy.realtime.publish("SAMPLING_UNAVAILABLE","",Map.of("reason","Snapshot temporarily unavailable"));
        }
    }
    private void captureRecordingSnapshot(String id) throws Exception {
        var selected = jobs.get(id);
        if (selected == null) return;
        // The dashboard can be stale or omit completed jobs beyond its eight-row cap.
        // Archive the requested job from authoritative state, never a fabricated event.
        var state = new LinkedHashMap<String,Object>();
        state.put("jobs",List.of(DashboardState.job(jobJson(selected))));
        state.put("devices",devices.snapshot().stream().limit(64).toList());
        state.put("deviceId",identity.deviceId.toString());
        state.put("instanceId",identity.instanceId.toString());
        DashboardState.bound(state);
        sessionArchive.snapshot(state);
    }
    public int port() { return server.getAddress().getPort(); }
    public Path root() { return root; }
    public String scheme() { return tls == null ? "http" : "https"; }
    private List<String> nodePeers(String text) {
        var parsed = parsePeers(text);
        if (tls != null && parsed.stream().anyMatch(p -> !p.startsWith("https://")))
            throw new IllegalArgumentException("Node HTTPS chỉ chấp nhận nguồn https://; hãy sửa danh sách nguồn");
        return parsed;
    }
    String token() { return token; }
    private void restore() throws IOException {
        Path peerFile = root.resolve("peers.txt");
        if (Files.exists(peerFile)) peers = nodePeers(Files.readString(peerFile));
        Path paths = root.resolve("shares.txt");
        if (Files.exists(paths)) for (String line : Files.readAllLines(paths)) {
            try {
                Path file = Path.of(new String(Base64.getDecoder().decode(line), StandardCharsets.UTF_8));
                if (Files.isRegularFile(file)) addShare(file, false);
            } catch (Exception e) { System.err.println("Skip saved share: " + e.getMessage()); }
        }
        // Files placed in shared/ before startup are published automatically.
        try (var files = Files.list(root.resolve("shared"))) {
            for (Path file : files.filter(Files::isRegularFile).toList()) {
                try { addShare(file, false); } catch (Exception e) { System.err.println("Skip share: " + e.getMessage()); }
            }
        }
        try (var dirs = Files.list(transfers)) {
            for (Path dir : dirs.filter(Files::isDirectory).toList()) {
                Path file = dir.resolve("manifest.txt");
                if (!Files.exists(file)) continue;
                try {
                    var m = Manifest.decode(Files.readString(file));
                    if (!dir.getFileName().toString().equals(m.id())) continue;
                    var savedPeers = Files.exists(dir.resolve("peers.txt")) ? nodePeers(Files.readString(dir.resolve("peers.txt"))) : peers;
                    jobs.put(m.id(), new DownloadJob(m, transfers, downloads, savedPeers, tasks, client, policy));
                } catch (Exception e) { System.err.println("Skip transfer: " + e.getMessage()); }
            }
        }
    }
    synchronized Manifest addShare(Path value, boolean save) throws IOException {
        final Path path;
        try { path = value.toRealPath(); }
        catch (NoSuchFileException | AccessDeniedException invalid) {
            throw new IllegalArgumentException("Tệp không tồn tại hoặc không đủ quyền đọc");
        }
        if (!Files.isRegularFile(path) || !Files.isReadable(path))
            throw new IllegalArgumentException("Chọn một tệp thông thường có quyền đọc");
        final Manifest manifest;
        try { manifest = Manifest.create(path); }
        catch (IOException unreadable) {
            // Reading the selected local input is a client-side publication error.
            // Persistence errors below retain their server-error semantics.
            throw new IllegalArgumentException("Không thể đọc tệp để công bố. Kiểm tra tệp bị khóa, quyền đọc hoặc thay đổi trong khi đọc. "
                    + Objects.toString(unreadable.getMessage(), ""), unreadable);
        }
        var attributes = Files.readAttributes(path, java.nio.file.attribute.BasicFileAttributes.class);
        if (!attributes.isRegularFile() || attributes.size() != manifest.size()) throw new IOException("File changed during publication");
        var published = new Shared(path, manifest, attributes);
        var next = new HashMap<>(shared);
        next.entrySet().removeIf(entry -> entry.getValue().path.equals(path));
        next.put(manifest.id(), published);
        if (save) {
            String lines = String.join("\n", next.values().stream().map(s -> Base64.getEncoder()
                    .encodeToString(s.path.toString().getBytes(StandardCharsets.UTF_8))).toList());
            Wire.atomicWrite(root.resolve("shares.txt"), lines.getBytes(StandardCharsets.UTF_8));
            if (!sharing.enabled(manifest.id(), path)) sharing.set(manifest.id(), path, true);
        }
        // Re-publishing a changed path replaces its stale metadata, not its file contents.
        shared.entrySet().removeIf(entry -> entry.getValue().path.equals(path) && !entry.getKey().equals(manifest.id()));
        shared.put(manifest.id(), published);
        return manifest;
    }
    synchronized Map<String, Object> setSharing(String id, boolean enabled) throws IOException {
        if (!Manifest.isHash(id) || (!shared.containsKey(id) && !jobs.containsKey(id)))
            throw new IllegalArgumentException("Không tìm thấy tệp trên node");
        var original = shared.get(id);
        sharing.set(id, original == null ? null : original.path, enabled);
        return Map.of("id", id, "sharingEnabled", enabled, "available", advertised().containsKey(id));
    }
    synchronized void setPeers(String text) throws IOException {
        var updated = nodePeers(text);
        Wire.atomicWrite(root.resolve("peers.txt"), String.join("\n", updated).getBytes(StandardCharsets.UTF_8));
        peers = updated;
        policy.sources.resetAuthorization();
        for (var job : jobs.values()) job.setPeers(updated);
    }
    Map<String, Object> configureTransfer(int limitKiB, String scheduler) throws IOException { return policy.update(limitKiB, scheduler); }
    Map<String, Object> transferSnapshot(String id) {
        var job = jobs.get(id);
        if (job == null) throw new IllegalArgumentException("Không tìm thấy phiên tải");
        return jobJson(job);
    }
    private boolean sharingEnabled(String id) {
        var original = shared.get(id);
        return sharing.enabled(id, original == null ? null : original.path);
    }
    private static boolean usableShare(Shared file) {
        if (file == null || !Files.isReadable(file.path)) return false;
        try {
            var current = Files.readAttributes(file.path, java.nio.file.attribute.BasicFileAttributes.class);
            return current.isRegularFile() && current.size() == file.attributes.size()
                    && current.lastModifiedTime().equals(file.attributes.lastModifiedTime())
                    && (file.attributes.fileKey() == null || current.fileKey() == null
                        || file.attributes.fileKey().equals(current.fileKey()));
        } catch (IOException | SecurityException unavailable) {
            return false;
        }
    }
    private Map<String, Object> sharedJson(Shared file) {
        var result = new LinkedHashMap<String, Object>(file.manifest.json());
        result.put("sharingEnabled", sharingEnabled(file.manifest.id()));
        result.put("availableForPeers", sharingEnabled(file.manifest.id()) && usableShare(file));
        return result;
    }
    private Map<String, Object> jobJson(DownloadJob job) {
        var result = new LinkedHashMap<String, Object>(transferQueue.overlay(job));
        boolean enabled = sharingEnabled(job.manifest.id());
        result.put("sharingEnabled", enabled); result.put("canProvideChunks", job.canShare());
        result.put("availableForPeers", enabled && job.canShare());
        return result;
    }
    static List<String> parsePeers(String value) {
        var list = value.lines().map(String::strip).filter(s -> !s.isEmpty()).map(Wire::peer).distinct().toList();
        if (list.size() > 16) throw new IllegalArgumentException("Tối đa 16 nguồn"); return list;
    }
    private void handle(HttpExchange exchange) throws IOException {
        try {
            String path = exchange.getRequestURI().getPath();
            var query = Wire.form(exchange.getRequestURI().getRawQuery());
            if (path.startsWith("/peer/pair/")) {
                if (!(exchange instanceof HttpsExchange secure) || tls==null || !tls.requireClientCertificate()) {
                    send(exchange,403,"text/plain","Mutual TLS required"); return;
                }
                if (!exchange.getRequestMethod().equals("POST")) {send(exchange,405,"text/plain","POST required");return;}
                byte[] body=exchange.getRequestBody().readNBytes(4097);
                if(body.length>4096){send(exchange,413,"text/plain","Too large");return;}
                var payload=Wire.form(new String(body,StandardCharsets.UTF_8));
                payload.put("_remoteAddress",exchange.getRemoteAddress().getAddress().getHostAddress());
                var result=pairing.receive(path.substring("/peer/pair/".length()),payload,PairingService.certificate(secure));
                var encoded=new StringJoiner("&");
                result.forEach((k,v)->encoded.add(URLEncoder.encode(k,StandardCharsets.UTF_8)+"="+URLEncoder.encode(v,StandardCharsets.UTF_8)));
                send(exchange,200,"application/x-www-form-urlencoded",encoded.toString());return;
            }
            if (path.startsWith("/peer/")) {
                if (!pairing.allowed(exchange)) {send(exchange,403,"text/plain","Trusted device required");return;}
                if (!exchange.getRequestMethod().equals("GET")) { send(exchange, 405, "text/plain", "GET required"); return; }
                if (!peerRequests.tryAcquire()) { send(exchange, 503, "text/plain", "Peer service busy; retry later"); return; }
                try { handlePeer(exchange, path, query); }
                finally { peerRequests.release(); }
                return;
            }
            // Administrative file paths and jobs never appear on LAN-facing endpoints.
            if (!exchange.getRemoteAddress().getAddress().isLoopbackAddress() || !validLocalHost(exchange)) {
                send(exchange, 403, "text/plain", "Control panel is local-only. Use " + scheme() + "://localhost:" + port()); return;
            }
            // Fixed local icons only. Keep the same loopback and Host checks as the dashboard.
            String icon = switch (port()) {
                case 8081, 18081 -> "/favicon-a";
                case 8082, 18082 -> "/favicon-b";
                case 8083, 18083 -> "/favicon-r";
                default -> "/favicon";
            };
            boolean png = path.equals(icon + "-16.png") || path.equals(icon + "-32.png");
            boolean ico = path.equals("/favicon.ico");
            if ((png || ico || path.equals("/favicon.svg")) && exchange.getRequestMethod().equals("GET")) {
                String resource = "/web" + (png ? path : icon + (ico ? ".ico" : ".svg"));
                try (var in = LanNode.class.getResourceAsStream(resource)) {
                    if (in == null) throw new IOException("Missing node icon");
                    send(exchange, 200, png ? "image/png" : ico ? "image/x-icon" : "image/svg+xml", in.readAllBytes());
                }
                return;
            }
            if (path.equals("/") && exchange.getRequestMethod().equals("GET")) {
                try (var in = LanNode.class.getResourceAsStream("/web/index.html")) {
                    if (in == null) throw new IOException("Missing web resource");
                    send(exchange, 200, "text/html", new String(in.readAllBytes(), StandardCharsets.UTF_8)
                            .replace("<!--NODE_ICON--><link rel=\"icon\" type=\"image/svg+xml\" href=\"/favicon.svg\" />",
                                    "<link rel=\"icon\" type=\"image/png\" sizes=\"16x16\" href=\"" + icon + "-16.png?v=372\" />"
                                    + "<link rel=\"icon\" type=\"image/png\" sizes=\"32x32\" href=\"" + icon + "-32.png?v=372\" />")
                            .replace("__TOKEN__", token));
                }
                return;
            }
            if(path.startsWith("/assets/")&&exchange.getRequestMethod().equals("GET")){
                if(!path.matches("/assets/[a-zA-Z0-9/_-]+\\.(js|css)")){send(exchange,404,"text/plain","Not found");return;}
                try(var in=LanNode.class.getResourceAsStream("/web"+path)){
                    if(in==null){send(exchange,404,"text/plain","Not found");return;}
                    send(exchange,200,path.endsWith(".js")?"text/javascript; charset=utf-8":"text/css; charset=utf-8",in.readAllBytes());
                }return;
            }
            if (!path.startsWith("/api/")) { send(exchange, 404, "text/plain", "Not found"); return; }
            if (!token.equals(exchange.getRequestHeaders().getFirst("X-Lan-Token"))) {
                send(exchange, 403, "application/json", Wire.json(Map.of("error", "Token điều khiển không hợp lệ"))); return;
            }
            if(path.startsWith("/api/replay")){
                String origin=exchange.getRequestHeaders().getFirst("Origin");
                if("cross-site".equals(exchange.getRequestHeaders().getFirst("Sec-Fetch-Site"))||origin!=null&&!origin.equals(scheme()+"://"+exchange.getRequestHeaders().getFirst("Host"))){send(exchange,403,"application/json",Wire.json(Map.of("error","Same origin required")));return;}
                String method=exchange.getRequestMethod();
                if(method.equals("GET")){
                    if(path.equals("/api/replay")){sendJson(exchange,sessionArchive.list());return;}
                    if(path.equals("/api/replay/frames")){var q=Wire.form(Objects.toString(exchange.getRequestURI().getRawQuery(),""));
                        try{
                            String id=q.getOrDefault("id","");
                            if(q.containsKey("after")){
                                int after=Integer.parseInt(q.get("after"));
                                if(after<0)throw new NumberFormatException();
                                sendJson(exchange,sessionArchive.frames(id,after,Integer.parseInt(q.getOrDefault("through","0"))));
                            }else sendLegacyReplay(exchange,id);
                        }catch(SessionArchive.ReadFailure failure){
                            send(exchange,failure.status,"application/json",Wire.json(Map.of("error",failure.getMessage())));
                        }catch(NumberFormatException invalid){
                            send(exchange,400,"application/json",Wire.json(Map.of("error","Mốc phát lại không hợp lệ.")));
                        }
                        return;}
                }
                if(!method.equals("POST")){send(exchange,405,"application/json",Wire.json(Map.of("error","Method not allowed")));return;}
                if(!List.of(scheme()+"://"+exchange.getRequestHeaders().getFirst("Host")).equals(exchange.getRequestHeaders().get("Origin"))){send(exchange,403,"application/json",Wire.json(Map.of("error","Origin required")));return;}
                byte[] raw=exchange.getRequestBody().readNBytes(2049);if(raw.length>2048){send(exchange,413,"application/json","{}");return;}
                var f=Wire.form(new String(raw,StandardCharsets.UTF_8));Object answer;
                switch(path){
                    case "/api/replay/start" -> {String id=required(f,"job");if(!jobs.containsKey(id))throw new IllegalArgumentException("Unknown transfer");answer=sessionArchive.start(id);captureRecordingSnapshot(id);policy.realtime.publish("SNAPSHOT","",liveState);}
                    case "/api/replay/stop" -> {captureRecordingSnapshot(sessionArchive.selectedJob());answer=sessionArchive.stop();}
                    case "/api/replay/delete" -> answer=sessionArchive.delete(required(f,"id"));
                    default -> throw new IllegalArgumentException("Unknown replay operation");
                }
                sendJson(exchange,answer);return;
            }
            if(path.equals("/api/events")||path.equals("/api/dashboard")){
                String origin=exchange.getRequestHeaders().getFirst("Origin");
                if(exchange.getRequestURI().getRawQuery()!=null||"cross-site".equals(exchange.getRequestHeaders().getFirst("Sec-Fetch-Site"))||
                    (origin!=null&&!origin.equals(scheme()+"://"+exchange.getRequestHeaders().getFirst("Host")))){
                    send(exchange,403,"text/plain","Same-origin request required");return;
                }
                if(!exchange.getRequestMethod().equals("GET")){send(exchange,405,"text/plain","GET required");return;}
                if(path.equals("/api/dashboard"))sendJson(exchange,liveState);
                else policy.realtime.stream(exchange,()->liveState);
                return;
            }
            if (path.equals("/api/pairing") && exchange.getRequestMethod().equals("GET")) {
                sendJson(exchange,pairingSnapshot());return;
            }
            if (path.startsWith("/api/pairing/") && !List.of(scheme()+"://"+exchange.getRequestHeaders().getFirst("Host")).equals(exchange.getRequestHeaders().get("Origin"))) {
                send(exchange,403,"text/plain","Origin required");return;
            }
            if (path.startsWith("/api/device") && exchange.getRequestMethod().equals("POST") &&
                    !List.of(scheme()+"://"+exchange.getRequestHeaders().getFirst("Host")).equals(exchange.getRequestHeaders().get("Origin"))) {
                send(exchange,403,"application/json",Wire.json(Map.of("error","Origin không hợp lệ"))); return;
            }
            if (exchange.getRequestMethod().equals("GET")) {
                if (path.equals("/api/devices")) { sendJson(exchange,Map.of("devices",devices.snapshot(),"auto",autoScan)); return; }
                if (path.equals("/api/device-info")) {
                    sendJson(exchange,Map.of("deviceId",identity.deviceId.toString(),"instanceId",identity.instanceId.toString(),
                            "name",identity.name(),"port",port(),"ipv4",networkSnapshot().get("ipv4"),"version",2,"scheme",scheme(),"automatic",bootstrap!=null,"bootstrapPort",bootstrapPort)); return;
                }
            }
            if (path.equals("/api/status") && exchange.getRequestMethod().equals("GET")) {
                sendJson(exchange, Map.of("port", port(), "root", root.toString(), "peers", peers,
                        "discovery", discoveryMessage, "settings", policy.json(), "network", networkSnapshot(),
                        "transport", Map.of("scheme", scheme(), "mutualTls", tls != null && tls.requireClientCertificate()),
                        "shared", shared.values().stream().map(this::sharedJson).toList(),
                        "jobs", jobs.values().stream().map(this::jobJson).toList())); return;
            }
            if(path.equals("/api/performance")&&exchange.getRequestMethod().equals("GET")){
                sendJson(exchange,Map.of("algorithm",policy.scheduler(),"jobs",jobs.values().stream().map(this::jobJson).toList(),"sourceCap",2,"sources",policy.sources.snapshot(),"sourceSnapshotAt",System.currentTimeMillis(),"scope","process payload windows, no disk recovery bytes counted"));return;
            }
            if(exchange.getRequestMethod().equals("GET")&&Set.of("/api/queue","/api/history","/api/history/detail","/api/database").contains(path)){
                sendJson(exchange,transferApi.get(path,Wire.form(exchange.getRequestURI().getRawQuery()==null?"":exchange.getRequestURI().getRawQuery())));return;
            }
            if(path.equals("/api/history/export")&&exchange.getRequestMethod().equals("GET")){
                var exportQuery=Wire.form(Objects.toString(exchange.getRequestURI().getRawQuery(),""));
                boolean csv=exportQuery.getOrDefault("format","json").equals("csv");
                send(exchange,200,csv?"text/csv; charset=utf-8":"application/json; charset=utf-8",transferApi.export(exportQuery,csv));return;
            }
            if (path.equals("/api/report") && exchange.getRequestMethod().equals("GET")) {
                sendJson(exchange, evidence()); return;
            }
            if (!exchange.getRequestMethod().equals("POST")) { send(exchange, 405, "text/plain", "POST required"); return; }
            if((path.startsWith("/api/queue")||path.startsWith("/api/history"))&&!List.of(scheme()+"://"+exchange.getRequestHeaders().getFirst("Host")).equals(exchange.getRequestHeaders().get("Origin"))){send(exchange,403,"text/plain","Origin required");return;}
            if(path.equals("/api/history/open")&&!"same-origin".equals(exchange.getRequestHeaders().getFirst("Sec-Fetch-Site"))){send(exchange,403,"text/plain","Same-origin browser required");return;}
            byte[] body = exchange.getRequestBody().readNBytes(16385);
            if (body.length > 16384) { send(exchange, 413, "text/plain", "Request too large"); return; }
            var form = Wire.form(new String(body, StandardCharsets.UTF_8));
            Object result;
            switch (path) {
                case "/api/launcher/stop" -> {
                    String origin=scheme()+"://"+exchange.getRequestHeaders().getFirst("Host");
                    if(shutdownAction==null || !List.of(origin).equals(exchange.getRequestHeaders().get("Origin")))
                        throw new IllegalArgumentException("Không có quyền dừng phiên ứng dụng");
                    Thread.ofPlatform().daemon().start(()->{
                        try{Thread.sleep(250);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();}
                        shutdownAction.run();
                    });
                    result=Map.of("ok",true);
                }
                case "/api/pairing/request" -> {if(bootstrap!=null)bootstrap.begin(required(form,"endpoint"));else pairing.begin(required(form,"endpoint"));result=Map.of("ok",true);}
                case "/api/pairing/decide" -> {
                    String id=required(form,"id"),decision=required(form,"accept");
                    if(!Set.of("true","false").contains(decision))throw new IllegalArgumentException("Quyết định không hợp lệ");
                    if(bootstrap!=null && bootstrap.owns(id))bootstrap.decide(id,form.getOrDefault("code",""),Boolean.parseBoolean(decision));
                    else pairing.decide(id,form.getOrDefault("code",""),Boolean.parseBoolean(decision));
                    if(decision.equals("true")&&((List<?>)pairingSnapshot().get("requests")).stream().anyMatch(v->v instanceof Map<?,?> r&&id.equals(r.get("id"))&&"ACCEPTED".equals(r.get("state"))))policy.sources.resetAuthorization();
                    result=Map.of("ok",true);
                }
                case "/api/pairing/poll" -> {String id=required(form,"id");if(bootstrap==null || !bootstrap.owns(id))pairing.poll(id);result=Map.of("ok",true);}
                case "/api/pairing/revoke" -> {pairing.revoke(required(form,"device"));result=Map.of("ok",true);}
                case "/api/pairing/policy" -> {String value=required(form,"restricted");if(!Set.of("true","false").contains(value))throw new IllegalArgumentException("Invalid policy");if(bootstrap!=null && value.equals("false"))throw new IllegalArgumentException("Chế độ bảo mật luôn yêu cầu ghép nối. Hãy dùng chế độ HTTP học tập riêng.");pairing.restrict(Boolean.parseBoolean(value));result=Map.of("ok",true);}
                case "/api/devices/verify" -> {
                    String endpoint=nodePeers(required(form,"endpoint")).getFirst();
                    client.get(endpoint+"/peer/index",1024*1024);
                    result=Map.of("ok",true);
                }
                case "/api/device-name" -> { identity.rename(required(form,"name")); result=Map.of("name",identity.name()); }
                case "/api/devices/refresh" -> {
                    if (form.containsKey("ports")) scanPorts=PeerDiscovery.ports(required(form,"ports"));
                    scanDevices(); result=Map.of("devices",devices.snapshot());
                }
                case "/api/devices/auto" -> {
                    String enabled=required(form,"enabled");
                    if (!Set.of("true","false").contains(enabled)) throw new IllegalArgumentException("Giá trị bật/tắt không hợp lệ");
                    if (form.containsKey("ports")) scanPorts=PeerDiscovery.ports(required(form,"ports"));
                    autoScan=Boolean.parseBoolean(enabled); result=Map.of("auto",autoScan);
                }
                case "/api/settings" -> result = policy.update(Integer.parseInt(required(form, "downloadLimitKiB")), required(form, "scheduler"));
                case "/api/pick-file" -> {
                    var headers = exchange.getRequestHeaders();
                    String expected = scheme() + "://" + headers.getFirst("Host");
                    if (!List.of(expected).equals(headers.get("Origin"))
                            || !"same-origin".equals(headers.getFirst("Sec-Fetch-Site"))) {
                        send(exchange, 403, "application/json", Wire.json(Map.of("error", "Hãy dùng trang quản trị trên máy này.")));
                        return;
                    }
                    result = picker.choose();
                }
                case "/api/share" -> result = addShare(Path.of(required(form, "path")), true).json();
                case "/api/peers" -> { setPeers(form.getOrDefault("peers", "")); result = Map.of("ok", true); }
                case "/api/sharing" -> {
                    String enabled = required(form, "enabled");
                    if (!Set.of("true", "false").contains(enabled)) throw new IllegalArgumentException("enabled phải là true hoặc false");
                    result = setSharing(required(form, "id"), Boolean.parseBoolean(enabled));
                }
                case "/api/discover" -> result = discover();
                case "/api/discover-peers" -> {
                    networkEvent("[UDP] Bắt đầu discovery");
                    var found = PeerDiscovery.find(PeerDiscovery.ports(form.getOrDefault("ports", "8080-8090")), port()).stream()
                            .filter(p -> tls == null || p.startsWith("https://")).toList();
                    networkEvent("[UDP] Kết thúc discovery, nhận " + found.size() + " node");
                    result = Map.of("peers", found, "message", "Tìm qua UDP IPv4; lưu danh sách nguồn trước khi tải");
                }
                case "/api/queue/add" -> result=enqueue(required(form,"id"),form,false);
                case "/api/queue/action", "/api/queue/bulk", "/api/queue/settings", "/api/history/delete", "/api/history/open" -> result=transferApi.post(path,form);
                case "/api/history/redownload" -> {var old=jobs.get(required(form,"id"));if(old!=null)old.recheckCompleted();result=enqueue(required(form,"id"),form,true);}
                case "/api/download" -> result = download(required(form, "id"));
                case "/api/cancel" -> {
                    var job = jobs.get(required(form, "id"));
                    if (job == null) throw new IllegalArgumentException("Không tìm thấy phiên tải");
                    result = transferQueue.act(required(form,"id"),"cancel",form);
                }
                case "/api/remove" -> result = removeJob(required(form, "id"));
                case "/api/cleanup" -> {
                    var job = jobs.get(required(form, "id"));
                    if (job == null) throw new IllegalArgumentException("Không tìm thấy phiên tải");
                    result = job.cleanupTemporary();
                }
                case "/api/pause", "/api/resume" -> {
                    var job = jobs.get(required(form, "id"));
                    if (job == null) throw new IllegalArgumentException("Không tìm thấy phiên tải");
                    result=transferQueue.act(required(form,"id"),path.endsWith("pause")?"pause":"resume",form);
                }
                default -> { send(exchange, 404, "text/plain", "Not found"); return; }
            }
            sendJson(exchange, result);
        } catch (PairingGuard.Limited e) {
            exchange.getResponseHeaders().set("Retry-After",Long.toString(e.retryAfterSeconds));
            send(exchange,429,"application/json",Wire.json(Map.of("error",e.getMessage(),"retryAfterSeconds",e.retryAfterSeconds)));
        } catch (IllegalArgumentException e) {
            send(exchange, 400, "application/json", Wire.json(Map.of("error", Objects.toString(e.getMessage(), "Dữ liệu không hợp lệ"))));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); send(exchange, 503, "application/json", Wire.json(Map.of("error", "Đã dừng yêu cầu")));
        } catch (Exception e) {
            send(exchange, 500, "application/json", Wire.json(Map.of("error", Objects.toString(e.getMessage(), "Lỗi xử lý"))));
        } finally { exchange.close(); }
    }
    private boolean validLocalHost(HttpExchange ex) {
        String host = Objects.toString(ex.getRequestHeaders().getFirst("Host"), "");
        return host.equalsIgnoreCase("localhost:" + port()) || host.equals("127.0.0.1:" + port()) || host.equals("[::1]:" + port());
    }
    private static String required(Map<String, String> form, String key) {
        String value = form.get(key); if (value == null || value.isBlank()) throw new IllegalArgumentException("Thiếu " + key); return value;
    }
    /** Peer chỉ nhận metadata/byte tệp, không dùng token quản trị hoặc đường dẫn ổ đĩa của máy chủ. */
    private void handlePeer(HttpExchange ex, String path, Map<String, String> query) throws IOException {
        if (path.equals("/peer/index")) {
            send(ex, 200, "text/plain", String.join("\n", advertised().keySet())); return;
        }
        if (path.equals("/peer/catalog")) {
            sendJson(ex, advertised().values().stream().map(Manifest::json).toList()); return;
        }
        String id = query.getOrDefault("id", "");
        Manifest manifest = advertised().get(id);
        if (manifest == null) { send(ex, 404, "text/plain", "File not shared"); return; }
        if (path.equals("/peer/manifest")) { send(ex, 200, "text/plain", manifest.encode()); return; }
        if (path.equals("/peer/availability")) {
            var job = jobs.get(id);
            Object indices = usableShare(shared.get(id)) ? java.util.stream.IntStream.range(0, manifest.hashes().size()).boxed().toList()
                    : job == null ? List.of() : job.available();
            if (query.getOrDefault("format", "").equals("bitmap")) {
                var bits = new BitSet(manifest.hashes().size());
                @SuppressWarnings("unchecked") var values = (List<Integer>)indices;
                for (int index : values) bits.set(index);
                send(ex, 200, "text/plain", new Availability(id, manifest.hashes().size(), bits).encode());
            } else sendJson(ex, Map.of("id", id, "chunks", indices, "total", manifest.hashes().size()));
            return;
        }
        if (!path.equals("/peer/chunk")) { send(ex, 404, "text/plain", "Not found"); return; }
        int index = Integer.parseInt(required(query, "index"));
        int length = manifest.length(index);
        byte[] block;
        var file = shared.get(id);
        if (!usableShare(file)) file = null;
        try {
            if (file != null) {
                block = new byte[length];
                try (var input = new RandomAccessFile(file.path.toFile(), "r")) {
                    input.seek((long)index * manifest.chunkSize()); input.readFully(block);
                }
            } else {
                var job = jobs.get(id);
                if (job == null) { send(ex, 404, "text/plain", "Transfer removed"); return; }
                block = job.readChunk(index);
            }
        } catch (FileNotFoundException e) { send(ex, 404, "text/plain", "Chunk not available yet"); return; }
        catch (IOException e) { send(ex, 409, "text/plain", "Chunk unavailable or changed"); return; }
        if (!Manifest.hash(block).equals(manifest.hashes().get(index))) {
            send(ex, 409, "text/plain", "Source changed; share the file again"); return;
        }
        ex.getResponseHeaders().set("X-Chunk-SHA256", manifest.hashes().get(index));
        send(ex, 200, "application/octet-stream", block);
    }
    private Map<String, Manifest> advertised() {
        var result = new TreeMap<String, Manifest>();
        shared.forEach((id, file) -> { if (usableShare(file)) result.put(id, file.manifest); });
        jobs.forEach((id, job) -> { if (job.canShare()) result.putIfAbsent(id, job.manifest); });
        result.keySet().removeIf(id -> !sharingEnabled(id));
        return result;
    }
    private synchronized Object removeJob(String id) throws IOException {
        if (!Manifest.isHash(id)) throw new IllegalArgumentException("ID phải là SHA-256");
        var job = jobs.get(id);
        if (job == null) throw new IllegalArgumentException("Không tìm thấy phiên tải");
        var result = job.remove();
        transferQueue.forget(id);
        jobs.remove(id, job);
        return result;
    }
    private synchronized void startJob(DownloadJob job) throws IOException {
        if (closed) throw new IllegalArgumentException("Node is stopping");
        transferQueue.add(job,true);
        transferQueue.act(job.manifest.id(),"resume",Map.of());
    }
    private Map<String, Object> discover() throws InterruptedException {
        var files = new LinkedHashMap<String, Map<String, Object>>(); var health = new ArrayList<Object>();
        for (String peer : peers) {
            try {
                String index = new String(client.get(peer + "/peer/index", 33000), StandardCharsets.UTF_8);
                int n = 0;
                for (String id : index.lines().filter(Manifest::isHash).limit(500).toList()) {
                    Manifest m = remoteManifest(peer, id);
                    var row = files.computeIfAbsent(id, ignored -> {
                        var value = new LinkedHashMap<String, Object>(m.json()); value.put("sources", new ArrayList<String>()); return value;
                    });
                    @SuppressWarnings("unchecked") var sources = (List<String>)row.get("sources"); sources.add(peer); n++;
                }
                health.add(Map.of("peer", peer, "online", true, "files", n));
            } catch (IOException | IllegalArgumentException e) {
                health.add(Map.of("peer", peer, "online", false, "error", Objects.toString(e.getMessage(), "Lỗi kết nối")));
            }
        }
        return Map.of("files", files.values(), "health", health);
    }
    private Manifest remoteManifest(String peer, String id) throws IOException, InterruptedException {
        networkEvent("[HTTP] GET manifest từ " + peer);
        var m = Manifest.decode(new String(client.get(peer + "/peer/manifest?id=" + id, 7 * 1024 * 1024), StandardCharsets.UTF_8));
        if (!m.id().equals(id)) throw new IOException("Manifest trả sai ID"); return m;
    }
    Object download(String id) throws IOException, InterruptedException {return enqueue(id,Map.of(),true);}
    private Object enqueue(String id,Map<String,String> form,boolean legacyResume) throws IOException,InterruptedException {
        if(!Manifest.isHash(id))throw new IllegalArgumentException("ID phải là SHA-256");
        var existing=jobs.get(id);
        if(existing!=null){
            if(form.containsKey("name")){
                boolean replace=form.getOrDefault("conflict","skip").equals("replace")&&form.getOrDefault("confirm","false").equals("true");
                if(existing.isCompleted())existing.saveAsCompleted(required(form,"name"),replace);
                else existing.chooseOutput(required(form,"name"),replace);
            }
            existing.setPeers(peers);transferQueue.add(existing,false);
            if(legacyResume&&!existing.isCompleted())transferQueue.act(id,"resume",Map.of());
            var response=new LinkedHashMap<>(transferQueue.overlay(existing));response.put("duplicate",true);return response;
        }
        Manifest manifest=null;
        for(String peer:peers)try{manifest=remoteManifest(peer,id);break;}catch(IOException|IllegalArgumentException ignored){}
        if(manifest==null)throw new IllegalArgumentException("Không có nguồn hợp lệ cung cấp manifest; kiểm tra kết nối và quyền");
        synchronized(this){
            if(closed)throw new IllegalArgumentException("Node đang dừng");
            existing=jobs.get(id);if(existing!=null)return transferQueue.overlay(existing);
            var job=new DownloadJob(manifest,transfers,downloads,peers,tasks,client,policy);
            try{
                if(form.containsKey("name"))job.chooseOutput(required(form,"name"),form.getOrDefault("conflict","skip").equals("replace")&&form.getOrDefault("confirm","false").equals("true"));
                else if(Files.exists(job.output)&&!job.isCompleted())throw new IllegalArgumentException("Tệp đích đã tồn tại; chọn tên khác hoặc xác nhận thay thế");
            }catch(IOException|IllegalArgumentException e){
                job.remove();
                if(form.getOrDefault("conflict","ask").equals("skip"))return Map.of("skipped",true,"reason","Tệp đã tồn tại; không ghi đè");
                throw e;
            }
            jobs.put(id,job);
            try{
                var response=transferQueue.add(job,true);
                if(form.containsKey("priority")||form.containsKey("workers")||form.containsKey("limitKiB"))response=transferQueue.act(id,"configure",form);
                return response;
            }catch(IOException|RuntimeException e){jobs.remove(id,job);throw e;}
        }
    }
    Map<String, Object> evidence() throws SocketException {
        var addresses = new TreeSet<String>();
        for (var adapter : Collections.list(NetworkInterface.getNetworkInterfaces())) if (adapter.isUp())
            for (var address : Collections.list(adapter.getInetAddresses())) if (address instanceof Inet4Address)
                addresses.add(address.getHostAddress());
        return Map.of("format", "LANFILE-EVIDENCE/1", "collectedAt", java.time.Instant.now().toString(),
                "runtime", Map.of("java", System.getProperty("java.version"), "os", System.getProperty("os.name"),
                        "arch", System.getProperty("os.arch"), "ipv4", addresses),
                "node", Map.of("port", port(), "scheme", scheme(), "mutualTls", tls != null && tls.requireClientCertificate(),
                        "settings", policy.json(), "peers", peers),
                "jobs", jobs.values().stream().sorted(Comparator.comparing(j -> j.manifest.id())).map(this::jobJson).toList(),
                "shared", shared.values().stream().map(this::sharedJson).toList());
    }
    private static void sendJson(HttpExchange ex, Object result) throws IOException { send(ex, 200, "application/json", Wire.json(result)); }
    private static void send(HttpExchange ex, int status, String type, String body) throws IOException {
        send(ex, status, type + "; charset=utf-8", body.getBytes(StandardCharsets.UTF_8));
    }
    private static void send(HttpExchange ex, int status, String type, byte[] body) throws IOException {
        ex.getResponseHeaders().set("Content-Type", type); ex.getResponseHeaders().set("Cache-Control", "no-store");
        ex.getResponseHeaders().set("X-Content-Type-Options", "nosniff");
        ex.getResponseHeaders().set("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'");
        if (body.length == 0) { ex.sendResponseHeaders(status, -1); return; }
        ex.sendResponseHeaders(status, body.length); ex.getResponseBody().write(body);
    }
    private void sendLegacyReplay(HttpExchange exchange,String id) throws Exception {
        Future<Void> response;
        try {
            response=replayResponses.submit(()->{sendJson(exchange,sessionArchive.frames(id));return null;});
        } catch(RejectedExecutionException busy) {
            send(exchange,503,"application/json",Wire.json(Map.of("error","Replay response busy; retry later")));return;
        }
        try {response.get();}
        catch(InterruptedException interrupted){response.cancel(true);Thread.currentThread().interrupt();throw interrupted;}
        catch(ExecutionException failed){
            if(failed.getCause() instanceof Exception cause)throw cause;
            if(failed.getCause() instanceof Error cause)throw cause;
            throw new IOException("Replay response failed",failed.getCause());
        }
    }

    @Override public void close() {
        replayResponses.shutdownNow();tlsExchanges.shutdownNow();
        liveSamples.shutdownNow(); policy.realtime.close(); if(sessionArchive!=null)sessionArchive.close();
        scans.shutdownNow();
        transferQueue.close();
        if(bootstrap!=null)bootstrap.close();
        picker.close();
        synchronized (this) { if (closed) return; closed = true; }
        jobs.values().forEach(DownloadJob::pause); server.stop(0); tasks.shutdownNow();
        if (discovery != null) discovery.close();
        try { tasks.awaitTermination(10, TimeUnit.SECONDS); replayResponses.awaitTermination(10,TimeUnit.SECONDS);tlsExchanges.awaitTermination(10,TimeUnit.SECONDS); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        for (var job : jobs.values()) {
            try { job.checkpoint(); } catch (IOException e) { System.err.println("Cannot save statistics on shutdown: " + e.getMessage()); }
        }
        transferQueue.close();transferStore.close();
    }
}
