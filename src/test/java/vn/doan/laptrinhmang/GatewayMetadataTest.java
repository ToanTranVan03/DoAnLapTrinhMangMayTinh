package vn.doan.laptrinhmang;
import java.net.*;
import java.net.http.*;
import java.nio.file.*;
import java.util.*;
/** Regression: the loopback proxy must preserve browser fetch metadata for backend guards. */
public final class GatewayMetadataTest {
 static int checks;
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);checks++;System.out.println("PASS "+name);}
 static HttpResponse<String> request(HttpClient http,String url,String token,String site,String origin)throws Exception{
  var b=HttpRequest.newBuilder(URI.create(url+"/api/pick-file")).header("X-Lan-Token",token).header("Origin",origin).POST(HttpRequest.BodyPublishers.noBody());
  if(site!=null)b.header("Sec-Fetch-Site",site);
  return http.send(b.build(),HttpResponse.BodyHandlers.ofString());
 }
 public static void main(String[] args)throws Exception{
  System.setProperty("java.awt.headless","true");
  Path root=Files.createTempDirectory("gateway-metadata-");
  try{
   var identity=new AutoIdentity(root.resolve("identity"));
   int port;try(var socket=new java.net.ServerSocket(0,0,InetAddress.getLoopbackAddress())){port=socket.getLocalPort();}
   try(var node=new LanNode("127.0.0.1",0,root.resolve("node"),new TlsSettings(identity.context,true));
       var gateway=new LocalAdminGateway(port,node.port(),identity.context);
       var http=HttpClient.newHttpClient()){
    node.start();gateway.start();String url="http://127.0.0.1:"+port;
    check(request(http,url,node.token(),"cross-site",url).statusCode()==403,"cross-site request denied before picker");
    check(request(http,url,node.token(),null,url).statusCode()==403,"missing fetch metadata not invented by proxy");
    check(request(http,url,node.token(),"same-site",url).statusCode()==403,"same-site is not same-origin");
    check(request(http,url,node.token(),"none",url).statusCode()==403,"none is not rewritten as same-origin");
    check(request(http,url,node.token(),"same-origin",url).statusCode()==400,"legitimate browser metadata reaches headless fallback");
    check(request(http,url,node.token(),"same-origin","http://example.invalid").statusCode()==403,"invalid origin remains denied");
    check(request(http,url,"invalid-test-value","same-origin",url).statusCode()==403,"token authentication retained");
    var normal=HttpRequest.newBuilder(URI.create(url+"/api/status")).header("X-Lan-Token",node.token()).build();
    check(http.send(normal,HttpResponse.BodyHandlers.ofString()).statusCode()==200,"ordinary authenticated CLI GET remains supported");
    var badOrigin=HttpRequest.newBuilder(URI.create(url+"/api/dashboard")).header("X-Lan-Token",node.token()).header("Origin","http://example.invalid").build();
    check(http.send(badOrigin,HttpResponse.BodyHandlers.ofString()).statusCode()==403,"GET origin is validated before rewrite");
    var replay=HttpRequest.newBuilder(URI.create(url+"/api/replay")).header("X-Lan-Token",node.token()).header("Sec-Fetch-Site","cross-site").build();
    check(http.send(replay,HttpResponse.BodyHandlers.ofString()).statusCode()==403,"replay fetch-site guard survives proxy");
    var field=LanNode.class.getDeclaredField("replayResponses");field.setAccessible(true);
    var pool=(java.util.concurrent.ThreadPoolExecutor)field.get(node);
    var entered=new java.util.concurrent.CountDownLatch(2);var release=new java.util.concurrent.CountDownLatch(1);
    java.util.concurrent.Callable<Void> hold=()->{entered.countDown();release.await();return null;};
    var first=pool.submit(hold);var second=pool.submit(hold);
    try {
     if(!entered.await(5,java.util.concurrent.TimeUnit.SECONDS))throw new AssertionError("Replay workers did not start");
     var full=HttpRequest.newBuilder(URI.create(url+"/api/replay/frames?id=absent")).header("X-Lan-Token",node.token()).build();
     check(http.send(full,HttpResponse.BodyHandlers.ofString()).statusCode()==503,"excess whole-archive work is rejected without unbounded allocation");
     var denied=HttpRequest.newBuilder(URI.create(url+"/api/replay/frames?id=absent")).build();
     check(http.send(denied,HttpResponse.BodyHandlers.ofString()).statusCode()==403,"authentication precedes Replay capacity gate");
     var page=HttpRequest.newBuilder(URI.create(url+"/api/replay/frames?id=absent&after=0")).header("X-Lan-Token",node.token()).build();
     check(http.send(page,HttpResponse.BodyHandlers.ofString()).statusCode()==404,"paged Replay remains available while legacy writers are busy");
     check(http.send(normal,HttpResponse.BodyHandlers.ofString()).statusCode()==200,"ordinary APIs remain responsive while legacy writers are busy");
    }finally{release.countDown();first.get();second.get();}
    long deadline=System.nanoTime()+java.util.concurrent.TimeUnit.SECONDS.toNanos(5);
    while(pool.getActiveCount()!=0&&System.nanoTime()<deadline)Thread.sleep(5);
    var missing=HttpRequest.newBuilder(URI.create(url+"/api/replay/frames?id=absent")).header("X-Lan-Token",node.token()).build();
    check(http.send(missing,HttpResponse.BodyHandlers.ofString()).statusCode()==404,"legacy worker preserves archive not-found status after release");
    var invalid=HttpRequest.newBuilder(URI.create(url+"/api/replay/frames?id=absent&after=-1")).header("X-Lan-Token",node.token()).build();
    check(http.send(invalid,HttpResponse.BodyHandlers.ofString()).statusCode()==400,"paged cursor validation remains enforced");

   }
   System.out.println("GATEWAY FETCH METADATA TESTS PASSED ("+checks+" assertions)");
  }finally{
   try(var paths=Files.walk(root)){for(Path p:paths.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}
  }
 }
}
