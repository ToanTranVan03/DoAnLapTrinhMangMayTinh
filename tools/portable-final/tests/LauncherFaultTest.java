import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
public class LauncherFaultTest {
 static int checks;
 static void check(boolean value,String message){if(!value)throw new AssertionError(message);checks++;System.out.println("PASS "+message);}
 static boolean backend(ProcessHandle process,String role,int port){
  List<String> args=Arrays.asList(process.info().arguments().orElse(new String[0]));
  int index=args.indexOf("--port");
  if(!args.contains("app/lan-transfer.jar")||!args.contains("data/"+role)||index<0||index+1>=args.size()||!args.get(index+1).equals(""+port))return false;
  return process.parent().map(parent->{List<String> owner=Arrays.asList(parent.info().arguments().orElse(new String[0]));return owner.contains("serve")&&owner.contains(role);}).orElse(false);
 }
 public static void main(String[] args)throws Exception{
  Launcher.environment();
  try{
   Launcher.start("A","127.0.0.1");Launcher.start("B","127.0.0.1");
   check(Launcher.observe("A").ready()&&Launcher.observe("B").ready(),"both services ready");
   List<ProcessHandle> owned=args.length>=2?List.of(ProcessHandle.of(Long.parseLong(args[0])).orElseThrow()):
           ProcessHandle.allProcesses().filter(p->backend(p,"A",Launcher.port("A"))).toList();
   if(args.length>=2)check(owned.get(0).parent().orElseThrow().pid()==Long.parseLong(args[1]),"Python-verified supervisor PID still matches");
   if(args.length>=3)check(Math.abs(owned.get(0).info().startInstant().orElseThrow().toEpochMilli()-Long.parseLong(args[2]))<20,"verified process creation time still matches");
   check(owned.size()==1,"unique owned backend selected by port and supervisor");
   String generation=Files.readString(Launcher.state("A").resolve("active"));
   owned.get(0).destroyForcibly();
   owned.get(0).onExit().get(10,TimeUnit.SECONDS);
   for(int i=0;i<80&&(Launcher.running("A")||Launcher.observe("A").error()==null);i++)Thread.sleep(100);
   check(!Launcher.running("A"),"crashed owner lock released");
   check(Launcher.observe("A").error()!=null,"unexpected exit error persisted");
   check(!Files.exists(Launcher.state("A").resolve("active")),"stale active removed after crash");
   check(Launcher.observe("B").ready(),"other node unaffected by crash");
   Launcher.start("A","127.0.0.1");
   check(Launcher.observe("A").ready(),"restart after crash ready");
   check(!Files.readString(Launcher.state("A").resolve("active")).equals(generation),"restart gets new generation");
   Launcher.stop("A");Launcher.stop("B");
   Path jar=Launcher.ROOT.resolve("app/lan-transfer.jar"),hidden=jar.resolveSibling("backend-hidden.test");
   Files.move(jar,hidden);
   try{
    boolean rejected=false;try{Launcher.start("A","127.0.0.1");}catch(Exception expected){rejected=true;}
    check(rejected,"incomplete distribution startup rejected");
    check(!Launcher.running("A"),"failed startup leaves no owner");
   }finally{Files.move(hidden,jar);}
   Launcher.environment();Launcher.start("A","127.0.0.1");
   check(Launcher.observe("A").ready(),"restored distribution can start");
   System.out.println("TOTAL "+checks);
  }finally{for(String role:Launcher.ROLES)try{Launcher.stop(role);}catch(Exception ignored){}}
 }
}
