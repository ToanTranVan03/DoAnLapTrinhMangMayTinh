from ck0736fix_common import *
import subprocess,traceback
P=c.D;source=S/'FixKeyboard.java'
code='''import javax.swing.*;import java.awt.*;import java.awt.event.*;
public class FixKeyboard {
 static void front()throws Exception{LauncherRobotTest.edt(()->{Launcher.frame.setAlwaysOnTop(true);Launcher.frame.toFront();Launcher.frame.requestFocus();return null;});LauncherRobotTest.robot.waitForIdle();}
 public static void main(String[] args)throws Exception{
  LauncherRobotTest.robot=new Robot();LauncherRobotTest.robot.setAutoDelay(35);Launcher.environment();Launcher.menu();
  LauncherRobotTest.edt(()->{for(int i=0;i<Launcher.adapters.getItemCount();i++)if(Launcher.adapters.getItemAt(i).contains("127.0.0.1"))Launcher.adapters.setSelectedIndex(i);return null;});front();
  try{
   LauncherRobotTest.count(0);LauncherRobotTest.edt(()->{Launcher.primary.get("A").requestFocusInWindow();return null;});LauncherRobotTest.key(KeyEvent.VK_SPACE);LauncherRobotTest.count(1);front();
   LauncherRobotTest.edt(()->{Launcher.primary.get("B").requestFocusInWindow();return null;});LauncherRobotTest.key(KeyEvent.VK_ENTER);LauncherRobotTest.count(2);front();
   LauncherRobotTest.click(Launcher.primary.get("R"));LauncherRobotTest.count(3);front();
   LauncherRobotTest.click(Launcher.stopAll);LauncherRobotTest.modal();LauncherRobotTest.key(KeyEvent.VK_ESCAPE);LauncherRobotTest.count(3);
   LauncherRobotTest.click(Launcher.stopAll);LauncherRobotTest.confirm("keyboard-stop");LauncherRobotTest.count(0);front();
   LauncherRobotTest.click(Launcher.primary.get("A"));LauncherRobotTest.count(1);front();
   LauncherRobotTest.ownFocus();Rectangle b=LauncherRobotTest.edt(()->Launcher.frame.getBounds());Insets in=LauncherRobotTest.edt(()->Launcher.frame.getInsets());LauncherRobotTest.robot.mouseMove(b.x+b.width-in.right-22,b.y+in.top/2);LauncherRobotTest.robot.mousePress(InputEvent.BUTTON1_DOWN_MASK);LauncherRobotTest.robot.mouseRelease(InputEvent.BUTTON1_DOWN_MASK);LauncherRobotTest.modal();LauncherRobotTest.key(KeyEvent.VK_ESCAPE);
   LauncherRobotTest.ownFocus();LauncherRobotTest.robot.keyPress(KeyEvent.VK_ALT);try{LauncherRobotTest.key(KeyEvent.VK_F4);}finally{LauncherRobotTest.robot.keyRelease(KeyEvent.VK_ALT);}LauncherRobotTest.confirm("keyboard-close");if(!Launcher.running("A"))throw new AssertionError("Close must preserve node");
   Launcher.menu();front();LauncherRobotTest.count(1);LauncherRobotTest.click(Launcher.stops.get("A"));LauncherRobotTest.confirm("keyboard-final");LauncherRobotTest.count(0);
   System.out.println("KEYBOARD PASS Space Enter Escape window-X Alt-F4 reopen preserves node");
  }finally{for(int i=0;i<100&&Launcher.BUSY.get();i++)Thread.sleep(100);for(String r:Launcher.ROLES)try{Launcher.stop(r);}catch(Exception ignored){}LauncherRobotTest.edt(()->{Launcher.frame.dispose();return null;});}
 }
}'''
source.write_text(code,encoding='utf8');c.command([c.J/'javac.exe','-cp',P/'classes','-d',P/'classes',source],'keyboard-compile.log')
try:
 c.command([P/'runtime/bin/java.exe','-cp','classes','FixKeyboard'],'keyboard.log',cwd=P,env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='34830'),timeout=180)
 checkpoint('keyboard-native','PASS')
except Exception:checkpoint('keyboard-native','BLOCKED',trace=traceback.format_exc());raise
