package vn.doan.laptrinhmang;
import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
public final class RealtimeEventsTest{
 static int checks;static void check(String name,boolean ok){if(!ok)throw new AssertionError(name);checks++;System.out.println("PASS "+name);}
 public static void main(String[] args)throws Exception{
  try(var h=new RealtimeEvents()){
   h.identity("test-device");
   var first=h.publish("TRANSFER_STATE","job",Map.of("state","WAITING"));
   check("versioned identity envelope",first.json().contains("\"version\":1")&&first.json().contains("test-device"));
   check("SSE framing",first.wire().startsWith("id: "+h.epoch+":1\n"));
   var c=h.subscribe(first.id(),()->{});var second=h.publish("RETRY","job",Map.of("chunk",2));
   check("resync marker after replay",c.next(1).type().equals("RESYNC"));
   check("live delivery follows marker",c.next(1).id().equals(second.id()));c.close();
   var replay=h.subscribe(first.id(),()->{});
   check("Last-Event-ID replay",replay.next(1).id().equals(second.id()));replay.close();
   for(int i=0;i<600;i++)h.publish("TEST","",Map.of("i",i));
   check("ring count bounded",((Number)h.health().get("ringEvents")).intValue()==512);
   var expired=h.subscribe(first.id(),()->{});check("expired ID resync",expired.next(1).type().equals("RESYNC"));expired.close();
   var restart=h.subscribe("different-epoch:1",()->{});check("restart ID resync",restart.next(1).type().equals("RESYNC"));restart.close();
   var clients=new ArrayList<RealtimeEvents.Client>();for(int i=0;i<8;i++)clients.add(h.subscribe(null,()->{}));
   check("eight clients accepted",clients.stream().allMatch(Objects::nonNull));
   check("ninth client rejected",h.subscribe(null,()->{})==null);clients.forEach(RealtimeEvents.Client::close);
   var disconnected=new AtomicBoolean();var slow=h.subscribe(null,()->disconnected.set(true));
   for(int i=0;i<40;i++)h.publish("TEST","",Map.of());
   long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);while(!disconnected.get()&&System.nanoTime()<end)Thread.sleep(5);
   check("slow reader disconnected",disconnected.get());
   check("client queue bounded",slow.queue.size()<=32);
   var huge=h.publish("TEST","",Map.of("large","x".repeat(300000)));check("oversized frame replaced",huge.type().equals("RESYNC_REQUIRED"));
   check("ring bytes bounded",((Number)h.health().get("ringBytes")).intValue()<=2097152);
   var safe=DashboardState.pairing(Map.of("requests",List.of(Map.of("id","r","code","123456","privateKey","SECRET","state","PENDING")),"trusted",Map.of("device","fingerprint")));
   check("pairing secret redaction",!Wire.json(safe).contains("123456")&&!Wire.json(safe).contains("SECRET")&&!Wire.json(safe).contains("fingerprint"));
   for(int i=0;i<100;i++)h.publish("BYTES","",Map.of("body","x".repeat(50000)));
   check("ring byte cap evicts before count cap",((Number)h.health().get("ringBytes")).intValue()<=2097152&&((Number)h.health().get("ringEvents")).intValue()<100);
   var blocker=new CountDownLatch(1);var entered=new CountDownLatch(1);
   var blocked=h.subscribe(null,()->{entered.countDown();try{blocker.await(3,TimeUnit.SECONDS);}catch(InterruptedException e){Thread.currentThread().interrupt();}});
   long begin=System.nanoTime();for(int i=0;i<40;i++)h.publish("TEST","",Map.of());
   check("disconnect never blocks producer",TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-begin)<1000);
   check("slow socket closes off producer thread",entered.await(2,TimeUnit.SECONDS));blocker.countDown();
   var pool=Executors.newFixedThreadPool(4);for(int n=0;n<4;n++)pool.submit(()->{for(int i=0;i<100;i++)h.publish("TEST","",Map.of());});pool.shutdown();check("concurrent producers complete",pool.awaitTermination(5,TimeUnit.SECONDS));
  }
   var history=new ArrayList<Map<String,Object>>();
   for(int i=0;i<12;i++)history.add(Map.of("id","old-"+i,"state","COMPLETED","running",false,"createdAt",(long)i));
   for(String state:List.of("WAITING","RECOVERY","PAUSED","QUEUED")){
    var candidates=new ArrayList<>(history);candidates.add(Map.of("id","current","state",state,"running",false,"createdAt",100L));
    var visible=DashboardState.visibleJobs(candidates);
    check("snapshot retains "+state+" beyond eight old completions",visible.size()==8&&visible.getFirst().get("id").equals("current"));
   }
   var completed=new ArrayList<>(history);completed.add(Map.of("id","new-completion","state","COMPLETED","running",false,"createdAt",100L));
   check("snapshot retains newest completion",DashboardState.visibleJobs(completed).getFirst().get("id").equals("new-completion"));
   completed.add(Map.of("id","active","state","DOWNLOADING","running",true,"createdAt",1L));
   check("running transfer remains first",DashboardState.visibleJobs(completed).getFirst().get("id").equals("active"));
   for(int total:List.of(8,9,20))for(String state:List.of("WAITING","RECOVERY")){
    var candidates=new ArrayList<Map<String,Object>>();
    for(int i=0;i<total-1;i++)candidates.add(Map.of("id","done-"+i,"state","COMPLETED","running",false,"createdAt",(long)i));
    candidates.add(Map.of("id","important","state",state,"running",false,"createdAt",0L));
    var retained=DashboardState.visibleJobs(candidates);
    check("important "+state+" retained at "+total+" jobs",retained.size()==Math.min(total,8)&&retained.getFirst().get("id").equals("important"));
   }
  System.out.println("RealtimeEventsTest: "+checks+" assertions passed");
 }
}
