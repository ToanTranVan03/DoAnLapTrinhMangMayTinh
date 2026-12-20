import javax.swing.*;
import java.awt.*;
public class LauncherStopRaceTest {
 public static void main(String[] args)throws Exception{
  LauncherRobotTest.robot=new Robot();LauncherRobotTest.robot.setAutoDelay(35);
  Launcher.environment();Launcher.menu();
  LauncherRobotTest.edt(()->{Launcher.frame.setAlwaysOnTop(true);Launcher.frame.toFront();return null;});
  Thread.sleep(350);
  try{
   for(int i=0;i<10;i++){
    LauncherRobotTest.count(0);
    LauncherRobotTest.click(Launcher.all);LauncherRobotTest.count(3);
    LauncherRobotTest.click(Launcher.stops.get("A"));
    LauncherRobotTest.confirm("repeat-A-"+i);LauncherRobotTest.count(2);
    LauncherRobotTest.click(Launcher.stopAll);
    LauncherRobotTest.confirm("repeat-all-"+i);LauncherRobotTest.count(0);
    System.out.println("PASS stop transition cycle "+i);
   }
  }catch(Throwable failure){
   System.out.println("OBSERVED "+Launcher.observed+" PENDING "+Launcher.pending+" BUSY "+Launcher.BUSY.get());
   throw failure;
  }finally{
   for(int i=0;i<100&&Launcher.BUSY.get();i++)Thread.sleep(100);
   for(String role:Launcher.ROLES)try{Launcher.stop(role);}catch(Exception ignored){}
   LauncherRobotTest.edt(()->{Launcher.frame.setAlwaysOnTop(false);Launcher.frame.dispose();return null;});
  }
 }
}
