package vn.doan.laptrinhmang;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.io.*;

/** Regression for canonical output validation when a package root uses a junction alias. */
public final class PortablePathTest {
 static int checks;
 static void check(boolean b,String message){if(!b)throw new AssertionError(message);checks++;System.out.println("PASS "+message);}
 interface Action{void run()throws Exception;}
 static void rejected(Action a,String message)throws Exception{try{a.run();}catch(IOException e){check(true,message);return;}throw new AssertionError(message);}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory(Path.of("target"),"ck073-path-").toAbsolutePath().normalize();
  Path alias=root.resolve("alias"),real=root.resolve("real");Files.createDirectories(real.resolve("downloads"));Files.createDirectories(real.resolve("transfers"));
  try(var tasks=Executors.newVirtualThreadPerTaskExecutor()){
   Path source=root.resolve("source.txt");Files.writeString(source,"portable canonical path regression");var m=Manifest.create(source);
   var j=new DownloadJob(m,real.resolve("transfers"),real.resolve("downloads"),List.of(),tasks);Files.copy(source,j.output);j=new DownloadJob(m,real.resolve("transfers"),real.resolve("downloads"),List.of(),tasks);
   check(TransferApi.receivedFolder(j).equals(real.resolve("downloads").toRealPath()),"ordinary completed file remains valid");
   if(System.getProperty("os.name").startsWith("Windows")){
    Path script=root.resolve("junction.ps1");Files.writeString(script,"param([string]$Link,[string]$Target)\nNew-Item -ItemType Junction -Path $Link -Target $Target | Out-Null\n");
    var proc=new ProcessBuilder("powershell.exe","-NoProfile","-File",script.toString(),alias.toString(),real.toString()).redirectErrorStream(true).start();String text=new String(proc.getInputStream().readAllBytes());if(proc.waitFor()!=0)throw new IOException(text);
   }else Files.createSymbolicLink(alias,real);
   var linked=new DownloadJob(m,alias.resolve("transfers"),alias.resolve("downloads"),List.of(),tasks);
   check(linked.isCompleted(),"completed job loads through root alias");
   check(TransferApi.receivedFolder(linked).equals(real.resolve("downloads").toRealPath()),"root alias resolves to canonical downloads folder");
   Path original=linked.output;Path outside=root.resolve("outside");Files.createDirectories(outside);Path foreign=outside.resolve("foreign.txt");Files.writeString(foreign,"not a download");linked.output=foreign;
   rejected(()->TransferApi.receivedFolder(linked),"outside folder stays denied");
   linked.output=real.resolve("downloads/missing.txt");rejected(()->TransferApi.receivedFolder(linked),"missing file stays denied");
   linked.output=real.resolve("downloads/directory");Files.createDirectory(linked.output);rejected(()->TransferApi.receivedFolder(linked),"directory stays denied");
   linked.output=original;check(Manifest.hashFile(linked.output).equals(m.id()),"validation does not change downloaded bytes");
  }finally{
   if(Files.exists(alias)){if(!Files.isSameFile(alias,real))throw new IOException("Unexpected alias target");Files.delete(alias);}
   if(!root.getParent().equals(Path.of("target").toAbsolutePath().normalize())||!root.getFileName().toString().startsWith("ck073-path-"))throw new IOException("Unsafe test cleanup target");
   try(var paths=Files.walk(root)){for(Path p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
  }
  System.out.println("PORTABLE PATH TESTS PASSED ("+checks+" assertions)");
 }
}
