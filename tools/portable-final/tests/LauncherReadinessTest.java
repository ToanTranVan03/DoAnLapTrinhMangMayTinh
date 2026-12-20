import java.nio.file.*;
import java.util.UUID;
public class LauncherReadinessTest {
 public static void main(String[] args)throws Exception{
  Launcher.environment();
  try{
   for(int i=0;i<5;i++){
    Path active=Launcher.state("A").resolve("active");
    Files.createDirectories(active.getParent());
    String previous=UUID.randomUUID().toString();
    Files.writeString(active,previous);
    Launcher.start("A","127.0.0.1");
    String current=UUID.fromString(Files.readString(active)).toString();
    if(previous.equals(current))throw new AssertionError("stale generation accepted");
    if(Launcher.token(Launcher.url("A")).isBlank())throw new AssertionError("HTTP not ready");
    if(!Launcher.running("A"))throw new AssertionError("owner lock absent");
    Launcher.stop("A");
    if(Launcher.running("A"))throw new AssertionError("owner lock retained");
    System.out.println("PASS stale generation readiness "+i);
   }
  }finally{Launcher.stop("A");}
 }
}
