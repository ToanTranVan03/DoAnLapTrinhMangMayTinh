package vn.doan.laptrinhmang;
import java.nio.file.*;import java.sql.*;import java.util.*;
public class ReplayIdentityTest {
 static int checks;static void ok(boolean v){if(!v)throw new AssertionError("identity check "+checks);checks++;}
 static Map<String,Object> event(String id,String type,Map<String,?> payload){return Map.of("id",id,"type",type,"jobId",type.equals("SNAPSHOT")?"":"identity-job","timestamp",System.currentTimeMillis(),"payload",payload);}
 static Map<String,Object> snapshot(String device,String instance){return Map.of("devices",List.of(Map.of("endpoint","http://peer-a:8001","deviceId",device,"instanceId",instance),Map.of("endpoint","http://peer-b:8002","deviceId","b","instanceId","b1")),"jobs",List.of(Map.of("id","identity-job","performance",Map.of("sources",List.of(Map.of("peer","http://peer-a:8001","validChunks",1),Map.of("peer","http://peer-b:8002","validChunks",2))))));}
 static int sources(Path file,String session)throws Exception{try(var c=DriverManager.getConnection("jdbc:sqlite:"+file);var p=c.prepareStatement("SELECT COUNT(*) FROM replay_sources WHERE session=?")){p.setString(1,session);try(var rs=p.executeQuery()){return rs.getInt(1);}}}
 public static void main(String[]args)throws Exception{
  Path root=Files.createTempDirectory(Path.of("target"),"ck064-identity-");String session;
  try(var a=new SessionArchive(root)){
   session=(String)a.start("identity-job").get("id");a.observe(event("s1","SNAPSHOT",snapshot("a","a1")));a.list();ok(sources(a.file,session)==2);
   a.observe(event("r1","CHUNK_RECEIVED",Map.of("source","http://peer-a:8001","chunk",0)));a.list();ok(sources(a.file,session)==2);
  }
  try(var a=new SessionArchive(root)){
   a.observe(event("r2","CHUNK_RECEIVED",Map.of("source","http://peer-a:8001","chunk",1)));a.list();ok(sources(a.file,session)==2);
   a.observe(event("s2","SNAPSHOT",snapshot("a","a2")));a.list();ok(sources(a.file,session)==2);ok(Wire.json(a.frames(session)).contains("a2"));
   Thread.sleep(1050);a.observe(event("s3","SNAPSHOT",snapshot("independent-device","new-instance")));a.list();ok(sources(a.file,session)==3);
   Thread.sleep(1050);var otherDevice=Map.of("endpoint","http://different-route:8003","deviceId","independent-device","instanceId","new-instance");var otherJob=Map.of("id","identity-job","performance",Map.of("sources",List.of(Map.of("peer","http://different-route:8003"))));a.observe(event("s4","SNAPSHOT",Map.of("devices",List.of(otherDevice),"jobs",List.of(otherJob))));a.list();ok(sources(a.file,session)==4);
   String json=Wire.json(a.frames(session));ok(!json.contains("peer-a"));ok(!json.contains("peer-b"));ok(!json.contains("different-route"));ok(json.contains("identityEvidence"));a.stop();
  }
  System.out.println("REPLAY IDENTITY TESTS PASSED ("+checks+" assertions)");
 }
}
