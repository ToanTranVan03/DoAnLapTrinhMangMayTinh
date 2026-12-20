public class LauncherPathTest {
 public static void main(String[] args)throws Exception{
  if(args[0].equals("deny")){
   boolean rejected=false;
   try{Launcher.downloadDirectory("R");}catch(java.io.IOException expected){rejected=true;}
   if(!rejected)throw new AssertionError("child junction accepted");
   System.out.println("PASS child junction rejected");
  }else{
   java.nio.file.Path actual=Launcher.downloadDirectory("R");
   java.nio.file.Path expected=Launcher.ROOT.toRealPath().resolve("data/R/downloads");
   if(!actual.equals(expected)||!java.nio.file.Files.isDirectory(actual))throw new AssertionError("canonical root alias");
   System.out.println("PASS root alias canonical downloads");
  }
 }
}
