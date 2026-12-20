import javax.swing.*;
import java.awt.*;
import java.awt.event.*;
import java.nio.file.*;
public class LauncherComboTest {
 public static void main(String[] args)throws Exception{
  LauncherRobotTest.robot=new Robot();LauncherRobotTest.robot.setAutoDelay(35);
  Launcher.environment();Launcher.menu();
  LauncherRobotTest.edt(()->{Launcher.frame.setAlwaysOnTop(true);Launcher.frame.toFront();return null;});
  Thread.sleep(400);
  try{
   LauncherRobotTest.click(Launcher.adapters);
   LauncherRobotTest.capture(Launcher.frame,"nic-dropdown");
   LauncherRobotTest.key(KeyEvent.VK_HOME);
   if(Launcher.adapters.getItemCount()>1){
    LauncherRobotTest.key(KeyEvent.VK_DOWN);LauncherRobotTest.key(KeyEvent.VK_ENTER);
    LauncherRobotTest.check(LauncherRobotTest.edt(()->Launcher.adapters.getSelectedIndex())==1,"native NIC selection");
    LauncherRobotTest.check(LauncherRobotTest.edt(Launcher::selectedBind).matches("[0-9.]+"),"selected NIC maps to real IPv4");
   }else LauncherRobotTest.key(KeyEvent.VK_ESCAPE);
   LauncherRobotTest.click(Launcher.adapters);LauncherRobotTest.key(KeyEvent.VK_HOME);LauncherRobotTest.key(KeyEvent.VK_ENTER);
   LauncherRobotTest.check(LauncherRobotTest.edt(Launcher::selectedBind).equals("0.0.0.0"),"native auto selection restored");
   for(String role:new String[]{"A","B","R"}){
    Path directory=Launcher.downloadDirectory(role);
    LauncherRobotTest.check(Files.isDirectory(directory),"role downloads exists "+role);
    try(var files=Files.list(directory)){
     if(files.findAny().isEmpty()){
      Files.delete(directory);
      LauncherRobotTest.check(Files.isDirectory(Launcher.downloadDirectory(role)),"deleted downloads recreated "+role);
     }
    }
   }
  }finally{LauncherRobotTest.edt(()->{Launcher.frame.setAlwaysOnTop(false);Launcher.frame.dispose();return null;});}
 }
}
