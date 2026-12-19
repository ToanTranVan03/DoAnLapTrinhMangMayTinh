package vn.doan.laptrinhmang;
import java.nio.file.*;import java.sql.*;import java.util.*;import java.util.concurrent.*;
public final class QueueStoreTest {
 static int n;static void ok(boolean b,String s){n++;if(!b)throw new AssertionError(s);System.out.println("PASS CK04 "+s);}
 interface Run {void run() throws Exception;}
 static void reject(Run r,String s)throws Exception{boolean b=false;try{r.run();}catch(Exception e){b=true;}ok(b,s);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory(Path.of("target"),"ck04-unit-").toAbsolutePath();var tasks=Executors.newVirtualThreadPerTaskExecutor();
  try{
   Files.createDirectories(root.resolve("downloads"));Files.createDirectories(root.resolve("transfers"));Path source=root.resolve("Ảnh ' OR 1=1 --.txt");Files.writeString(source,"CK04 test");
   var m=Manifest.create(source);var j=new DownloadJob(m,root.resolve("transfers"),root.resolve("downloads"),List.of(),tasks);var jobs=new ConcurrentHashMap<String,DownloadJob>();jobs.put(m.id(),j);
   var db=new TransferStore(root);ok(Files.isRegularFile(db.file),"first creation");ok(db.health().get("schemaVersion").equals(4),"schema version");ok(db.health().get("integrity").equals("ok"),"integrity");ok(db.health().get("sqliteVersion").toString().startsWith("3.55."),"JDBC native SQLite version");
   db.importJob(j,"PAUSED");db.importJob(j,"PAUSED");ok(db.queue().size()==1,"idempotent import");ok(((Number)j.json().get("startedAt")).longValue()==0,"queued file has no invented start timestamp");db.snapshot(j.json(),"PAUSED");
   ok(((Number)db.history(Map.of()).get("total")).intValue()==1,"history persisted");
   ok(((Number)db.history(Map.of("name","' OR 1=1 --")).get("total")).intValue()==1,"prepared literal search");
   ok(((Number)db.history(Map.of("name","%")).get("total")).intValue()==0,"escaped LIKE");
   ok(((Number)db.history(Map.of("name","ảnh")).get("total")).intValue()==1,"Unicode case-insensitive search");
   ok(((Number)db.history(Map.of("state","COMPLETED")).get("total")).intValue()==0,"state filter");
   ok(((Number)db.history(Map.of("from",Long.toString(System.currentTimeMillis()+10000))).get("total")).intValue()==0,"date filter");
   reject(()->db.history(Map.of("page","0")),"page bounds");reject(()->db.history(Map.of("limit","101")),"page size bounds");
   db.configure(m.id(),0,-10,64,2);var row=db.queue().getFirst();ok(((Number)row.get("priority")).intValue()==0,"priority saved");ok(((Number)row.get("workers")).intValue()==2,"workers distinct from files");
   reject(()->db.configure(m.id(),3,0,0,4),"priority bounds");reject(()->db.configure(m.id(),1,0,0,5),"worker bounds");reject(()->db.configure(m.id(),1,0,-1,4),"rate bounds");
   var queue=new TransferQueue(db,jobs);ok(((Number)queue.snapshot().get("maxConcurrent")).intValue()==2,"default two files");queue.concurrency(4);queue.close();
   queue=new TransferQueue(new TransferStore(root),jobs);ok(((Number)queue.snapshot().get("maxConcurrent")).intValue()==4,"concurrency durable");final var q=queue;
   reject(()->q.concurrency(0),"lower concurrency bound");reject(()->q.concurrency(5),"upper concurrency bound");
   queue.act(m.id(),"resume",Map.of());queue.act(m.id(),"pause",Map.of());queue.close();queue=new TransferQueue(new TransferStore(root),jobs);
   ok(((Map<?,?>)((List<?>)queue.snapshot().get("items")).getFirst()).get("state").equals("PAUSED"),"pause durable");
   queue.act(m.id(),"cancel",Map.of());queue.close();queue=new TransferQueue(new TransferStore(root),jobs);
   ok(((Map<?,?>)((List<?>)queue.snapshot().get("items")).getFirst()).get("state").equals("CANCELLED"),"cancel durable");
   final var q2=queue;reject(()->q2.act(m.id(),"resume",Map.of()),"cancel cannot resume");queue.close();
   reject(()->j.chooseOutput("../escape",false),"traversal denied");reject(()->j.chooseOutput("C:\\escape",false),"absolute path denied");reject(()->j.chooseOutput("CON.txt",false),"reserved Windows name");
   reject(()->j.chooseOutput("bad. ",false),"trailing dot/space");reject(()->j.chooseOutput("a".repeat(201),false),"name length bounded");
   Path personal=root.resolve("downloads/Trùng.txt");Files.writeString(personal,"personal");reject(()->j.chooseOutput("Trùng.txt",false),"overwrite needs confirmation");ok(Files.readString(personal).equals("personal"),"personal bytes preserved");
   j.chooseOutput("Bản mới tiếng Việt.txt",false);var restored=new DownloadJob(m,root.resolve("transfers"),root.resolve("downloads"),List.of(),tasks);ok(restored.output.getFileName().toString().equals("Bản mới tiếng Việt.txt"),"Unicode destination persists");
   db.hideHistory(m.id());ok(((Number)db.history(Map.of()).get("total")).intValue()==0,"history hidden");ok(Files.isRegularFile(source)&&Files.isRegularFile(personal),"history deletion preserves files");
   try(var c=DriverManager.getConnection("jdbc:sqlite:"+db.file);var st=c.createStatement()){
    st.execute("BEGIN IMMEDIATE");var pending=tasks.submit(()->{db.setPreference("busy","ok");return true;});Thread.sleep(250);ok(!pending.isDone(),"external writer lock");st.execute("COMMIT");ok(pending.get(6,TimeUnit.SECONDS),"busy recovers");
    st.execute("BEGIN IMMEDIATE");var blocked=tasks.submit(()->{try{db.setPreference("busy","bad");return false;}catch(java.io.IOException e){return true;}});ok(blocked.get(6,TimeUnit.SECONDS),"busy bounded failure");st.execute("COMMIT");
   }
   ok(db.preference("busy","").equals("ok"),"rollback preserved old value");db.setPreference("busy","recovered");ok(db.preference("busy","").equals("recovered"),"database recovers without deletion");
   Path empty=root.resolve("empty-atomic.bin");Files.write(empty,new byte[0]);var em=Manifest.create(empty);
   var ej=new DownloadJob(em,root.resolve("transfers"),root.resolve("downloads"),List.of(),tasks);jobs.put(em.id(),ej);db.importJob(ej,"PAUSED");
   var atomicQueue=new TransferQueue(db,jobs);atomicQueue.act(em.id(),"resume",Map.of());ej.start();
   long deadline=System.nanoTime()+3_000_000_000L;while((ej.isRunning()||!ej.isCompleted())&&System.nanoTime()<deadline)Thread.sleep(10);
   ok(ej.isCompleted()&&!ej.isRunning(),"empty transfer finished before snapshot tick");
   atomicQueue.act(em.id(),"clear",Map.of());
   var finalRow=(Map<?,?>)((List<?>)db.history(Map.of("name","empty-atomic")).get("items")).getFirst();
   ok(finalRow.get("state").equals("COMPLETED"),"clear atomically preserves final history state");
   ok(finalRow.get("sha256Valid").equals(true)&&((Number)finalRow.get("startedAt")).longValue()>0,"clear preserves verification and actual start");
   ok(db.queue().stream().noneMatch(x->x.get("id").equals(em.id())),"final history committed with queue removal");atomicQueue.close();
   try(var c=DriverManager.getConnection("jdbc:sqlite:"+db.file);var st=c.createStatement()){st.execute("ALTER TABLE transfers DROP COLUMN started_at");st.execute("DROP TABLE node_metadata");st.execute("DROP INDEX transfer_history_filter");st.execute("PRAGMA user_version=1");}
   var migrated=new TransferStore(root);ok(migrated.known(m.id()),"migration retains rows");ok(migrated.health().get("schemaVersion").equals(4),"v1 migration");
   try(var c=DriverManager.getConnection("jdbc:sqlite:"+db.file);var st=c.createStatement()){st.execute("PRAGMA user_version=99");}
   reject(()->new TransferStore(root),"future version rejected");ok(Files.size(db.file)>0,"future database retained");
   System.out.println("CK04 STORE TESTS PASSED ("+n+" assertions)");
  }finally{tasks.shutdownNow();tasks.awaitTermination(10,TimeUnit.SECONDS);try(var f=Files.walk(root)){for(Path x:f.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(x);}}
 }
}
