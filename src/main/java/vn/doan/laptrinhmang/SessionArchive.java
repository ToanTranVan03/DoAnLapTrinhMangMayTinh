package vn.doan.laptrinhmang;

import java.nio.file.*;
import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/** Opt-in, bounded observation archive. Never used to authorize or reconstruct downloads. */
final class SessionArchive implements AutoCloseable {
 static final int MAX_EVENTS=20000, MAX_FRAME=65536, MAX_SESSIONS=24;
 static final long MAX_BYTES=32L*1024*1024;
 final Path file;
 private final String url;
 private Connection database;
 private final AtomicLong commits=new AtomicLong();
 private final ThreadPoolExecutor writer;
 private final AtomicLong dropped=new AtomicLong();
 private final Map<String,String> aliases=new LinkedHashMap<>();
 private volatile String active="",job="",error="";
 private volatile boolean closed;
 private final Map<String,Map<String,Object>> deviceObservations=new LinkedHashMap<>();
 private long lastTime, logicalTime, lastSnapshot; private int events;
 SessionArchive(Path root)throws java.io.IOException {
  file=root.resolve("session-replay.db");
  if(Files.isSymbolicLink(file))throw new java.io.IOException("Replay database must not be a link");
  url="jdbc:sqlite:"+file.toAbsolutePath();
  writer=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(256),Thread.ofPlatform().daemon().name("session-recorder").factory(),new ThreadPoolExecutor.AbortPolicy()){
   @Override protected void terminated(){closeDatabase();}
  };
  try{
   database=DriverManager.getConnection(url);
   try(var setup=database.createStatement()){setup.execute("PRAGMA foreign_keys=ON");setup.execute("PRAGMA busy_timeout=1500");setup.execute("PRAGMA synchronous=FULL");}
   try(var c=open();var st=c.createStatement()){
   st.execute("PRAGMA journal_mode=DELETE");st.execute("PRAGMA max_page_count=12288");
   st.execute("CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,job TEXT NOT NULL,started INTEGER NOT NULL,ended INTEGER NOT NULL DEFAULT 0,state TEXT NOT NULL,bytes INTEGER NOT NULL DEFAULT 0,gaps INTEGER NOT NULL DEFAULT 0)");
   st.execute("CREATE TABLE IF NOT EXISTS frames(session TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,seq INTEGER NOT NULL,id TEXT NOT NULL,time INTEGER NOT NULL,type TEXT NOT NULL,json TEXT NOT NULL,PRIMARY KEY(session,seq),UNIQUE(session,id))");
   st.execute("CREATE TABLE IF NOT EXISTS replay_sources(session TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,endpoint_key TEXT NOT NULL,device TEXT NOT NULL DEFAULT '',instance TEXT NOT NULL DEFAULT '',alias TEXT NOT NULL,observed INTEGER NOT NULL,PRIMARY KEY(session,endpoint_key,device),UNIQUE(session,alias))");
   st.execute("CREATE INDEX IF NOT EXISTS replay_time ON frames(session,time,seq)");
   try(var rs=st.executeQuery("SELECT id,job FROM sessions WHERE state='RECORDING' ORDER BY started DESC LIMIT 1")){if(rs.next()){active=rs.getString(1);job=rs.getString(2);}}
   if(!active.isEmpty()){
    // A crash cannot prove which in-flight events were durable: mark an explicit gap.
    try(var ps=c.prepareStatement("UPDATE sessions SET gaps=gaps+1 WHERE id=?")){ps.setString(1,active);ps.executeUpdate();}
    try(var ps=c.prepareStatement("SELECT COALESCE(MAX(seq),0),COALESCE(MAX(time),0) FROM frames WHERE session=?")){ps.setString(1,active);try(var rs=ps.executeQuery()){events=rs.getInt(1);logicalTime=rs.getLong(2);}}
    append("restart:"+UUID.randomUUID(),"RECORDING_RESTART",Map.of("gap",true,"reason","Receiver restarted; in-flight events may be missing"),System.currentTimeMillis());
   }
  }}catch(Exception ex){writer.shutdownNow();closeDatabase();throw new java.io.IOException("Cannot open replay archive; data retained",ex);}
 }
 /** A lease never owns the connection; constructor and the single writer are its only callers. */
 private final class Lease implements AutoCloseable {
  Statement createStatement()throws SQLException{return database.createStatement();}
  PreparedStatement prepareStatement(String sql)throws SQLException{return database.prepareStatement(sql);}
  void setAutoCommit(boolean value)throws SQLException{database.setAutoCommit(value);}
  void commit()throws SQLException{database.commit();database.setAutoCommit(true);commits.incrementAndGet();}
  public void close()throws SQLException{
   if(!database.getAutoCommit()){try{database.rollback();}finally{database.setAutoCommit(true);}}
  }
 }
 private Lease open(){return new Lease();}
 private synchronized void closeDatabase(){if(database!=null)try{database.close();}catch(SQLException ignored){/* Preserve the archive; never delete on close errors. */}}
 private <T>T task(Callable<T> action)throws Exception{
  try{return writer.submit(action).get(5,TimeUnit.SECONDS);}catch(ExecutionException ex){throw new IllegalStateException("Replay operation failed; archive retained",ex.getCause());}
 }
 synchronized void observe(Map<String,Object> e){
  if(closed||active.isEmpty()||e==null)return;
  try{writer.execute(()->{try{record(e);}catch(Exception ex){error="ARCHIVE_WRITE_FAILED";dropped.incrementAndGet();}});}catch(RejectedExecutionException ex){dropped.incrementAndGet();}
 }
 String selectedJob(){return active.isEmpty()?"":job;}
 /** Capture an actual selected-job DTO at opt-in/stop, independent of dashboard sampling. */
 void snapshot(Map<String,Object> state)throws Exception{task(()->{
  try{record(Map.of("id","snapshot:"+UUID.randomUUID(),"type","SNAPSHOT","timestamp",System.currentTimeMillis(),"payload",state),true);}
  catch(Exception ex){error="ARCHIVE_WRITE_FAILED";dropped.incrementAndGet();throw ex;}
  return null;
 });}
 private void record(Map<String,Object> raw)throws Exception{record(raw,false);}
 @SuppressWarnings("unchecked") private void record(Map<String,Object> raw,boolean forceSnapshot)throws Exception{
  if(active.isEmpty())return;
  long lost=dropped.getAndSet(0);
  if(lost>0){try(var c=open();var p=c.prepareStatement("UPDATE sessions SET gaps=gaps+? WHERE id=?")){p.setLong(1,lost);p.setString(2,active);p.executeUpdate();}append("gap:"+UUID.randomUUID(),"RECORDING_GAP",Map.of("missingAtLeast",lost),System.currentTimeMillis());}
  String type=Objects.toString(raw.get("type"),"");
  String id=Objects.toString(raw.get("jobId"),"");Map<String,Object> payload=(Map<String,Object>)raw.getOrDefault("payload",Map.of());
  long now=((Number)raw.getOrDefault("timestamp",System.currentTimeMillis())).longValue();
  if(type.equals("SNAPSHOT")){
   if(!forceSnapshot && now-lastSnapshot<1000)return;
   for(var device:DashboardState.maps(payload.get("devices"))){String endpoint=Objects.toString(device.get("endpoint"),"");if(!endpoint.isEmpty()&&deviceObservations.size()<64){var next=DashboardState.pick(device,"deviceId","instanceId","status");if(!Objects.equals(deviceObservations.get(endpoint),next))aliases.keySet().removeIf(k->k.startsWith(endpoint+"|"));deviceObservations.put(endpoint,next);}}
   List<?> jobs=(List<?>)payload.getOrDefault("jobs",List.of());
   Object found=jobs.stream().filter(x->x instanceof Map<?,?> m&&job.equals(m.get("id"))).findFirst().orElse(null);
   if(!(found instanceof Map<?,?> m))return;
   lastSnapshot=now; // A dashboard snapshot missing the selected job must not consume its sampling slot.
   var clean=cleanJob(m);append(Objects.toString(raw.get("id")),"SNAPSHOT",Map.of("jobs",List.of(clean),"peers",aliases.values().stream().distinct().toList(),"name","Receiver R","sources",List.of(),"devices",List.of(),"pairing",Map.of(),"transport",Map.of(),"sourceIdentity",sourceIdentities(),"deviceId",Objects.toString(payload.get("deviceId"),""),"instanceId",Objects.toString(payload.get("instanceId"),"")),now);return;
  }
  if(!job.equals(id))return;
  if(!Set.of("SOURCE_SELECTED","SCHEDULING_DECISION","CHUNK_REQUESTED","CHUNK_RECEIVED","CHUNK_VERIFIED","CHUNK_REJECTED","SOURCE_UNAVAILABLE","SOURCE_RECOVERED","TRANSFER_STATE","CHECKPOINT_RESTORED","HASH_STARTED","HASH_VERIFIED","PIPELINE_PHASE","RECORDING_GAP","RETRY","FAILOVER_ATTEMPT","CHUNK_RESTORED","RECOVERY","SHA256_VERIFIED","COMPLETED").contains(type))return;
  var clean=new LinkedHashMap<String,Object>();
  for(String k:List.of("chunk","bytes","sha256Valid","state","phase","restoredChunks","completedChunks","totalChunks","chunks","count","received","outputVerified","total","size","valid")){Object v=payload.get(k);if(v instanceof Number||v instanceof Boolean||v instanceof String&&((String)v).matches("[A-Z_]{1,40}"))clean.put(k,v);}
  if(payload.get("source") instanceof String source)clean.put("source",alias(source));
  if(payload.get("selectionReason") instanceof String reason){
   // Preserve numeric decision evidence, never arbitrary peer/error text.
   String safe=reason.replaceAll("https?://[^ ,;]+","[source]").replaceAll("[^a-zA-Z0-9 .,:;=_+%()/-]","");
   clean.put("selectionReason",safe.substring(0,Math.min(256,safe.length())));
  }
  append(Objects.toString(raw.get("id")),type,clean,now);
 }
 private String alias(String source){
  String device=Objects.toString(deviceObservations.getOrDefault(source,Map.of()).get("deviceId"),"");
  String instance=Objects.toString(deviceObservations.getOrDefault(source,Map.of()).get("instanceId"),"");
  String cache=source+"|"+device;
  if(aliases.containsKey(cache))return aliases.get(cache);
  if(aliases.size()>=64)return "source-other";
  // Endpoint digest is a logical route key, NOT proof of physical/cryptographic identity.
  String key=Manifest.hash((active+"|"+source).getBytes(java.nio.charset.StandardCharsets.UTF_8));
  try(var c=open()){
   String found=null,priorDevice="";
   try(var p=c.prepareStatement("SELECT alias,device FROM replay_sources WHERE session=? AND endpoint_key=? AND (device=? OR device='') ORDER BY CASE WHEN device=? THEN 0 ELSE 1 END LIMIT 1")){
    p.setString(1,active);p.setString(2,key);p.setString(3,device);p.setString(4,device);
    try(var rs=p.executeQuery()){if(rs.next()){found=rs.getString(1);priorDevice=rs.getString(2);}}
   }
   if(found==null&&device.isEmpty())try(var p=c.prepareStatement("SELECT alias,device FROM replay_sources WHERE session=? AND endpoint_key=? ORDER BY observed DESC LIMIT 1")){p.setString(1,active);p.setString(2,key);try(var rs=p.executeQuery()){if(rs.next()){found=rs.getString(1);priorDevice=rs.getString(2);}}}
   if(found==null){
    int count;try(var p=c.prepareStatement("SELECT COUNT(*) FROM replay_sources WHERE session=?")){p.setString(1,active);try(var rs=p.executeQuery()){count=rs.getInt(1);}}
    found="source-"+(count+1);
    try(var p=c.prepareStatement("INSERT INTO replay_sources(session,endpoint_key,device,instance,alias,observed) VALUES(?,?,?,?,?,?)")){p.setString(1,active);p.setString(2,key);p.setString(3,device);p.setString(4,instance);p.setString(5,found);p.setLong(6,System.currentTimeMillis());p.executeUpdate();}
   }else if(!device.isEmpty())try(var p=c.prepareStatement("UPDATE replay_sources SET device=?,instance=?,observed=? WHERE session=? AND endpoint_key=? AND device=?")){p.setString(1,device);p.setString(2,instance);p.setLong(3,System.currentTimeMillis());p.setString(4,active);p.setString(5,key);p.setString(6,priorDevice);p.executeUpdate();}
   aliases.put(cache,found);return found;
  }catch(SQLException failure){throw new IllegalStateException("Replay source mapping unavailable",failure);}
 }
 private List<Map<String,Object>> sourceIdentities(){
  var rows=new ArrayList<Map<String,Object>>();
  try(var c=open();var p=c.prepareStatement("SELECT alias,device,instance FROM replay_sources WHERE session=?")){p.setString(1,active);try(var rs=p.executeQuery()){while(rs.next())rows.add(Map.of("alias",rs.getString(1),"deviceId",rs.getString(2),"instanceId",rs.getString(3),"identityEvidence",rs.getString(2).isEmpty()?"logical endpoint continuity; physical device unknown":"UDP observation; not authorization proof"));}}
  catch(SQLException ex){error="SOURCE_METADATA_UNAVAILABLE";}
  return rows;
 }
 private Map<String,Object> cleanJob(Map<?,?> m){
  var out=new LinkedHashMap<String,Object>();out.put("id",job);out.put("name","Recorded transfer");
  for(String k:List.of("state","size","chunks","completedChunks","received","retryRequests","failoverAttempts","activeMillis","averageBytesPerSecond","scheduler"))if(m.containsKey(k))out.put(k,m.get(k));
  Map<?,?> perf=m.get("performance") instanceof Map<?,?> v?v:Map.of();
  var sourceRows=new ArrayList<Map<String,Object>>();
  for(var row:DashboardState.maps(perf.get("sources"))){var safe=DashboardState.pick(row,"state","validChunks","validBytes","ewmaBytesPerSecond","responseMs","activeTasks","score","adaptiveScore");safe.put("peer",alias(Objects.toString(row.get("peer"),"unknown")));sourceRows.add(safe);}
  out.put("performance",Map.of("sources",sourceRows));
  var cumulative=new LinkedHashMap<String,Object>();
  if(m.get("sources") instanceof Map<?,?> counts)for(var row:counts.entrySet())if(row.getValue() instanceof Number) cumulative.put(alias(row.getKey().toString()),row.getValue());
  out.put("sourceChunks",cumulative);

  out.put("pipeline",DashboardState.pick(m.get("pipeline") instanceof Map<?,?> v?v:Map.of(),"phase","outputVerified"));
  out.put("chunkBins",DashboardState.maps(m.get("chunkBins")).stream().limit(256).map(b->DashboardState.pick(b,"from","to","total","verified","active","failed","restored")).toList());
  // Snapshot fields above are existing bounded DashboardState DTOs, not paths or credentials.
  return out;
 }
 private void append(String id,String type,Map<String,?> payload,long timestamp)throws Exception{
  if(active.isEmpty())return;
  long time=lastTime==0?logicalTime:logicalTime+Math.max(0,Math.min(86400000,timestamp-lastTime));lastTime=timestamp;logicalTime=time;
  var frame=new LinkedHashMap<String,Object>();frame.put("version",1);frame.put("id",id);frame.put("timestamp",timestamp);frame.put("type",type);frame.put("jobId",job);frame.put("payload",payload);
  String json=Wire.json(frame);int size=json.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;
  try(var c=open()){
   long bytes;try(var st=c.createStatement();var rs=st.executeQuery("SELECT COALESCE(SUM(bytes),0) FROM sessions")){bytes=rs.getLong(1);}
   if(size>MAX_FRAME||events>=MAX_EVENTS||bytes+size>MAX_BYTES){try(var p=c.prepareStatement("UPDATE sessions SET state='LIMIT_REACHED',ended=?,gaps=gaps+1 WHERE id=?")){p.setLong(1,timestamp);p.setString(2,active);p.executeUpdate();}active="";return;}
   c.setAutoCommit(false);
   try(var p=c.prepareStatement("INSERT OR IGNORE INTO frames VALUES(?,?,?,?,?,?)")){p.setString(1,active);p.setInt(2,events+1);p.setString(3,id);p.setLong(4,time);p.setString(5,type);p.setString(6,json);if(p.executeUpdate()>0){events++;try(var u=c.prepareStatement("UPDATE sessions SET bytes=bytes+? WHERE id=?")){u.setInt(1,size);u.setString(2,active);u.executeUpdate();}}}
   c.commit();
  }
 }
 Map<String,Object> start(String requested)throws Exception{return task(()->{
  if(!active.isEmpty())throw new IllegalArgumentException("A recording is already active");
  if(!requested.matches("[A-Za-z0-9_-]{1,128}"))throw new IllegalArgumentException("Invalid transfer ID");
  prune();active=UUID.randomUUID().toString();job=requested;events=0;logicalTime=lastTime=lastSnapshot=0;aliases.clear();deviceObservations.clear();
  try(var c=open();var p=c.prepareStatement("INSERT INTO sessions(id,job,started,state) VALUES(?,?,?,'RECORDING')")){p.setString(1,active);p.setString(2,job);p.setLong(3,System.currentTimeMillis());p.executeUpdate();}
  append("start:"+UUID.randomUUID(),"RECORDING_STARTED",Map.of("partial",true,"reason","Only observations after opt-in are recorded"),System.currentTimeMillis());return Map.of("id",active);
 });}
 Map<String,Object> stop()throws Exception{return task(()->{if(!active.isEmpty()){append("stop:"+UUID.randomUUID(),"RECORDING_STOPPED",Map.of(),System.currentTimeMillis());try(var c=open();var p=c.prepareStatement("UPDATE sessions SET state='STOPPED',ended=? WHERE id=?")){p.setLong(1,System.currentTimeMillis());p.setString(2,active);p.executeUpdate();}active="";}return Map.of("ok",true);});}
 private void prune()throws Exception{try(var c=open();var st=c.createStatement()){
  st.executeUpdate("DELETE FROM sessions WHERE state<>'RECORDING' AND (started<"+(System.currentTimeMillis()-30L*86400000)+" OR id IN (SELECT id FROM sessions WHERE state<>'RECORDING' ORDER BY started DESC LIMIT -1 OFFSET 23))");
  st.execute("PRAGMA incremental_vacuum");
 }}
 Map<String,Object> list()throws Exception{return task(()->{var rows=new ArrayList<Object>();try(var c=open();var st=c.createStatement();var rs=st.executeQuery("SELECT s.*,COALESCE(MAX(f.time),0) duration,COUNT(f.seq) frames FROM sessions s LEFT JOIN frames f ON f.session=s.id GROUP BY s.id ORDER BY started DESC LIMIT 24")){while(rs.next())rows.add(Map.of("id",rs.getString("id"),"jobId",rs.getString("job"),"started",rs.getLong("started"),"state",rs.getString("state"),"bytes",rs.getLong("bytes"),"gaps",rs.getLong("gaps"),"duration",rs.getLong("duration"),"frames",rs.getLong("frames")));}return Map.of("sessions",rows,"active",active,"error",error,"queued",writer.getQueue().size(),"droppedPending",dropped.get(),"storage",Map.of("connectionOpens",1,"frameCommits",commits.get(),"commitPolicy","one transaction per frame; synchronous FULL"),"limits",Map.of("bytes",MAX_BYTES,"framesPerSession",MAX_EVENTS,"sessions",MAX_SESSIONS,"days",30));});}
 // Each wrapper (seq, time, event, punctuation) fits in 128 bytes, even for long timestamps.
 static final long MAX_RESPONSE=MAX_BYTES+128L*MAX_EVENTS+256;
 static final class ReadFailure extends Exception {
  final int status;
  ReadFailure(int status,String detail){super(detail);this.status=status;}
 }

 Map<String,Object> frames(String id)throws Exception{return frames(id,-1,0);}
 // Pages pin the high-water mark on first read. Recording can append between calls.
 Map<String,Object> frames(String id,int after,int through)throws Exception{
  boolean paged=after>=0;
  if(after>MAX_EVENTS||through<0||through>MAX_EVENTS||after>through)
   throw new ReadFailure(400,"Mốc phát lại không hợp lệ.");
  try{return task(()->{
   try(var c=open()){
    int end;
    try(var meta=c.prepareStatement("SELECT s.bytes,COUNT(f.seq),COALESCE(MAX(f.seq),0) FROM sessions s LEFT JOIN frames f ON f.session=s.id WHERE s.id=? GROUP BY s.id")){
     meta.setString(1,id);
     try(var rs=meta.executeQuery()){
      if(!rs.next())throw new ReadFailure(404,"Không tìm thấy bản ghi.");
      long count=rs.getLong(2);
      if(rs.getLong(1)>MAX_BYTES||count>MAX_EVENTS)throw new ReadFailure(413,"Bản ghi vượt giới hạn 32 MiB hoặc 20.000 frame.");
      if(count!=rs.getLong(3)||through>count)throw new ReadFailure(409,"Bản ghi thiếu frame hoặc đã thay đổi.");
      end=through==0?(int)count:through;
     }
    }
    var rows=new ArrayList<Object>();
    int last=Math.max(after,0),bytes=0;
    boolean corrupt=false;
    try(var p=c.prepareStatement("SELECT seq,time,json,json_valid(json),length(CAST(json AS BLOB)) FROM frames WHERE session=? AND seq>? AND seq<=? ORDER BY seq LIMIT ?")){
     p.setString(1,id);p.setInt(2,last);p.setInt(3,end);p.setInt(4,paged?256:MAX_EVENTS);
     try(var rs=p.executeQuery()){
      while(rs.next()){
       int size=rs.getInt(5);
       if(size<0||size>MAX_FRAME||bytes+size>MAX_BYTES)throw new ReadFailure(413,"Dữ liệu phiên vượt giới hạn.");
       if(paged&&bytes+size>1024*1024)break;
       if(rs.getInt(1)!=last+1)throw new ReadFailure(409,"Thứ tự frame không hợp lệ.");
       last++;bytes+=size;
       if(rs.getInt(4)!=1){
        corrupt=true;rows.add(Map.of("seq",last,"time",rs.getLong(2),"corrupt",true));
       }else rows.add(Map.of("seq",last,"time",rs.getLong(2),"event",new Wire.RawJson(rs.getString(3))));
      }
     }
    }
    if(!paged)return Map.<String,Object>of("frames",rows,"corrupt",corrupt,"readOnly",true);
    return Map.<String,Object>of("frames",rows,"corrupt",corrupt,"readOnly",true,"through",end,"next",last);
   }
  });}catch(IllegalStateException ex){
   if(ex.getCause() instanceof ReadFailure failure)throw failure;
   throw ex;
  }
 }
 Map<String,Object> delete(String id)throws Exception{return task(()->{if(id.equals(active))throw new IllegalArgumentException("Stop recording before deletion");try(var c=open();var p=c.prepareStatement("DELETE FROM sessions WHERE id=?")){p.setString(1,id);p.executeUpdate();}return Map.of("ok",true);});}
 public void close(){closed=true;writer.shutdown();try{if(!writer.awaitTermination(5,TimeUnit.SECONDS))writer.shutdownNow();}catch(InterruptedException ex){Thread.currentThread().interrupt();}/* Keep RECORDING marker to make restart gaps explicit. */}
}
