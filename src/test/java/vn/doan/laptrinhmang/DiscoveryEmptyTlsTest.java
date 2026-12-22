package vn.doan.laptrinhmang;
import java.nio.file.*;import java.net.*;import java.net.http.*;import java.util.*;import java.util.concurrent.*;import java.lang.reflect.*;import javax.net.ssl.*;
/** Real HTTPS zero-length responses and per-peer discovery isolation, not mocked TLS. */
public final class DiscoveryEmptyTlsTest {
 static int n; static void ok(boolean b,String m){if(!b)throw new AssertionError(m);n++;}
 static String base(LanNode node){return "https://localhost:"+node.port();}
 static void post(LanNode node,SSLContext context,String path,String body)throws Exception{
  try(var c=HttpClient.newBuilder().sslContext(context).build()){
   var r=c.send(HttpRequest.newBuilder(URI.create(base(node)+path)).header("X-Lan-Token",node.token()).POST(HttpRequest.BodyPublishers.ofString(body)).build(),HttpResponse.BodyHandlers.ofString());ok(r.statusCode()==200,path+": "+r.statusCode());
  }
 }
 @SuppressWarnings("unchecked") static Map<String,Object> discover(LanNode r)throws Exception{
  var m=LanNode.class.getDeclaredMethod("discover");m.setAccessible(true);
  try{return (Map<String,Object>)m.invoke(r);}catch(InvocationTargetException e){if(e.getCause() instanceof Exception x)throw x;throw e;}
 }
 public static void main(String[]args)throws Exception{
  Path root=Files.createTempDirectory(Path.of(System.getProperty("java.io.tmpdir")),"discovery-empty-");
  AutoIdentity aKeys=new AutoIdentity(root.resolve("ka")),bKeys=new AutoIdentity(root.resolve("kb")),rKeys=new AutoIdentity(root.resolve("kr"));
  aKeys.trust(rKeys.certificate);bKeys.trust(rKeys.certificate);rKeys.trust(aKeys.certificate);rKeys.trust(bKeys.certificate);
  try(var a=new LanNode("127.0.0.1",0,root.resolve("a"),new TlsSettings(aKeys.context,true));var b=new LanNode("127.0.0.1",0,root.resolve("b"),new TlsSettings(bKeys.context,true));var r=new LanNode("127.0.0.1",0,root.resolve("r"),new TlsSettings(rKeys.context,true))){
   a.start();b.start();r.start();int[] verified={0};
   byte[] empty=new Wire.Client(rKeys.context,null,(url,cert)->{verified[0]++;ok(cert.getPublicKey().equals(aKeys.certificate.getPublicKey()),"Correct TLS peer certificate");}).get(base(a)+"/peer/index",33000);
   ok(empty.length==0&&verified[0]==1,"A valid empty TLS index is empty, with peer verification still required");
   Path file=root.resolve("known.txt");Files.writeString(file,"discovery regression");Manifest ma=a.addShare(file,true),mb=b.addShare(file,true);ok(ma.id().equals(mb.id()),"Same manifest content");
   for(int group=0;group<5;group++){
    boolean onA=group==1||group==3,onB=group==2||group==3;
    post(a,aKeys.context,"/api/sharing","id="+ma.id()+"&enabled="+onA);post(b,bKeys.context,"/api/sharing","id="+mb.id()+"&enabled="+onB);
    String peers=group==4?"":base(a)+"\n"+base(b)+"\n"+base(a);
    post(r,rKeys.context,"/api/peers","peers="+URLEncoder.encode(peers,java.nio.charset.StandardCharsets.UTF_8));
    for(int i=0;i<20;i++){
     var data=discover(r);var health=(List<Map<String,Object>>)data.get("health");var files=(Collection<Map<String,Object>>)data.get("files");
     ok(health.size()==(group==4?0:2),"Deduplicated health rows");ok(health.stream().allMatch(x->Boolean.TRUE.equals(x.get("online"))),"Empty peers stay online");ok(files.size()==(onA||onB?1:0),"No stale or missing file across empty/full states");
     if(!files.isEmpty())ok(((List<?>)files.iterator().next().get("sources")).size()==(onA&&onB?2:1),"Keep valid source contributions");
    }
   }
   post(a,aKeys.context,"/api/sharing","id="+ma.id()+"&enabled=true");post(b,bKeys.context,"/api/sharing","id="+mb.id()+"&enabled=true");post(r,rKeys.context,"/api/peers","peers="+URLEncoder.encode(base(a)+"\n"+base(b),java.nio.charset.StandardCharsets.UTF_8));
   try(var pool=Executors.newVirtualThreadPerTaskExecutor()){var jobs=new ArrayList<Future<Map<String,Object>>>();for(int i=0;i<12;i++)jobs.add(pool.submit(()->discover(r)));for(var f:jobs)ok(((Collection<?>)f.get(15,TimeUnit.SECONDS).get("files")).size()==1,"Concurrent discovery preserves results");}
  }
  System.out.println("DISCOVERY EMPTY TLS TESTS PASSED ("+n+" assertions; 100 sequential + 12 concurrent discovery cycles)");
 }
}
