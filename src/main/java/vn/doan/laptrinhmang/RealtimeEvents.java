package vn.doan.laptrinhmang;
import com.sun.net.httpserver.HttpExchange;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
/** Bounded, volatile APPLICATION observations, never a packet capture or authorization channel. */
final class RealtimeEvents implements AutoCloseable {
 static final int CLIENTS=8,QUEUE=32,RING=512,MAX_BYTES=2*1024*1024,FRAME_BYTES=256*1024;
 record Event(String id,String type,String json,int bytes){String wire(){return (id.isEmpty()?"":"id: "+id+"\n")+"event: "+type+"\ndata: "+json+"\n\n";}}
 volatile java.util.function.Consumer<Map<String,Object>> recorder=ignored->{};
 final String epoch=UUID.randomUUID().toString();private long sequence;private int bytes;private String device="";
 private final Deque<Event> ring=new ArrayDeque<>();private final Set<Client> clients=new HashSet<>();
 private final Semaphore slots=new Semaphore(CLIENTS);private final ExecutorService closers=Executors.newVirtualThreadPerTaskExecutor();
 private final LinkedHashSet<String> failedSources=new LinkedHashSet<>();private volatile boolean closed;
 private final AtomicLong slow=new AtomicLong(),delivered=new AtomicLong(),oversized=new AtomicLong();
 void identity(String id){device=id;}
 synchronized Event publish(String type,String job,Map<String,?> payload){
  if(closed)return null;
  String id=epoch+":"+(++sequence);
  var record=new LinkedHashMap<String,Object>();record.put("version",1);record.put("id",id);record.put("epoch",epoch);record.put("timestamp",System.currentTimeMillis());record.put("type",type);record.put("deviceId",device);record.put("jobId",job==null?"":job);record.put("payload",payload);
  String json=Wire.json(record);int size=json.getBytes(StandardCharsets.UTF_8).length;
  if(size>FRAME_BYTES){oversized.incrementAndGet();return publish("RESYNC_REQUIRED","",Map.of("reason","FRAME_LIMIT"));}
  try{recorder.accept(record);}catch(RuntimeException ignored){/* Recording never breaks transfer/SSE. */}
  var event=new Event(id,type,json,size);ring.addLast(event);bytes+=size;
  while(ring.size()>RING||bytes>MAX_BYTES)bytes-=ring.removeFirst().bytes;
  for(Client c:List.copyOf(clients))if(!c.closing.get()&&!c.queue.offer(event)){slow.incrementAndGet();c.closeAsync();}
  return event;
 }
 synchronized void observed(String kind,String peer,String job,int chunk,String reason){
  if(kind.equals("CANCELLED")||kind.equals("NO_ELIGIBLE_SOURCE"))return;
  var data=new LinkedHashMap<String,Object>();data.put("source",peer);data.put("target",device);data.put("chunk",chunk);data.put("observation","application; not a TCP/UDP packet");
  String type=switch(kind){case "REQUEST"->"CHUNK_REQUESTED";case "VALID"->"CHUNK_VERIFIED";case "INVALID"->"CHUNK_REJECTED";default->"SOURCE_UNAVAILABLE";};
  if(kind.equals("REQUEST")){publish("SOURCE_SELECTED",job,data);var decision=new LinkedHashMap<>(data);decision.put("selectionReason",reason==null?"":reason.substring(0,Math.min(512,reason.length())));publish("SCHEDULING_DECISION",job,decision);}
  else if(kind.equals("VALID")){data.put("sha256Valid",true);if(failedSources.remove(peer))publish("SOURCE_RECOVERED",job,data);}
  else {failedSources.add(peer);while(failedSources.size()>128)failedSources.remove(failedSources.getFirst());data.put("reasonCategory",kind);}
  publish(type,job,data);
 }
 final class Client implements AutoCloseable {
  final ArrayBlockingQueue<Event> queue=new ArrayBlockingQueue<>(QUEUE);final Runnable disconnect;final AtomicBoolean closing=new AtomicBoolean();
  Client(Runnable disconnect){this.disconnect=disconnect;}
  Event next(long millis)throws InterruptedException{return queue.poll(millis,TimeUnit.MILLISECONDS);}
  void closeAsync(){if(closing.compareAndSet(false,true))closers.submit(this::finish);}
  private void finish(){try{disconnect.run();}finally{synchronized(RealtimeEvents.this){clients.remove(this);}slots.release();}}
  public void close(){if(closing.compareAndSet(false,true))finish();}
 }
 synchronized Client subscribe(String last,Runnable disconnect){
  if(closed||!slots.tryAcquire())return null;
  var c=new Client(disconnect);clients.add(c);boolean replay=false;
  if(last!=null&&last.startsWith(epoch+":")){
   boolean found=false;var pending=new ArrayList<Event>();
   for(Event e:ring){if(found)pending.add(e);if(e.id.equals(last))found=true;}
   if(found&&pending.size()<QUEUE){pending.forEach(c.queue::offer);replay=true;}
  }
  c.queue.offer(new Event("","RESYNC",Wire.json(Map.of("replayed",replay)),0));return c;
 }
 Map<String,Object> health(){synchronized(this){return Map.of("epoch",epoch,"clients",clients.size(),"maxClients",CLIENTS,"queuedLimit",QUEUE,"ringEvents",ring.size(),"ringBytes",bytes,"slowDisconnects",slow.get(),"oversizedFrames",oversized.get(),"delivered",delivered.get());}}
 void stream(HttpExchange exchange,java.util.function.Supplier<Map<String,Object>> snapshot)throws IOException{
  Client c=subscribe(exchange.getRequestHeaders().getFirst("Last-Event-ID"),exchange::close);
  if(c==null){exchange.sendResponseHeaders(503,-1);return;}
  exchange.getResponseHeaders().set("Content-Type","text/event-stream; charset=utf-8");exchange.getResponseHeaders().set("Cache-Control","no-store");exchange.getResponseHeaders().set("X-Content-Type-Options","nosniff");exchange.getResponseHeaders().set("X-Accel-Buffering","no");
  exchange.sendResponseHeaders(200,0);
  try(c;var output=exchange.getResponseBody()){
   output.write("retry: 2000\n\n".getBytes(StandardCharsets.UTF_8));output.flush();
   while(!c.closing.get()&&!closed){
    Event event=c.next(5000);
    if(event==null)output.write((": heartbeat "+System.currentTimeMillis()+"\n\n").getBytes(StandardCharsets.UTF_8));
    else if(event.type.equals("RESYNC")){publish("SNAPSHOT","",snapshot.get());continue;}
    else{output.write(event.wire().getBytes(StandardCharsets.UTF_8));delivered.incrementAndGet();}
    output.flush();
   }
  }catch(InterruptedException e){Thread.currentThread().interrupt();}
 }
 public void close(){List<Client> copy;synchronized(this){closed=true;copy=List.copyOf(clients);ring.clear();bytes=0;}for(Client c:copy)c.closeAsync();closers.shutdown();}
}
