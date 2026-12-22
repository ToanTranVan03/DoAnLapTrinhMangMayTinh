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
    final Path directory;
    Path output;
    private final Path downloadsRoot;
    private String replaceHash="";
    private volatile boolean managed, yielded;
    private volatile int workers=4;
    private final BandwidthLimiter sessionLimiter=new BandwidthLimiter();
    private final ExecutorService tasks;
    private final Wire.Client client;
    private final TransferPolicy policy;
    private final PerformanceTelemetry performance=new PerformanceTelemetry();
    private volatile String phase="RECEIVING";
    private long firstStartedAt;
    private long createdAt = System.currentTimeMillis(), completedAt, totalDownloadedBytes, activeMillis, activeStartedAt, failedRequests;
    private volatile int knownAvailabilitySources;
    private final boolean[] done;
    // Quan sát chỉ ghi nhận yêu cầu ứng dụng, không suy đoán gói TCP.
    private final Map<Integer, String> inFlight = new HashMap<>(), chunkOrigins = new HashMap<>();
    private final BitSet recovered = new BitSet(), failed = new BitSet();
    private final BitSet attempted = new BitSet();
    private final Map<String, Long> sourceBytes = new TreeMap<>(), sourceFailures = new TreeMap<>();
    private final Map<String, String> sourceState = new TreeMap<>();
    private final Map<String, Long> sourceObservedAt = new TreeMap<>();
    private final Map<String, Long> processSourceBytes = new TreeMap<>(), processSourceFailures = new TreeMap<>();
    private long processRetryRequests, processFailoverAttempts, recoveryCount;
    private String historyCoverage = "complete";
    private long retryRequests, failoverAttempts;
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
        this.manifest = manifest; this.tasks = tasks; this.peers = List.copyOf(peers); this.client = client; this.policy = policy; this.performance.realtime=policy.realtime;
        downloadsRoot=downloads.toRealPath();
        if(!downloadsRoot.equals(downloads.getParent().toRealPath().resolve(downloads.getFileName())))throw new IOException("Không ghi qua liên kết thư mục downloads");
        directory = transfers.resolve(manifest.id()); Files.createDirectories(directory);
        // Content prefix prevents different files with equal names from overwriting each other.
        String safeName = manifest.name().replaceAll("[<>:\"/\\\\|?*]", "_").replaceAll("[. ]+$", "_");
        if (safeName.length() > 180) safeName = safeName.substring(0, 180);
        output = downloads.resolve(manifest.id().substring(0, 12) + "-" + safeName);
        Path outputConfig=directory.resolve("output.properties");
        if(Files.exists(outputConfig)){var config=new Properties();try(var in=Files.newBufferedReader(outputConfig)){config.load(in);}output=safeOutput(config.getProperty("name"));replaceHash=config.getProperty("replaceHash","");}
        done = new boolean[manifest.hashes().size()];
        Wire.atomicWrite(directory.resolve("manifest.txt"), manifest.encode().getBytes(StandardCharsets.UTF_8));
        savePeers(); validateSaved();
        for (int i = 0; i < done.length; i++) if (done[i]) recovered.set(i);
        restoreStatistics();
        cancelled = Files.exists(directory.resolve("cancelled"));
        if (Files.isRegularFile(output) && Files.size(output) == manifest.size()
                && Manifest.hashFile(output).equals(manifest.id())) {
            Arrays.fill(done, true); recovered.set(0, done.length); state = "COMPLETED"; message = "Tệp hoàn chỉnh, SHA-256 hợp lệ";
        }
        if (totalDownloadedBytes < received() && historyCoverage.equals("complete")) historyCoverage = "checkpoint-gap";
        if (count() > 0) { policy.realtime.publish("CHUNK_RESTORED",manifest.id(),Map.of("restoredChunks",count(),"total",done.length,"scope","disk verification, not network receipt"));
            policy.realtime.publish("RECOVERY",manifest.id(),Map.of("restoredChunks",count(),"total",done.length,"scope","verified disk blocks"));
            recoveryCount++; log("[RECOVERY] Đã xác minh lại " + count() + " khối khi mở phiên"); }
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
    /** Không tin trạng thái cũ trên đĩa, kiểm lại độ dài và hash trước khi công nhận khối phục hồi. */
    private void validateSaved() throws IOException {
        for (int i = 0; i < done.length; i++) {
            Path file = block(i);
            synchronized (this) { done[i] = false; }
            boolean valid = false;
            if (Files.isRegularFile(file)) {
                valid = Files.size(file) == manifest.length(i) && Manifest.hashFile(file).equals(manifest.hashes().get(i));
                if (!valid) Files.delete(file);
            }
            // Hash/I/O nằm ngoài monitor để trang trạng thái vẫn đọc được tiến độ kiểm tra.
            synchronized (this) {
                done[i] = valid;
                if (!valid) { recovered.clear(i); chunkOrigins.remove(i); }
            }
        }
    }
    void managed(){managed=true;}
    synchronized void resetFailure(){policy.sources.resetAuthorization();if(!running.get()&&(state.equals("ERROR")||state.equals("FAILED")))state="PAUSED";}
    synchronized void recheckCompleted() throws IOException {
        if(!running.get()&&state.equals("COMPLETED")&&(!Files.isRegularFile(output)||Files.size(output)!=manifest.size()||!Manifest.hashFile(output).equals(manifest.id()))){state="PAUSED";completedAt=0;validateSaved();}
    }
    void configureRuntime(int workers,int limit){this.workers=workers;sessionLimiter.configure(limit*1024L);}
    private Path safeOutput(String name) throws IOException {
        if(name==null || name.isBlank() || name.length()>200 || name.matches(".*[<>:\\\"/\\\\|?*\\x00-\\x1f].*") || name.equals(".") || name.equals("..") || name.endsWith(".") || name.endsWith(" ") || name.matches("(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\\..*)?"))throw new IllegalArgumentException("Tên tệp không an toàn");
        Path path=downloadsRoot.resolve(name).normalize();
        if(!path.getParent().equals(downloadsRoot) || Files.isSymbolicLink(path) || !downloadsRoot.toRealPath().equals(downloadsRoot))throw new IOException("Đường dẫn tải không an toàn");
        return path;
    }
    synchronized void saveAsCompleted(String name,boolean replace) throws IOException {
        if(!isCompleted())throw new IllegalArgumentException("Chỉ lưu bản khác khi đã hoàn tất");
        Path previous=output;
        if(Files.isSymbolicLink(previous)||Files.size(previous)!=manifest.size()||!Manifest.hashFile(previous).equals(manifest.id()))throw new IOException("Tệp nguồn lưu không còn hợp lệ");
        Path next=safeOutput(name);if(previous.equals(next))return;
        chooseOutput(name,replace);
        Path temp=directory.resolve("assembled.tmp");
        try{
            if(Files.isSymbolicLink(temp))throw new IOException("Tệp tạm không an toàn");
            Files.copy(previous,temp,StandardCopyOption.REPLACE_EXISTING);
            if(Files.size(temp)!=manifest.size()||!Manifest.hashFile(temp).equals(manifest.id()))throw new IOException("SHA-256 bản lưu không khớp");
            safeOutput(name);
            if(Files.exists(next)){
                String current=Manifest.hashFile(next);
                if(current.equals(manifest.id())&&Files.size(next)==manifest.size()){Files.delete(temp);return;}
                if(replaceHash.isEmpty()||!current.equals(replaceHash))throw new IOException("Tệp đích thay đổi");
                try{Files.move(temp,next,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}
                catch(AtomicMoveNotSupportedException noAtomic){Files.move(temp,next,StandardCopyOption.REPLACE_EXISTING);}
            }else Files.move(temp,next);
        }catch(IOException e){chooseOutput(previous.getFileName().toString(),false);throw e;}
    }
    synchronized void chooseOutput(String name,boolean replace) throws IOException {
        if(running.get())throw new IllegalArgumentException("Tạm dừng trước khi đổi tên");
        Path next=safeOutput(name);String expected="";
        if(Files.exists(next)){
            if(!Files.isRegularFile(next))throw new IOException("Đích không phải tệp thường");
            String hash=Manifest.hashFile(next);
            if(!hash.equals(manifest.id()) || Files.size(next)!=manifest.size()){
                if(!replace)throw new IllegalArgumentException("Tệp đã tồn tại; chọn tên khác hoặc xác nhận thay thế");
                expected=hash;
            }
        }
        var props=new Properties();props.setProperty("name",name);props.setProperty("replaceHash",expected);
        var out=new StringWriter();props.store(out,"Confirmed output policy");Wire.atomicWrite(directory.resolve("output.properties"),out.toString().getBytes(StandardCharsets.UTF_8));
        output=next;replaceHash=expected;
    }
    synchronized void start() {
        if (cancelled || removed) throw new IllegalArgumentException("Phiên đã hủy; xóa phiên trước khi tải lại");
        if (state.equals("COMPLETED") || !running.compareAndSet(false, true)) return;
        policy.sources.jobStarted(manifest.id());
        pause = false; yielded=false;phase="RECEIVING";performance.algorithm(policy.scheduler()); state = "DOWNLOADING"; message = "Đang tải các khối còn thiếu";
        if(firstStartedAt==0)firstStartedAt=System.currentTimeMillis();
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
            if (!(name.matches("[0-9]+\\.chunk") || Set.of("manifest.txt", "peers.txt", "cancelled", "assembled.tmp", "statistics.properties", "output.properties").contains(name))
                    || Files.isDirectory(file, LinkOption.NOFOLLOW_LINKS))
                throw new IOException("Unexpected transfer entry; nothing removed: " + name);
        }
        // No worker remains; peer reads and peer-list writes use the same monitor.
        // Keep the manifest until data deletion succeeds, so an I/O error remains recoverable.
        for (Path file : files) if (!file.getFileName().toString().equals("manifest.txt")) Files.deleteIfExists(file);
        Files.deleteIfExists(directory.resolve("manifest.txt"));
        Files.delete(directory); removed = true;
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
        events.addFirst(java.time.Instant.now() + " " + value);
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
                performance.algorithm(scheduledMode);
                var permittedPeers=plannedPeers.stream().filter(policy.sources::available).toList();
                var strategy=SchedulingStrategy.of(scheduledMode);
                var planner = !scheduledMode.equals("round-robin")
                        ? ChunkPlanner.refresh(permittedPeers, manifest, client, tasks, () -> pause || cancelled,policy.sources)
                        : ChunkPlanner.fallback(permittedPeers);
                knownAvailabilitySources = planner.knownSources();
                missing = new ArrayList<>(strategy.blocks(missing,planner));
                long plannedAt = System.nanoTime();
                int before = count();
                if(scheduledMode.equals("adaptive")){
                    var completion=new ExecutorCompletionService<Boolean>(tasks);int next=0,active=0;
                    while(next<missing.size()&&active<workers){int index=missing.get(next++);completion.submit(()->fetch(index,strategy.sources(index,round,planner,policy.sources)));active++;}
                    while(active>0){
                        completion.take().get();active--;
                        if(!pause&&!cancelled&&next<missing.size()&&System.nanoTime()-plannedAt<2_000_000_000L&&scheduledMode.equals(policy.scheduler())&&plannedPeers.equals(peers)){
                            int index=missing.get(next++);completion.submit(()->fetch(index,strategy.sources(index,round,planner,policy.sources)));active++;
                        }
                    }checkpoint();
                }else{
                for (int offset = 0; offset < missing.size() && !pause; offset += workers) {
                    if (!scheduledMode.equals(policy.scheduler()) || !plannedPeers.equals(peers)) break;
                    var batch = new ArrayList<Callable<Boolean>>();
                    for (int k = offset; k < Math.min(offset + workers, missing.size()); k++) {
                        int index = missing.get(k); batch.add(() -> fetch(index, strategy.sources(index, round,planner,policy.sources)));
                    }
                    boolean any = false;
                    for (var future : tasks.invokeAll(batch)) any |= future.get();
                    checkpoint();
                    // Do not probe every remaining block when all sources are unavailable.
                    if (!any || System.nanoTime() - plannedAt >= 2_000_000_000L) break;
                }
                }
                round++;
                if (pause) break;
                if (!scheduledMode.equals(policy.scheduler()) || !plannedPeers.equals(peers)) continue;
                if (count() == before) {
                    state = "WAITING"; message = "Nguồn chưa sẵn sàng. Tự thử lại sau 2 giây; giữ nguyên khối đã tải.";
                    log("[WAITING] Không còn khối tải được trong lượt này; thử lại sau 2 giây");
                    if(managed){yielded=true;break;}
                    Thread.sleep(2000);
                } else { state = "DOWNLOADING"; message = "Đang tải các khối còn thiếu"; }
            }
            if(!yielded){state = "PAUSED"; message = "Đã lưu tiến độ. Nhấn Tiếp tục để tải phần còn thiếu.";}
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); state = "PAUSED"; message = "Đã dừng; khối đã ghi vẫn còn trên đĩa";
        } catch (Exception e) {
            if (pause || cancelled) { state = "PAUSED"; message = "Đã dừng và giữ tiến độ"; }
            else { state = "ERROR"; message = "Lỗi: " + failureMessage(e); log(message); }
        } finally {
            synchronized (this) {
                if (cancelled) { state = "CANCELLED"; message = "Đã hủy; có thể xóa phiên để dọn các khối tạm"; }
                if (activeStartedAt != 0) { activeMillis += Math.max(0, (System.nanoTime() - activeStartedAt) / 1_000_000); activeStartedAt = 0; }
                try { checkpoint(); } catch (IOException e) { System.err.println("Cannot save transfer statistics: " + e.getMessage()); }
                running.set(false);
                policy.sources.jobEnded(manifest.id());
            }
        }
    }
    // Keep OS permission errors actionable without changing retry or checkpoint behavior.
    private static String failureMessage(Throwable error) {
        Throwable cause = error;
        for (int depth = 0; depth < 16 && cause != null; depth++) {
            if (cause instanceof AccessDeniedException)
                return "Không đủ quyền truy cập tệp hoặc thư mục. Kiểm tra quyền đọc/ghi rồi nhấn Tiếp tục; các khối đã xác minh vẫn được giữ lại.";
            if (cause.getCause() == null || cause.getCause() == cause) break;
            cause = cause.getCause();
        }
        return String.valueOf(cause == null ? error.getMessage() : cause.getMessage());
    }
    private boolean fetch(int index, List<String> sources) throws IOException, InterruptedException {
        try { return fetchObserved(index, sources); }
        finally { synchronized (this) { inFlight.remove(index); } }
    }
    private boolean fetchObserved(int index,List<String> sources)throws IOException,InterruptedException {
        boolean previousFailed=false;
        var remaining=new ArrayList<>(sources);
        while(!remaining.isEmpty()){
            if(pause||cancelled)return false;
            String peer=policy.sources.acquire(remaining,manifest.id(),index,()->pause||cancelled);
            if(peer==null){performance.event("NO_ELIGIBLE_SOURCE","",manifest.id(),index,policy.sources.explanation());return false;}remaining.remove(peer);
            long at=System.nanoTime();boolean retry;
            var own=performance.source(peer);own.begin(System.currentTimeMillis());
            synchronized(this){
                retry=attempted.get(index);if(retry){retryRequests++;processRetryRequests++;policy.realtime.publish("RETRY",manifest.id(),Map.of("chunk",index,"source",peer));}
                attempted.set(index);if(previousFailed){failoverAttempts++;processFailoverAttempts++;policy.realtime.publish("FAILOVER_ATTEMPT",manifest.id(),Map.of("chunk",index,"source",peer));}
                inFlight.put(index,peer);
            }
            performance.event("REQUEST",peer,manifest.id(),index,policy.sources.explanation());
            log("[REQUEST] Khối "+index+" từ "+peer);
            boolean valid=false;String kind="IO";int length=0;
            try{
                final boolean retrying=retry;
                byte[] bytes=client.chunk(peer+"/peer/chunk?id="+manifest.id()+"&index="+index,manifest.length(index),()->pause||cancelled,sessionLimiter,manifest.id(),new Wire.Observer(){
                    public void headers(double ms){own.header(ms,System.currentTimeMillis());policy.sources.metrics(peer).header(ms,System.currentTimeMillis());}
                    public void bytes(int n){performance.bytes(peer,n,retrying);policy.sources.metrics(peer).bytes(n);}
                });
                length=bytes.length;
                policy.realtime.publish("CHUNK_RECEIVED",manifest.id(),Map.of("source",peer,"chunk",index,"bytes",length,"sha256Valid",false));
                if(length!=manifest.length(index)||!Manifest.hash(bytes).equals(manifest.hashes().get(index)))throw new Wire.InvalidChunk();
                valid=commitChunk(index,peer,bytes);kind=valid?"VALID":"CANCELLED";
                if(valid)performance.accepted(length);
                performance.event(kind,peer,manifest.id(),index,valid?"SHA-256 verified; checkpoint committed":"No commit after pause/cancel");
                return valid;
            }catch(IOException|IllegalArgumentException error){
                kind=error instanceof Wire.InvalidChunk?"INVALID":SourcePool.kind(error);
                synchronized(this){failedRequests++;failed.set(index);inFlight.remove(index);sourceFailures.merge(peer,1L,Long::sum);processSourceFailures.merge(peer,1L,Long::sum);sourceState.put(peer,"FAILED");sourceObservedAt.put(peer,System.currentTimeMillis());}
                previousFailed=true;performance.event(kind,peer,manifest.id(),index,error.getMessage());
                log("Khối "+index+": "+peer+" lỗi ("+error.getMessage()+"), thử nguồn kế tiếp");
            }catch(InterruptedException error){kind="CANCELLED";throw error;}
            finally{
                double elapsed=(System.nanoTime()-at)/1e6;
                own.end(valid,length,elapsed,kind,System.currentTimeMillis());policy.sources.finish(peer,manifest.id(),index,valid,length,elapsed,kind);
            }
        }return false;
    }

    // Chỉ một khối đang công bố. Không cho checkpoint của luồng khác xóa dấu chờ
    // giữa hai lần thay tệp. Tải mạng và kiểm tra SHA-256 vẫn chạy song song.
    private synchronized boolean commitChunk(int index, String peer, byte[] bytes) throws IOException {
        if (cancelled || pause || removed || done[index]) return false;
        writeCheckpoint(index, peer);
        Wire.atomicWrite(block(index), bytes);
        done[index] = true;
        failed.clear(index);
        recovered.clear(index);
        chunkOrigins.put(index, peer);
        recordContribution(peer, bytes.length);
        processSourceBytes.merge(peer, (long) bytes.length, Long::sum);
        sourceState.put(peer, "RESPONDED");
        sourceObservedAt.put(peer, System.currentTimeMillis());
        sessionBytes += bytes.length;
        state = "DOWNLOADING";
        message = "Đang tải các khối còn thiếu";
        log("Khối " + index + " đã xác minh từ " + peer);
        checkpoint();
        return true;
    }

    private void recordContribution(String peer, int length) {
        sourceBlocks.computeIfAbsent(peer, ignored -> new AtomicInteger()).incrementAndGet();
        sourceBytes.merge(peer, (long) length, Long::sum);
        totalDownloadedBytes += length;
    }

    private void assemble() throws IOException {
        phase="VERIFYING";
        state = "VERIFYING"; message = "Ghép khối và kiểm tra SHA-256 toàn tệp";
        Path temp = directory.resolve("assembled.tmp");
        if(Files.isSymbolicLink(temp))throw new IOException("Tệp tạm không an toàn");
        try (var out = Files.newOutputStream(temp)) {
            for (int i = 0; i < done.length; i++) Files.copy(block(i), out);
        }
        if (Files.size(temp) != manifest.size() || !Manifest.hashFile(temp).equals(manifest.id()))
            throw new IOException("SHA-256 toàn tệp không khớp. Kiểm tra nguồn và tiếp tục để xác minh lại khối.");
        phase="SAVING";
        synchronized (this) {
            if (cancelled) return;
            if (Files.exists(output)) {
                safeOutput(output.getFileName().toString());
                String current=Manifest.hashFile(output);
                if(current.equals(manifest.id()) && Files.size(output)==manifest.size()) Files.delete(temp);
                else if(!replaceHash.isEmpty() && current.equals(replaceHash)) Files.move(temp,output,StandardCopyOption.REPLACE_EXISTING);
                else throw new IOException("Tệp đích đã thay đổi; cần xác nhận lại, không ghi đè: "+output);
            } else {
                safeOutput(output.getFileName().toString());
                try { Files.move(temp, output); }
                catch (AtomicMoveNotSupportedException e) { Files.move(temp, output); }
            }
            policy.realtime.publish("SHA256_VERIFIED",manifest.id(),Map.of("sha256",manifest.id(),"size",manifest.size(),"valid",true));
            policy.realtime.publish("COMPLETED",manifest.id(),Map.of("chunks",done.length,"size",manifest.size(),"sha256Valid",true));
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
            performance.restore(p);
            performance.network=number(p,"performanceNetworkBytes",0);performance.retryBytes=number(p,"performanceRetryBytes",0);performance.peak=number(p,"performancePeak",0);performance.measured=Boolean.parseBoolean(p.getProperty("performanceMeasured","false"));
            for(String algorithm:p.getProperty("performanceAlgorithms","").split(","))if(Set.of("round-robin","rarest-first","adaptive").contains(algorithm))performance.algorithm(algorithm);
            firstStartedAt=number(p,"firstStartedAt",0);
            createdAt = restoredCreated; completedAt = restoredCompleted; totalDownloadedBytes = restoredBytes;
            activeMillis = restoredTime; failedRequests = restoredFailures; uploadedBlocks.set(restoredUploads);
            sourceBlocks.putAll(restoredSources); events.addAll(restoredEvents);
            restoreTelemetry(p);
            restorePending(p);
        } catch (Exception e) { historyCoverage = "reset-after-invalid"; System.err.println("Skip saved statistics (chunks are retained): " + e.getMessage()); }
    }
    // Đọc telemetry riêng để cấu hình cũ/hỏng không làm mất chunk đã xác minh.
    private void restoreTelemetry(Properties p) {
        if (!"2".equals(p.getProperty("telemetryVersion"))) { historyCoverage = "legacy-partial"; return; }
        try {
            long retries = number(p, "retryRequests", 0), failovers = number(p, "failoverAttempts", 0);
            long recoveries = number(p, "recoveryCount", 0);
            var tried = BitSet.valueOf(Base64.getDecoder().decode(p.getProperty("attempted", "")));
            if (tried.length() > done.length) throw new IOException("Attempt bitmap exceeds manifest");
            var bytes = new TreeMap<String, Long>(); var failures = new TreeMap<String, Long>();
            for (String key : p.stringPropertyNames()) {
                String prefix = key.startsWith("sourceBytes.") ? "sourceBytes." : key.startsWith("sourceFailures.") ? "sourceFailures." : null;
                if (prefix == null) continue;
                String peer = Wire.peer(new String(Base64.getUrlDecoder().decode(key.substring(prefix.length())), StandardCharsets.UTF_8));
                (prefix.equals("sourceBytes.") ? bytes : failures).put(peer, number(p, key, 0));
            }
            long sum = 0; for (long value : bytes.values()) sum = Math.addExact(sum, value);
            if (sum > totalDownloadedBytes) throw new IOException("Source byte totals exceed accepted bytes");
            String coverage = p.getProperty("historyCoverage", "complete");
            if (!Set.of("complete", "legacy-partial", "reset-after-invalid", "checkpoint-gap").contains(coverage)) throw new IOException("Invalid history coverage");
            retryRequests = retries; failoverAttempts = failovers; recoveryCount = recoveries;
            attempted.or(tried); sourceBytes.putAll(bytes); sourceFailures.putAll(failures); historyCoverage = coverage;
        } catch (Exception e) { historyCoverage = "reset-after-invalid"; }
    }
    // Ảnh chụp có dấu chờ luôn chứa các bộ đếm TRƯỚC khi ghi khối.
    // validateSaved đã kiểm tra tệp trên đĩa. Không suy nguồn từ ID hay danh sách peers.
    private void restorePending(Properties p) {
        if (!p.containsKey("pendingIndex") || historyCoverage.equals("reset-after-invalid")) return;
        try {
            if (!manifest.id().equals(p.getProperty("pendingFile"))) throw new IllegalArgumentException();
            int index = Integer.parseInt(p.getProperty("pendingIndex"));
            int length = manifest.length(index);
            String peer = Wire.peer(p.getProperty("pendingPeer", ""));
            if (done[index]) {
                recordContribution(peer, length);
                log("[RECOVERY] Khôi phục thống kê khối " + index + " từ " + peer);
            }
        } catch (IllegalArgumentException e) {
            historyCoverage = "reset-after-invalid";
        }
    }

    synchronized void checkpoint() throws IOException {
        if (!removed) writeCheckpoint(-1, null);
    }

    private void writeCheckpoint(int index, String pendingPeer) throws IOException {
        var p = new Properties(); p.setProperty("format", "1");
        if (pendingPeer != null) {
            p.setProperty("pendingFile", manifest.id());
            p.setProperty("pendingIndex", Integer.toString(index));
            p.setProperty("pendingPeer", pendingPeer);
        }
        performance.save(p);
        p.setProperty("performanceNetworkBytes",Long.toString(performance.network));p.setProperty("performanceRetryBytes",Long.toString(performance.retryBytes));
        p.setProperty("performancePeak",Long.toString(performance.peak));p.setProperty("performanceMeasured",Boolean.toString(performance.measured));
        p.setProperty("performanceAlgorithms",String.join(",",(List<String>)performance.json(policy.sources).get("algorithms")));
        p.setProperty("firstStartedAt",Long.toString(firstStartedAt));
        p.setProperty("createdAt", Long.toString(createdAt)); p.setProperty("completedAt", Long.toString(completedAt));
        p.setProperty("downloadedBytes", Long.toString(totalDownloadedBytes)); p.setProperty("activeMillis", Long.toString(elapsedMillis()));
        p.setProperty("failedRequests", Long.toString(failedRequests)); p.setProperty("uploadedChunks", Integer.toString(uploadedBlocks.get()));
        sourceBlocks.forEach((peer, n) -> p.setProperty("source." + Base64.getUrlEncoder().withoutPadding().encodeToString(peer.getBytes(StandardCharsets.UTF_8)), Integer.toString(n.get())));
        p.setProperty("telemetryVersion", "2"); p.setProperty("historyCoverage", historyCoverage);
        p.setProperty("retryRequests", Long.toString(retryRequests)); p.setProperty("failoverAttempts", Long.toString(failoverAttempts));
        p.setProperty("recoveryCount", Long.toString(recoveryCount));
        p.setProperty("attempted", Base64.getEncoder().encodeToString(attempted.toByteArray()));
        sourceBytes.forEach((peer, n) -> p.setProperty("sourceBytes." + Base64.getUrlEncoder().withoutPadding().encodeToString(peer.getBytes(StandardCharsets.UTF_8)), n.toString()));
        sourceFailures.forEach((peer, n) -> p.setProperty("sourceFailures." + Base64.getUrlEncoder().withoutPadding().encodeToString(peer.getBytes(StandardCharsets.UTF_8)), n.toString()));
        int i = 0; for (String event : events) p.setProperty("event." + i++, event);
        var out = new ByteArrayOutputStream(); p.store(out, "LAN transfer statistics");
        int trace=Integer.parseInt(p.getProperty("perf.events","0"));
        while(out.size()>240000&&trace>0){
            String prefix="perf.event."+(--trace)+".";
            for(String key:new ArrayList<>(p.stringPropertyNames()))if(key.startsWith(prefix))p.remove(key);
            p.setProperty("perf.events",Integer.toString(trace));p.setProperty("perf.traceTruncated","true");
            out.reset();p.store(out,"LAN transfer statistics");
        }
        Wire.atomicWrite(directory.resolve("statistics.properties"), out.toByteArray());
    }
    synchronized Map<String, Object> json() {
        var result = new LinkedHashMap<String, Object>(manifest.json());
        result.put("performance",performance.json(policy.sources));
        result.put("pipeline",Map.of("chunkPercent",manifest.size()==0?(isCompleted()?100:0):100.0*received()/manifest.size(),"outputVerified",isCompleted(),"phase",isCompleted()?"COMPLETED":phase));
        result.put("state", state); result.put("message", message); result.put("completedChunks", count());
        result.put("received", received()); result.put("output", output.toString()); result.put("running", running.get());
        result.put("availableForPeers", canShare()); result.put("uploadedChunks", uploadedBlocks.get());
        double seconds = Math.max(0.001, (System.nanoTime() - startedAt) / 1e9);
        result.put("bytesPerSecond", running.get() ? (long)(sessionBytes / seconds) : 0);
        var usage = new TreeMap<String, Integer>(); sourceBlocks.forEach((p, n) -> usage.put(p, n.get()));
        result.put("sources", usage); result.put("events", List.copyOf(events));
        result.put("startedAt",firstStartedAt);
        result.put("createdAt", createdAt); result.put("completedAt", completedAt);
        result.put("downloadedBytes", totalDownloadedBytes); result.put("activeMillis", elapsedMillis());
        result.put("averageBytesPerSecond", elapsedMillis() == 0 ? 0 : (long)(totalDownloadedBytes * 1000.0 / elapsedMillis()));
        result.put("failedRequests", failedRequests); result.put("scheduler", policy.scheduler());
        result.put("knownAvailabilitySources", knownAvailabilitySources);
        result.put("observationScope", "Counters cumulative since telemetry-v2; request states current-process");
        result.put("historyCoverage", historyCoverage); result.put("recoveryCount", recoveryCount);
        result.put("processRetryRequests", processRetryRequests); result.put("processFailoverAttempts", processFailoverAttempts);
        result.put("retryRequests", retryRequests); result.put("failoverAttempts", failoverAttempts);
        result.put("chunkBins", chunkBins());
        var observed = new TreeSet<String>(peers); observed.addAll(sourceBytes.keySet()); observed.addAll(sourceFailures.keySet()); observed.addAll(sourceBlocks.keySet());
        result.put("sourceDetails", observed.stream().map(peer -> Map.of(
                "peer", peer, "bytes", sourceBytes.getOrDefault(peer, 0L),
                "failures", sourceFailures.getOrDefault(peer, 0L),
                "state", inFlight.containsValue(peer) ? "REQUESTING" : sourceState.getOrDefault(peer, "UNKNOWN"),
                "scope", "cumulative-since-telemetry-v2", "stateScope", "current-process",
                "processBytes", processSourceBytes.getOrDefault(peer, 0L), "processFailures", processSourceFailures.getOrDefault(peer, 0L),
                "observedAt", sourceObservedAt.getOrDefault(peer, 0L))).toList());
        return result;
    }
    /** Gộp tối đa 256 ô để tệp lớn không tạo hàng chục nghìn phần tử DOM. */
    private List<Map<String, Object>> chunkBins() {
        var bins = new ArrayList<Map<String, Object>>();
        int step = Math.max(1, (done.length + 255) / 256);
        for (int from = 0; from < done.length; from += step) {
            int to = Math.min(done.length, from + step), verified = 0, active = 0, errors = 0, restored = 0;
            var origins = new TreeSet<String>();
            for (int i = from; i < to; i++) {
                if (done[i]) { verified++; if (chunkOrigins.containsKey(i)) origins.add(chunkOrigins.get(i)); }
                if (inFlight.containsKey(i)) { active++; origins.add(inFlight.get(i)); }
                if (failed.get(i) && !done[i]) errors++;
                if (recovered.get(i) && done[i]) restored++;
            }
            bins.add(Map.of("from", from, "to", to - 1, "total", to - from, "verified", verified,
                    "active", active, "failed", errors, "restored", restored, "requestSources", origins));
        }
        return bins;
    }

}
