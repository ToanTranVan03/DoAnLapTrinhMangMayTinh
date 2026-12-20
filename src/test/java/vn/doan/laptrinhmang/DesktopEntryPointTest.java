package vn.doan.laptrinhmang;
import java.nio.file.*;
import java.lang.reflect.*;
public final class DesktopEntryPointTest {
 static int assertions;
 static void check(boolean value,String message){assertions++;if(!value)throw new AssertionError(message);}
 public static void main(String[] args)throws Exception{
  Path originalProject=DesktopMain.projectRoot(Path.of("src/main/java"));
  check(originalProject.equals(Path.of("").toAbsolutePath()),"Find project from a nested working directory");
  try{DesktopMain.projectRoot(Path.of(System.getProperty("java.home")));throw new AssertionError("Accepted a directory without project");}catch(java.io.IOException expected){assertions++;}
  // Compile the shared source in a minimal private fixture, never overwrite a live IDE Launcher class directory.
  Path project=Files.createTempDirectory(originalProject.resolve("target"),"desktop-entry-source-");
  for(String name:new String[]{"pom.xml","tools/portable-final/Launcher.java","tools/portable-final/HUONG_DAN_NHANH.html"}){
   Path dest=project.resolve(name);Files.createDirectories(dest.getParent());Files.copy(originalProject.resolve(name),dest);
  }
  Files.createDirectories(project.resolve("target"));
  String originalDirectory=System.getProperty("user.dir");System.setProperty("user.dir",project.toString());
  Path root=Files.createTempDirectory(project.resolve("target"),"desktop-entry-test-");
  System.setProperty("lan.transfer.dev.root",root.toString());
  DesktopMain.main(new String[]{"check"});
  Field loaderField=DesktopMain.class.getDeclaredField("launcherLoader");loaderField.setAccessible(true);
  ClassLoader loader=(ClassLoader)loaderField.get(null);Class<?> launcher=loader.loadClass("Launcher");
  Field f=launcher.getDeclaredField("ROOT");f.setAccessible(true);check(f.get(null).equals(root),"Uses separate data/state root");
  var environment=launcher.getDeclaredMethod("environment");environment.setAccessible(true);environment.invoke(null);assertions++;
  var java=launcher.getDeclaredMethod("java",boolean.class);java.setAccessible(true);
  check(java.invoke(null,false).equals(Path.of(System.getProperty("java.home"),"bin/java.exe")),"Development JVM comes from current JDK, not old sandbox");
  check(Files.isRegularFile(root.resolve("HUONG_DAN_NHANH.html")),"Offline guide is supplied from current source");
  check(!Files.exists(root.resolve("data/A"))&&!Files.exists(root.resolve("data/B"))&&!Files.exists(root.resolve("data/R")),"Check/F6 setup does not auto-start nodes");
  f=launcher.getDeclaredField("frame");f.setAccessible(true);check(f.get(null)==null,"CLI check creates no UI or browser window");
  var command=launcher.getDeclaredMethod("launcherCommand",String[].class);command.setAccessible(true);
  String cmd=command.invoke(null,(Object)new String[]{"serve","A","127.0.0.1"}).toString();
  check(cmd.contains("lan.transfer.development=true")&&cmd.contains("lan.transfer.owner.pid="),"Child supervisor inherits development ownership");
  check(!cmd.contains("app/launcher.jar")&&!cmd.contains("runtime/bin"),"No dependency on old test JAR or portable runtime");
  check(System.getProperty("lan.transfer.classpath").contains(project.resolve("target/desktop-classes").toString()),"Child classpath contains compiled shared Launcher");
  check(Files.exists(project.resolve("target/desktop-classes/launcher.sha256")),"Incremental compilation fingerprint saved");
  System.setProperty("user.dir",originalDirectory);
  System.out.println("DESKTOP ENTRY TESTS PASSED ("+assertions+" assertions)");
 }
}
