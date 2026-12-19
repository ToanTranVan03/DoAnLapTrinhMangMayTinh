package vn.doan.laptrinhmang;
import java.nio.file.*;import java.sql.*;import java.util.*;
public class RecorderConnectionTest {
 static int n;static void ok(boolean v){if(!v)throw new AssertionError("recorder connection "+n);n++;}
 public static void main(String[]args)throws Exception{
  Path root=Files.createTempDirectory(Path.of("target"),"ck06-final-connection-");String id;
  try(var a=new SessionArchive(root)){
   id=(String)a.start("job").get("id");
   for(int i=0;i<30;i++)a.observe(Map.of("id","event-"+i,"type","CHUNK_VERIFIED","jobId","job","timestamp",System.currentTimeMillis(),"payload",Map.of("chunk",i,"sha256Valid",true)));
   var rows=(List<?>)a.frames(id).get("frames");ok(rows.size()==31);var storage=(Map<?,?>)a.list().get("storage");ok(storage.get("connectionOpens").equals(1));ok(((Number)storage.get("frameCommits")).longValue()>=31);
   var field=SessionArchive.class.getDeclaredField("database");field.setAccessible(true);Connection c=(Connection)field.get(a);ok(c.getAutoCommit());try(var st=c.createStatement();var rs=st.executeQuery("PRAGMA synchronous")){ok(rs.getInt(1)==2);}
   // Insert abort exercises rollback; recording must remain readable and later events commit.
   try(var st=c.createStatement()){st.execute("CREATE TRIGGER reject_frame BEFORE INSERT ON frames WHEN NEW.type='CHUNK_RECEIVED' BEGIN SELECT RAISE(ABORT,'controlled test failure'); END");}
   a.observe(Map.of("id","bad","type","CHUNK_RECEIVED","jobId","job","timestamp",System.currentTimeMillis(),"payload",Map.of("chunk",9)));
   a.list();ok(c.getAutoCommit());a.observe(Map.of("id","after-error","type","CHUNK_VERIFIED","jobId","job","timestamp",System.currentTimeMillis(),"payload",Map.of("chunk",31)));
   a.stop();ok(Wire.json(a.frames(id)).contains("after-error"));ok(Wire.json(a.frames(id)).contains("RECORDING_GAP"));ok(c.getAutoCommit());
  }
  Path moved=root.resolve("archive-closed.db");Files.move(root.resolve("session-replay.db"),moved);ok(Files.exists(moved));
  System.out.println("RECORDER CONNECTION TESTS PASSED ("+n+" assertions)");
 }
}
