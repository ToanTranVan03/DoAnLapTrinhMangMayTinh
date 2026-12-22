package vn.doan.laptrinhmang;
import java.nio.file.*;import java.sql.*;import java.util.*;
public class SessionArchiveTest {
 static int checks;static void ok(boolean b){if(!b)throw new AssertionError("check "+checks);checks++;}
 static Map<String,Object> event(String id,String type,String job,Map<String,?> payload){return Map.of("id",id,"type",type,"jobId",job,"timestamp",System.currentTimeMillis(),"payload",payload);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory(Path.of("target"),"ck063-unit-");String id;
  try(var a=new SessionArchive(root)){
   ok(((List<?>)a.list().get("sessions")).isEmpty());a.observe(event("disabled","CHUNK_RECEIVED","job",Map.of("bytes",10)));ok(((List<?>)a.list().get("sessions")).isEmpty());
   id=(String)a.start("job").get("id");
   try{a.start("another");throw new AssertionError();}catch(IllegalStateException expected){ok(true);}
   a.observe(event("e1","CHUNK_RECEIVED","job",Map.of("source","http://private-host:9000","chunk",1,"bytes",20,"token","SECRET","path","C:/private")));
   a.observe(event("e1","CHUNK_RECEIVED","job",Map.of("chunk",1)));
   a.observe(event("other","CHUNK_RECEIVED","another-job",Map.of("chunk",8)));
   a.observe(event("secret","PAIRING_STATE_CHANGED","job",Map.of("code","123456")));
   a.observe(event("snap","SNAPSHOT","",Map.of("jobs",List.of(Map.of("id","job","name","PRIVATE-NAME","state","DOWNLOADING","chunks",8,"completedChunks",1,"size",800,"chunkBins",List.of(Map.of("from",0,"to",8,"total",8,"verified",1,"requestSources",List.of("http://private-host"))),"pipeline",Map.of("phase","SAVING","outputVerified",false,"path","PRIVATE-PATH"))))));
   String raw=Wire.json(a.frames(id));ok(!raw.contains("SECRET"));ok(!raw.contains("private-host"));ok(!raw.contains("PRIVATE-NAME"));ok(!raw.contains("PRIVATE-PATH"));ok(!raw.contains("123456"));ok(raw.contains("source-"));ok(raw.contains("SNAPSHOT"));
   ok(((List<?>)a.frames(id).get("frames")).size()==3);
   try{a.delete(id);throw new AssertionError();}catch(IllegalStateException expected){ok(true);}
  }
  try(var a=new SessionArchive(root)){
   ok(a.list().get("active").equals(id));String raw=Wire.json(a.frames(id));ok(raw.contains("RECORDING_RESTART"));ok(raw.contains("gap"));
   a.observe(event("restore","RECOVERY","job",Map.of("restoredChunks",1,"total",8)));a.stop();ok(Wire.json(a.frames(id)).contains("RECOVERY"));ok(a.list().get("active").equals(""));
   try(var c=DriverManager.getConnection("jdbc:sqlite:"+a.file.toAbsolutePath());var st=c.createStatement()){st.executeUpdate("UPDATE frames SET json='not json' WHERE seq=2");}
   ok(a.frames(id).get("corrupt").equals(true));ok(Wire.json(a.frames(id)).contains("corrupt"));
   a.delete(id);ok(((List<?>)a.list().get("sessions")).isEmpty());
   // Retention uses metadata only; the physical file high-water mark is reused.
   for(int n=0;n<27;n++){a.start("retention"+n);a.stop();}
   ok(((List<?>)a.list().get("sessions")).size()<=24);
   String cap=(String)a.start("limit").get("id");
   try(var c=DriverManager.getConnection("jdbc:sqlite:"+a.file.toAbsolutePath());var st=c.createStatement()){st.executeUpdate("UPDATE sessions SET bytes="+SessionArchive.MAX_BYTES+" WHERE id='"+cap+"'");}
   a.observe(event("cap","CHUNK_RECEIVED","limit",Map.of("chunk",0)));ok(a.list().get("active").equals(""));ok(Wire.json(a.list()).contains("LIMIT_REACHED"));
  }
  Path shortRoot=Files.createTempDirectory(Path.of("target"),"ck-final-short-recording-");String shortId;
  try(var a=new SessionArchive(shortRoot)){
   shortId=(String)a.start("short").get("id");
   a.observe(event("missing-first","SNAPSHOT","",Map.of("jobs",List.of())));
   a.observe(event("present-immediately","SNAPSHOT","",Map.of("jobs",List.of(Map.of("id","short","state","DOWNLOADING","chunks",2,"completedChunks",0)))));
   ok(Wire.json(a.frames(shortId)).contains("present-immediately"));
   a.snapshot(Map.of("jobs",List.of(Map.of("id","short","state","COMPLETED","chunks",2,"completedChunks",2,"sources",Map.of("http://private-source",2),"pipeline",Map.of("outputVerified",true)))));
   a.stop();String complete=Wire.json(a.frames(shortId));
   ok(complete.contains("COMPLETED"));ok(complete.contains("sourceIdentity"));ok(complete.contains("sourceChunks"));ok(complete.contains("outputVerified\":true"));ok(!complete.contains("private-source"));
   ok(((Number)((Map<?,?>)((List<?>)a.list().get("sessions")).get(0)).get("gaps")).intValue()==0);
  }
  try(var a=new SessionArchive(shortRoot)){ok(!Wire.json(a.frames(shortId)).contains("RECORDING_RESTART"));}
  System.out.println("SESSION ARCHIVE TESTS PASSED ("+checks+" assertions)");
 }
}
