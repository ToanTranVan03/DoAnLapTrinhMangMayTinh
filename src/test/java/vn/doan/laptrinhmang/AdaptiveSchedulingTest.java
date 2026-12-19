package vn.doan.laptrinhmang;
import java.nio.file.*;import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;import java.net.*;import javax.net.ssl.SSLHandshakeException;
public final class AdaptiveSchedulingTest {
 static int n;static void ok(boolean b,String text){n++;if(!b)throw new AssertionError(text);System.out.println("PASS CK05 "+text);}
 interface Run {void go()throws Exception;}static void rejects(Run r,String text)throws Exception{boolean hit=false;try{r.go();}catch(Exception e){hit=true;}ok(hit,text);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory(Path.of("target"),"ck05-unit-").toAbsolutePath();var executor=Executors.newVirtualThreadPerTaskExecutor();
  try{
   ok(SourceMetrics.ewma(100,200)==125,"EWMA alpha 0.25");ok(SourceMetrics.ewma(0,20)==20,"EWMA first observation");
   var fresh=new SourceMetrics();ok(Double.isFinite(fresh.score())&&fresh.score()>0&&fresh.score()<1,"new source finite neutral score");
   var fast=new SourceMetrics();var slow=new SourceMetrics();
   for(int i=0;i<10;i++){fast.begin(i);fast.header(5,i+1);fast.end(true,1048576,25,"VALID",100+i);slow.begin(i);slow.header(200,i+1);slow.end(true,1048576,500,"VALID",100+i);}
   ok(fast.score()>slow.score(),"fast stable source scores higher");
   double original=fast.score();for(int i=0;i<20;i++){fast.begin(i);fast.end(false,0,1,"INVALID",100+i);}
   ok(fast.score()<original,"recent failures penalized");ok(fast.invalid==20,"invalid chunks counted");
   ok(fast.json(120).get("state").equals("BACKOFF"),"temporary backoff represented");
   ok(SourcePool.kind(new Wire.HttpFailure(403)).equals("AUTH"),"403 authorization classification");
   ok(SourcePool.kind(new Wire.HttpFailure(401)).equals("AUTH"),"401 authorization classification");
   ok(SourcePool.kind(new Wire.HttpFailure(503)).equals("BUSY"),"503 busy classification");
   ok(SourcePool.kind(new Wire.HttpFailure(429)).equals("BUSY"),"429 rate classification");
   ok(SourcePool.kind(new Wire.HttpFailure(404)).equals("MISSING"),"404 missing classification");
   ok(SourcePool.kind(new SocketTimeoutException()).equals("TIMEOUT"),"timeout classification");
   ok(SourcePool.kind(new SSLHandshakeException("certificate denied")).equals("AUTH"),"TLS failure is not downgraded");
   var reset=new javax.net.ssl.SSLException("transport interrupted",new SocketException("reset"));
   ok(SourcePool.kind(reset).equals("IO"),"TLS transport reset remains retryable without downgrade");
   var badCert=new javax.net.ssl.SSLHandshakeException("untrusted");badCert.initCause(new java.security.cert.CertificateException("denied"));
   ok(SourcePool.kind(badCert).equals("AUTH"),"certificate rejection stays blocked");
   var pool=new SourcePool();String a="http://127.0.0.1:21001",b="http://127.0.0.1:21002";
   pool.metrics(a).denied=true;ok(!pool.available(a),"denied source cannot schedule");ok(pool.acquire(List.of(a),"f",0,()->false)==null,"no repeated denied request");
   pool.resetAuthorization();ok(pool.available(a),"explicit authorization reset allows revalidation");
   ok(pool.acquire(List.of(a),"f1",0,()->false).equals(a),"first source slot");ok(pool.acquire(List.of(a),"f2",0,()->false).equals(a),"shared second slot");
   long earlierActive=((Number)pool.snapshot().getFirst().get("activeTasks")).longValue();ok(earlierActive==2,"atomic node snapshot respects shared source cap");
   var third=executor.submit(()->pool.acquire(List.of(a),"f3",0,()->false));Thread.sleep(80);ok(!third.isDone(),"node-wide source cap across files");
   pool.finish(a,"f1",0,true,10,10,"VALID");ok(third.get(2,TimeUnit.SECONDS).equals(a),"source slot released on completion");
   pool.finish(a,"f2",0,true,10,10,"VALID");pool.finish(a,"f3",0,true,10,10,"VALID");
   pool.acquire(List.of(a),"later",0,()->false);
   long laterActive=((Number)pool.snapshot().getFirst().get("activeTasks")).longValue();
   ok(earlierActive+laterActive==3&&laterActive==1,"staggered observations can overcount; atomic pool remains authoritative");
   pool.finish(a,"later",0,true,1,1,"VALID");
   ok(((Number)pool.snapshot().getFirst().get("activeTasks")).longValue()==0,"atomic snapshot releases all leases");
   pool.acquire(List.of(a),"x",1,()->false);pool.finish(a,"x",1,false,0,1,"AUTH");ok(!pool.available(a),"authorization failure remains blocked after cooldown");
   pool.resetAuthorization();pool.metrics(a).cooldown=0;ok(pool.metrics(a).active==0,"concurrent completion leaves no active slots");
   pool.resetAuthorization();pool.jobStarted("one");pool.jobStarted("two");
   pool.acquire(List.of(a),"one",0,()->false);
   ok(pool.acquire(List.of(a),"two",0,()->false).equals(a),"another file receives a source slot");
   var extra=executor.submit(()->pool.acquire(List.of(a),"one",1,()->false));Thread.sleep(60);ok(!extra.isDone(),"one file cannot reserve both source slots while another is active");
   pool.finish(a,"one",0,true,1,1,"VALID");ok(extra.get(2,TimeUnit.SECONDS).equals(a),"fair source reservation resumes after completion");pool.finish(a,"one",1,true,1,1,"VALID");pool.finish(a,"two",0,true,1,1,"VALID");pool.jobEnded("one");pool.jobEnded("two");
   var absent=ChunkPlanner.fallback(List.of(a,b));ok(SchedulingStrategy.of("adaptive").sources(0,0,absent,pool).isEmpty(),"adaptive never assigns unknown bitmap holder");
   ok(SchedulingStrategy.of("round-robin").sources(0,0,absent,pool).equals(List.of(a,b)),"legacy round-robin source ordering retained");
   ok(SchedulingStrategy.of("rarest-first").blocks(List.of(0,1),absent).equals(List.of(0,1)),"legacy unknown availability fallback retained");
   rejects(()->SchedulingStrategy.of("unknown"),"unknown strategy rejected");
   var policy=new TransferPolicy(root);policy.update(0,"adaptive");ok(new TransferPolicy(root).scheduler().equals("adaptive"),"adaptive setting survives restart");
   policy.update(128,"round-robin");ok(policy.scheduler().equals("round-robin"),"switch back to round-robin");policy.update(0,"rarest-first");ok(policy.scheduler().equals("rarest-first"),"switch back to rarest-first");
   var telemetry=new PerformanceTelemetry();telemetry.bytes(a,100,true);telemetry.accepted(80);telemetry.event("VALID",a,"file",0,"actual test observation");telemetry.algorithm("adaptive");
   for(int i=0;i<500;i++)telemetry.event("REQUEST",a,"file",i,"bounded");
   var perf=telemetry.json(pool);ok(perf.get("networkBytes").equals(100L),"network payload counted");ok(perf.get("retryBytes").equals(100L),"retry bytes separately counted");
   ok(perf.get("processGoodBytes").equals(80L),"valid goodput distinguished");ok(((List<?>)perf.get("decisions")).size()==128,"decision ring bounded");
   ok(perf.get("peakBytesPerSecond")==null,"no invented peak before time window");
   var props=new Properties();telemetry.save(props);var restoredTelemetry=new PerformanceTelemetry();restoredTelemetry.restore(props);
   ok(((List<?>)restoredTelemetry.json(pool).get("decisions")).size()==128,"bounded decisions checkpoint restore");
   // Reproduce FAILED with 100% valid chunks: destination collision, not data corruption.
   Files.createDirectories(root.resolve("downloads"));Files.createDirectories(root.resolve("transfers"));Path input=root.resolve("Va chạm.bin");Files.writeString(input,"verified block");
   var manifest=Manifest.create(input);Path chunks=root.resolve("transfers").resolve(manifest.id());Files.createDirectories(chunks);Files.copy(input,chunks.resolve("0.chunk"));
   var job=new DownloadJob(manifest,root.resolve("transfers"),root.resolve("downloads"),List.of(),executor);
   var before=job.json();ok(((Map<?,?>)before.get("performance")).get("processNetworkBytes").equals(0L),"disk recovery is not network traffic");
   Files.writeString(job.output,"personal collision");job.start();long end=System.nanoTime()+3_000_000_000L;while(job.isRunning()&&System.nanoTime()<end)Thread.sleep(10);
   var failed=job.json();ok(failed.get("state").equals("ERROR"),"actual output collision fails");
   var pipeline=(Map<?,?>)failed.get("pipeline");ok(((Number)pipeline.get("chunkPercent")).doubleValue()==100,"received chunks can be 100 independently");
   ok(pipeline.get("outputVerified").equals(false),"FAILED never reports verified output");
   ok(pipeline.get("phase").equals("SAVING"),"failed phase identifies save step");
   ok(Files.readString(job.output).equals("personal collision"),"failed save preserves destination bytes");
   var db=new TransferStore(root);db.importJob(job,"PAUSED");db.snapshot(failed,"FAILED");
   ok(db.detail(manifest.id()).get("performance") instanceof Wire.RawJson,"history persists collected performance JSON");
   try(var c=java.sql.DriverManager.getConnection("jdbc:sqlite:"+db.file);var st=c.createStatement()){st.execute("DROP TABLE transfer_metrics");st.execute("PRAGMA user_version=3");}
   var migrated=new TransferStore(root);ok(migrated.health().get("schemaVersion").equals(4),"CK04 SQLite v3 migrates to v4");
   ok(migrated.known(manifest.id()),"v3 migration preserves existing transfer");
   // Fair token bucket: four workers of one file cannot starve another file.
   var limiter=new BandwidthLimiter();limiter.configure(512*1024);var begin=new CountDownLatch(1);var bProgress=new AtomicInteger();var futures=new ArrayList<Future<?>>();
   long at=System.nanoTime();
   for(int worker=0;worker<4;worker++)futures.add(executor.submit(()->{try{begin.await();for(int i=0;i<8;i++)limiter.acquire(8192,()->false,"A");}catch(InterruptedException e){Thread.currentThread().interrupt();}}));
   futures.add(executor.submit(()->{try{begin.await();for(int i=0;i<8;i++){limiter.acquire(8192,()->false,"B");bProgress.incrementAndGet();}}catch(InterruptedException e){Thread.currentThread().interrupt();}}));
   begin.countDown();for(var future:futures)future.get(5,TimeUnit.SECONDS);
   double seconds=(System.nanoTime()-at)/1e9;ok(bProgress.get()==8,"second file makes progress under contention");ok(seconds>=.50,"aggregate rate budget enforced");ok(seconds<5,"fair admission finishes bounded work");
   limiter.configure(1);var blocked=executor.submit(()->{try{limiter.acquire(1024,()->false,"slow");return false;}catch(InterruptedException e){return true;}});
   Thread.sleep(50);limiter.configure(0);ok(!blocked.get(2,TimeUnit.SECONDS),"live unlimited mode unblocks waiters");
   System.out.println("CK05 SCHEDULING TESTS PASSED ("+n+" assertions)");
  }finally{executor.shutdownNow();executor.awaitTermination(10,TimeUnit.SECONDS);try(var files=Files.walk(root)){for(Path f:files.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(f);}}
 }
}
