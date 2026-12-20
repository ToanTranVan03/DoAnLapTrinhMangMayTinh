package vn.doan.laptrinhmang;
import java.nio.file.*;import java.net.*;import java.net.http.*;import java.time.*;import java.util.concurrent.*;import java.util.*;
/** Functional availability regression: unfinished local TLS connections must not pin all virtual carriers. */
public final class TlsCarrierRegressionTest {
 static int checks;
 static void check(boolean ok,String what){if(!ok)throw new AssertionError(what);checks++;}
 public static void main(String[] args)throws Exception{
  System.out.println("JVM availableProcessors="+Runtime.getRuntime().availableProcessors()+"; this flag is not physical CPU affinity");
  Path root=Files.createTempDirectory(Path.of("target"),"tls-carrier-");AutoIdentity keys=new AutoIdentity(root.resolve("identity"));
  for(int round=0;round<3;round++){
   try(var node=new LanNode("127.0.0.1",0,root.resolve("node-"+round),new TlsSettings(keys.context,false))){
    node.start();
    try(var first=new Socket("127.0.0.1",node.port());var second=new Socket("127.0.0.1",node.port())){
     // Deliberately leave two test handshakes incomplete, then require unrelated work to progress.
     Thread.sleep(150);CountDownLatch ran=new CountDownLatch(1);Thread.ofVirtual().start(ran::countDown);
     check(ran.await(2,TimeUnit.SECONDS),"Incomplete TLS handshakes starved the virtual scheduler");
     try(var client=HttpClient.newBuilder().sslContext(keys.context).connectTimeout(Duration.ofSeconds(3)).build()){
      var request=HttpRequest.newBuilder(URI.create("https://localhost:"+node.port()+"/api/status")).timeout(Duration.ofSeconds(5)).header("X-Lan-Token",node.token()).build();
      check(client.send(request,HttpResponse.BodyHandlers.discarding()).statusCode()==200,"Authenticated TLS API unavailable beside stalled handshakes");
     }
     var field=LanNode.class.getDeclaredField("tlsExchanges");field.setAccessible(true);var pool=(ThreadPoolExecutor)field.get(node);
     check(pool.getMaximumPoolSize()<=64&&pool.getQueue() instanceof SynchronousQueue,"TLS concurrency must remain bounded without queued socket work");
     check(pool.getPoolSize()<=pool.getMaximumPoolSize(),"TLS worker bound exceeded");
    }
   }
  }
  System.out.println("TLS CARRIER REGRESSION TESTS PASSED ("+checks+" assertions)");
 }
}
