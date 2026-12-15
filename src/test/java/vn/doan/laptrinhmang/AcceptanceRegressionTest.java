package vn.doan.laptrinhmang;
import com.sun.net.httpserver.HttpServer;
import java.net.*;
import java.net.http.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import static vn.doan.laptrinhmang.IntegrationTest.*;

/** Acceptance regressions use sockets and isolated on-disk history. */
@SuppressWarnings("unchecked")
public final class AcceptanceRegressionTest {
 @SuppressWarnings("unchecked")
 private static List<Map<String,Object>> details(Map<String,Object> v){return (List<Map<String,Object>>)v.get("sourceDetails");}
 private static long sum(Map<String,Object> v,String key){return details(v).stream().mapToLong(d->((Number)d.get(key)).longValue()).sum();}
 private static Properties saved(Path p)throws Exception{var v=new Properties();try(var in=Files.newInputStream(p)){v.load(in);}return v;}
 private static void save(Path p,Properties v)throws Exception{try(var out=Files.newOutputStream(p)){v.store(out,"test fixture");}}
 private static void history(Path root)throws Exception {
  Path rr=root.resolve("r");Manifest file;Map<String,Object> before;String healthy,badUrl;
  try(var seed=new LanNode("127.0.0.1",0,root.resolve("seed"));var receiver=new LanNode("127.0.0.1",0,rr)){
   seed.start();receiver.start();healthy=base(seed);
   file=seed.addShare(create(root,"history.bin",3*Manifest.CHUNK_SIZE+7),true);
   try(var bad=new IntegrationTest.Proxy(healthy,0,0,true)){
    badUrl=bad.url();receiver.configureTransfer(0,"round-robin");peers(receiver,badUrl,healthy);download(receiver,file);
    completed(receiver,"history");await(()->!receiver.transferSnapshot(file.id()).get("running").equals(true),5,"checkpoint done");
    before=receiver.transferSnapshot(file.id());verifyOutput(receiver,file);
    check(sum(before,"bytes")==file.size(),"Accepted source bytes exact before restart");
    check(sum(before,"processBytes")==file.size(),"Process bytes exact before restart");
    check(((Number)before.get("retryRequests")).longValue()>0,"Have real retries to restore");
    check(((Number)before.get("failoverAttempts")).longValue()>0,"Have real fallback to restore");
    check(sum(before,"failures")>0,"Have failed requests to restore");
    check(((Map<?,?>)before.get("sources")).values().stream().mapToInt(n->((Number)n).intValue()).sum()==file.hashes().size(),"Chunk and source snapshot consistent");
   }
  }
  try(var r=new LanNode("127.0.0.1",0,rr)){
   r.start();var v=r.transferSnapshot(file.id());
   check(sum(v,"bytes")==sum(before,"bytes"),"Source bytes survive restart");
   check(sum(v,"failures")==sum(before,"failures"),"Source failures survive restart");
   check(v.get("retryRequests").equals(before.get("retryRequests")),"Retry count survives restart");
   check(v.get("failoverAttempts").equals(before.get("failoverAttempts")),"Failover count survives restart");
   check(v.get("sources").equals(before.get("sources")),"Source chunk counts survive restart");
   check(v.get("downloadedBytes").equals(before.get("downloadedBytes")),"Total bytes survive restart");
   check(v.get("activeMillis").equals(before.get("activeMillis")),"Downtime excluded");
   check(sum(v,"processBytes")==0 && sum(v,"processFailures")==0,"Process counters reset independently");
   check(((Number)v.get("processRetryRequests")).longValue()==0,"Process retry resets");
   check(details(v).stream().allMatch(d->d.get("state").equals("UNKNOWN")),"Restart does not invent online state");
   check(((Number)v.get("recoveryCount")).longValue()>0,"Recovery history counted");
   check(v.get("historyCoverage").equals("complete"),"New history coverage explicit");
   post(r,"/api/resume",Map.of("id",file.id()));post(r,"/api/resume",Map.of("id",file.id()));
   var again=r.transferSnapshot(file.id());
   check(again.get("downloadedBytes").equals(v.get("downloadedBytes")),"Repeated completed resume does not double count");
   check(sum(again,"bytes")==sum(v,"bytes"),"Repeated completed resume preserves source totals");
   post(r,"/api/cleanup",Map.of("id",file.id()));
  }
  try(var r=new LanNode("127.0.0.1",0,rr)){
   r.start();var v=r.transferSnapshot(file.id());
   check(v.get("state").equals("COMPLETED"),"Restores cleaned final file");
   var bins=(List<Map<String,Object>>)v.get("chunkBins");
   check(bins.stream().mapToInt(b->(Integer)b.get("restored")).sum()==file.hashes().size(),"Cleaned final file marks recovered chunks accurately");
   check(sum(v,"bytes")==file.size(),"Second restart does not duplicate contribution");
  }
  Path stats=rr.resolve("transfers").resolve(file.id()).resolve("statistics.properties");
  Properties baseline=saved(stats);var legacy=new Properties();legacy.putAll(baseline);
  for(String k:List.copyOf(legacy.stringPropertyNames()))if(k.startsWith("sourceBytes.")||k.startsWith("sourceFailures.")||Set.of("telemetryVersion","retryRequests","failoverAttempts","recoveryCount","attempted","historyCoverage").contains(k))legacy.remove(k);
  save(stats,legacy);
  try(var r=new LanNode("127.0.0.1",0,rr)){
   var v=r.transferSnapshot(file.id());
   check(v.get("state").equals("COMPLETED"),"Legacy history keeps valid output");
   check(v.get("downloadedBytes").equals(before.get("downloadedBytes")),"Legacy total preserved");
   check(v.get("sources").equals(before.get("sources")),"Legacy chunk contributions preserved");
   check(v.get("historyCoverage").equals("legacy-partial"),"Legacy missing source bytes disclosed");
   check(sum(v,"bytes")==0,"Legacy source bytes not invented");
  }
  var gap=new Properties();gap.putAll(baseline);gap.setProperty("downloadedBytes","0");
  for(String k:List.copyOf(gap.stringPropertyNames()))if(k.startsWith("sourceBytes."))gap.remove(k);
  save(stats,gap);
  try(var r=new LanNode("127.0.0.1",0,rr)){
   var v=r.transferSnapshot(file.id());
   check(v.get("state").equals("COMPLETED"),"Checkpoint gap keeps cleaned valid final output");
   check(v.get("historyCoverage").equals("checkpoint-gap"),"Byte gap detected even after temporary chunk cleanup");
   check(sum(v,"bytes")==0,"Missing contributions are not invented to fill a gap");
   check(((Number)v.get("received")).longValue()==file.size(),"Current verified bytes independent of history gap");
  }
  var damaged=new Properties();damaged.putAll(baseline);damaged.setProperty("attempted", "not_base64!");
  save(stats,damaged);
  try(var r=new LanNode("127.0.0.1",0,rr)){
   var v=r.transferSnapshot(file.id());
   check(v.get("state").equals("COMPLETED"),"Damaged telemetry does not corrupt data");
   check(v.get("downloadedBytes").equals(before.get("downloadedBytes")),"Core stats survive damaged optional telemetry");
   check(v.get("historyCoverage").equals("reset-after-invalid"),"Damaged telemetry disclosed");
   check(sum(v,"bytes")==0,"Partial parse not published");
  }
 }
 private static void retryAcrossRestart(Path root)throws Exception{
  var pool=Executors.newVirtualThreadPerTaskExecutor();var rr=root.resolve("retry");Files.createDirectories(rr);Files.createDirectories(root.resolve("out"));
  var content=new byte[]{7};var m=new Manifest(Manifest.hash(content),"retry.bin",1,Manifest.CHUNK_SIZE,List.of(Manifest.hash(content)));
  var j=new DownloadJob(m,rr,root.resolve("out"),List.of("http://127.0.0.1:1"),pool);
  try {
   j.start();await(()->((Number)j.json().get("failedRequests")).longValue()>0,5,"failed attempt");j.pause();
   await(()->!j.isRunning(),5,"paused");long failures=((Number)j.json().get("failedRequests")).longValue();
   var restored=new DownloadJob(m,rr,root.resolve("out"),List.of("http://127.0.0.1:1"),pool);
   restored.start();await(()->((Number)restored.json().get("failedRequests")).longValue()>failures,5,"next failed attempt");restored.pause();
   await(()->!restored.isRunning(),5,"paused again");
   check(((Number)restored.json().get("retryRequests")).longValue()>0,"Attempt bitmap detects retries after process reconstruction");
   check(((Number)restored.json().get("downloadedBytes")).longValue()==0,"Failed requests do not add accepted bytes");
  }finally{pool.shutdownNow();}
 }
 private static void responsiveManifest(Path root)throws Exception{
  var entered=new CountDownLatch(1);var release=new CountDownLatch(1);
  var pool=Executors.newVirtualThreadPerTaskExecutor();
  var slow=HttpServer.create(new InetSocketAddress("127.0.0.1",0),4);slow.setExecutor(pool);
  slow.createContext("/",ex->{entered.countDown();try{release.await(5,TimeUnit.SECONDS);ex.sendResponseHeaders(404,-1);}catch(Exception ignored){}finally{ex.close();}});
  slow.start();
  try(var r=new LanNode("127.0.0.1",0,root.resolve("responsive"))){
   r.start();peers(r,"http://127.0.0.1:"+slow.getAddress().getPort());
   var downloading=pool.submit(()->{try{r.download("a".repeat(64));}catch(Exception ignored){}});
   check(entered.await(3,TimeUnit.SECONDS),"Manifest request reached slow source");
   var req=HttpRequest.newBuilder(URI.create(base(r)+"/api/status")).timeout(java.time.Duration.ofSeconds(2)).header("X-Lan-Token",r.token()).build();
   long start=System.nanoTime();var response=HTTP.send(req,HttpResponse.BodyHandlers.ofString());
   check(response.statusCode()==200,"Status responsive during blocked manifest");
   check((System.nanoTime()-start)<2_000_000_000L,"Status avoids manifest-held monitor");
   release.countDown();downloading.get(5,TimeUnit.SECONDS);
  }finally{release.countDown();slow.stop(0);pool.shutdownNow();}
 }
 private static void transientFileLock(Path root)throws Exception {
  Path target=root.resolve("replace.txt");Files.writeString(target,"old");
  var pool=Executors.newSingleThreadExecutor();
  try {
   Future<?> result;
   try(var channel=java.nio.channels.FileChannel.open(target,java.nio.file.StandardOpenOption.READ,
       (OpenOption)Class.forName("com.sun.nio.file.ExtendedOpenOption").getField("NOSHARE_DELETE").get(null))) {
    result=pool.submit(()->{try{Wire.atomicWrite(target,new byte[]{9,8,7});}catch(Exception e){throw new RuntimeException(e);}});
    Thread.sleep(45);
   }
   result.get(3,TimeUnit.SECONDS);
   check(Arrays.equals(Files.readAllBytes(target),new byte[]{9,8,7}),"Atomic replace retries transient Windows target lock");
   try(var paths=Files.list(root)){check(paths.noneMatch(p->p.getFileName().toString().startsWith(".writing-")),"Atomic write cleans temporary files");}
  }finally{pool.shutdownNow();}
 }
 private static void peerBudget(Path root)throws Exception {
  try(var node=new LanNode("127.0.0.1",0,root.resolve("budget"))){
   node.start();var f=LanNode.class.getDeclaredField("peerRequests");f.setAccessible(true);
   var budget=(Semaphore)f.get(node);budget.acquire(16);
   try{
    check(request(node,"/peer/catalog",null,false).statusCode()==503,"Peer overload returns bounded busy response");
    check(request(node,"/api/status",null,true).statusCode()==200,"Admin status available while peer slots are full");
   }finally{budget.release(16);}
   check(request(node,"/peer/catalog",null,false).statusCode()==200,"Peer response recovers after budget release");
   request(node,"/peer/chunk?id=invalid&index=0",null,false);
   check(budget.availablePermits()==16,"Peer error paths release permit");
   var m=node.addShare(create(root,"budget.bin",3),true);
   check(request(node,"/peer/chunk?id="+m.id()+"&index=0",null,false).statusCode()==200,"Bounded peer service still transfers chunks");
  }
 }
 private static void removalRetry(Path root)throws Exception {
  Path transfer=root.resolve("remove-transfers"),output=root.resolve("remove-output");
  Files.createDirectories(transfer);Files.createDirectories(output);
  byte[] bytes={7};var m=new Manifest(Manifest.hash(bytes),"remove.bin",1,Manifest.CHUNK_SIZE,List.of(Manifest.hash(bytes)));
  var pool=Executors.newVirtualThreadPerTaskExecutor();
  try {
   var initial=new DownloadJob(m,transfer,output,List.of(),pool);
   Files.write(initial.directory.resolve("0.chunk"),bytes);
   var job=new DownloadJob(m,transfer,output,List.of(),pool);
   try(var channel=java.nio.channels.FileChannel.open(job.directory.resolve("0.chunk"),StandardOpenOption.READ,
       (OpenOption)Class.forName("com.sun.nio.file.ExtendedOpenOption").getField("NOSHARE_DELETE").get(null))){
    try{job.remove();throw new AssertionError("Locked chunk deletion unexpectedly succeeded");}
    catch(java.io.IOException expected){check(true,"Deletion failure is reported");}
    check(job.canShare(),"Failed removal does not permanently mark job removed");
    check(Arrays.equals(job.readChunk(0),bytes),"Retained locked chunk remains readable after failure");
   }
   job.remove();check(!Files.exists(job.directory),"Removal can be retried after lock release");
  }finally{pool.shutdownNow();}
 }
 // Trạng thái đĩa ở hai phía của thao tác công bố khối cuối (ngắn hơn 1 MiB).
 private static void pendingContribution(Path root)throws Exception {
  Path transfers=Files.createDirectories(root.resolve("pending")),output=Files.createDirectories(root.resolve("out"));
  Manifest file=Manifest.create(create(root,"pending.bin",Manifest.CHUNK_SIZE+7));
  String peer="http://127.0.0.1:19801";
  byte[] data=Files.readAllBytes(root.resolve("pending.bin"));
  try(var pool=Executors.newVirtualThreadPerTaskExecutor()){
   var job=new DownloadJob(file,transfers,output,List.of(peer),pool);
   job.checkpoint();
   Path stats=job.directory.resolve("statistics.properties"),chunk=job.directory.resolve("1.chunk");
   var intent=saved(stats);
   intent.setProperty("pendingFile",file.id());
   intent.setProperty("pendingIndex","1");
   intent.setProperty("pendingPeer",peer);
   save(stats,intent);
   var missing=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(missing.count()==0 && sum(missing.json(),"bytes")==0,"Interrupted before publication adds nothing");
   Files.write(chunk,new byte[7]);
   var corrupt=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(corrupt.count()==0 && !Files.exists(chunk) && sum(corrupt.json(),"bytes")==0,"Invalid pending chunk is not attributed");
   Files.write(chunk,Arrays.copyOfRange(data,Manifest.CHUNK_SIZE,data.length));
   var replay=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(replay.count()==1 && replay.json().get("sources").equals(Map.of(peer,1)),"Published pending chunk counted once");
   check(sum(replay.json(),"bytes")==7 && replay.json().get("downloadedBytes").equals(7L),"Use actual last chunk length");
   check(sum(replay.json(),"processBytes")==0,"Recovered bytes are not network activity in new process");
   var again=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(again.json().get("sources").equals(Map.of(peer,1)),"Repeated replay starts from the pre-write snapshot");
   again.checkpoint();
   check(!saved(stats).containsKey("pendingIndex"),"Checkpoint consumes pending record");
   var committed=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(sum(committed.json(),"bytes")==7 && committed.json().get("sources").equals(Map.of(peer,1)),"No duplicate after checkpoint");
   intent.setProperty("pendingFile","different-file");
   save(stats,intent);
   var invalid=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(invalid.count()==1 && invalid.json().get("sources").equals(Map.of()),"Wrong manifest cannot attribute a valid block");
   intent.remove("pendingFile");intent.remove("pendingIndex");intent.remove("pendingPeer");save(stats,intent);
   var old=new DownloadJob(file,transfers,output,List.of(peer),pool);
   check(old.count()==1 && old.json().get("sources").equals(Map.of()) &&
     old.json().get("historyCoverage").equals("checkpoint-gap"),"Old gap remains explicit even with only one configured peer");
  }
 }
 public static void main(String[] args)throws Exception{
  assertions=0;Path root=Files.createTempDirectory(Path.of("target").toAbsolutePath(),"acceptance-");
  history(root);pendingContribution(root);retryAcrossRestart(root);responsiveManifest(root);peerBudget(root);
  if(System.getProperty("os.name").startsWith("Windows")){transientFileLock(root);removalRetry(root);}
  System.out.println("ACCEPTANCE REGRESSION TESTS PASSED ("+assertions+" assertions)");
 }
}
