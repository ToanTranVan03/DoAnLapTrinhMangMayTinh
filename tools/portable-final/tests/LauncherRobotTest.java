import javax.swing.*;
import java.awt.*;
import java.awt.event.*;
import java.nio.file.*;
import java.util.concurrent.*;
import javax.imageio.ImageIO;

public class LauncherRobotTest {
 static Robot robot;
 static int checks;
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);checks++;System.out.println("PASS "+name);}
 static <T>T edt(Callable<T> task)throws Exception{
  FutureTask<T> future=new FutureTask<>(task);SwingUtilities.invokeAndWait(future);return future.get();
 }
 static void ownFocus()throws Exception{
  check(edt(()->{
   Window active=KeyboardFocusManager.getCurrentKeyboardFocusManager().getActiveWindow();
   while(active!=null){if(active==Launcher.frame)return true;active=active.getOwner();}
   return false;
  }),"input targets owned window");
 }
 static void click(Component component)throws Exception{
  ownFocus();
  java.util.concurrent.ConcurrentLinkedQueue<String> mouseTrace=new java.util.concurrent.ConcurrentLinkedQueue<>();
  MouseAdapter mouseProbe=new MouseAdapter(){
   public void mousePressed(MouseEvent e){mouseTrace.add("pressed:"+e.getPoint());}
   public void mouseReleased(MouseEvent e){mouseTrace.add("released:"+e.getPoint());}
   public void mouseClicked(MouseEvent e){mouseTrace.add("clicked:"+e.getPoint());}
  };
  edt(()->{component.addMouseListener(mouseProbe);return null;});
  CountDownLatch delivered=new CountDownLatch(1);
  java.awt.event.ActionListener listener=event->delivered.countDown();
  if(component instanceof AbstractButton button){
   check(edt(button::isEnabled),"native target enabled "+button.getText());
   edt(()->{button.addActionListener(listener);return null;});
  }
  Point point=edt(component::getLocationOnScreen);Dimension size=edt(component::getSize);
  robot.mouseMove(point.x+size.width/2,point.y+size.height/2);robot.delay(120);
  System.out.println(edt(()->"CLICK TARGET "+component.getBounds()+" SCREEN "+component.getLocationOnScreen()+" POINTER "+component.getMousePosition()+" ACTIVE_TARGET "+(KeyboardFocusManager.getCurrentKeyboardFocusManager().getActiveWindow()==SwingUtilities.getWindowAncestor(component))+" WINDOWS "+java.util.Arrays.stream(Window.getWindows()).filter(Window::isShowing).map(w->w.getClass().getSimpleName()+":"+w.isActive()).toList()));
  robot.mousePress(InputEvent.BUTTON1_DOWN_MASK);robot.mouseRelease(InputEvent.BUTTON1_DOWN_MASK);robot.delay(250);
  if(component instanceof AbstractButton button){
   boolean fired=delivered.await(400,TimeUnit.MILLISECONDS);
   edt(()->{button.removeActionListener(listener);return null;});
   if(!fired){
    System.out.println(edt(()->"CLICK FAILURE mouse="+mouseTrace+" enabled="+button.isEnabled()+" showing="+button.isShowing()+" armed="+button.getModel().isArmed()+" pressed="+button.getModel().isPressed()+" location="+button.getLocationOnScreen()+" pointer="+button.getMousePosition()+" activeTarget="+(KeyboardFocusManager.getCurrentKeyboardFocusManager().getActiveWindow()==SwingUtilities.getWindowAncestor(button))));
    capture(Launcher.frame,"click-failure-"+System.nanoTime());
   }
   edt(()->{component.removeMouseListener(mouseProbe);return null;});
   check(fired,"native action delivered "+button.getText());
  }
 }
 static void key(int code)throws Exception{
  ownFocus();robot.keyPress(code);robot.keyRelease(code);robot.delay(200);
 }
 static void count(int expected)throws Exception{
  for(int i=0;i<100;i++){
   if(edt(()->Launcher.count.getText().replace(" ","").startsWith(expected+"/3"))&&!Launcher.BUSY.get())return;
   Thread.sleep(150);
  }
  throw new AssertionError("counter "+expected);
 }
 static JDialog modal()throws Exception{
  for(int i=0;i<80;i++){
   JDialog found=edt(()->{
    Window active=KeyboardFocusManager.getCurrentKeyboardFocusManager().getActiveWindow();
    return active instanceof JDialog d?d:null;
   });
   if(found!=null)return found;
   Thread.sleep(100);
  }
  throw new AssertionError("owned modal absent");
 }
 static JButton button(Container parent,String text){
  for(Component component:parent.getComponents()){
   if(component instanceof JButton b&&b.getText().contains(text))return b;
   if(component instanceof Container child){JButton b=button(child,text);if(b!=null)return b;}
  }
  return null;
 }
 static void capture(Window window,String name)throws Exception{
  ownFocus();Rectangle bounds=edt(window::getBounds);
  ImageIO.write(robot.createScreenCapture(bounds),"png",Path.of("native-"+name+".png").toFile());
 }
 static void confirm(String screenshot)throws Exception{
  JDialog dialog=modal();capture(dialog,screenshot);
  JButton accept=edt(()->button(dialog,"Đồng ý"));
  check(accept!=null,"Vietnamese confirmation action");click(accept);
 }
 public static void main(String[] args)throws Exception{
  robot=new Robot();robot.setAutoDelay(35);Launcher.environment();Launcher.menu();
  try{
   edt(()->{Launcher.frame.setAlwaysOnTop(true);Launcher.frame.toFront();Launcher.all.requestFocusInWindow();return null;});
   Thread.sleep(500);count(0);ownFocus();capture(Launcher.frame,"idle");
   System.out.println("SCREEN "+Toolkit.getDefaultToolkit().getScreenSize()+" TRANSFORM "+Launcher.frame.getGraphicsConfiguration().getDefaultTransform());
   Component first=edt(()->KeyboardFocusManager.getCurrentKeyboardFocusManager().getFocusOwner());
   key(KeyEvent.VK_TAB);
   Component next=edt(()->KeyboardFocusManager.getCurrentKeyboardFocusManager().getFocusOwner());
   check(first!=next,"Tab changes focus");
   robot.keyPress(KeyEvent.VK_SHIFT);key(KeyEvent.VK_TAB);robot.keyRelease(KeyEvent.VK_SHIFT);
   check(edt(()->KeyboardFocusManager.getCurrentKeyboardFocusManager().getFocusOwner())==first,"Shift Tab restores focus");
   JButton startA=Launcher.primary.get("A");Point a=edt(startA::getLocationOnScreen);Dimension size=edt(startA::getSize);
   robot.mouseMove(a.x+size.width/2,a.y+size.height/2);robot.delay(180);capture(Launcher.frame,"hover");
   robot.mousePress(InputEvent.BUTTON1_DOWN_MASK);robot.delay(120);capture(Launcher.frame,"pressed");
   robot.mouseRelease(InputEvent.BUTTON1_DOWN_MASK);robot.delay(80);capture(Launcher.frame,"loading");
   count(1);capture(Launcher.frame,"A");
   edt(()->{Launcher.primary.get("B").requestFocusInWindow();return null;});Thread.sleep(100);key(KeyEvent.VK_SPACE);count(2);capture(Launcher.frame,"AB");
   edt(()->{Launcher.primary.get("R").requestFocusInWindow();return null;});Thread.sleep(100);check(edt(()->KeyboardFocusManager.getCurrentKeyboardFocusManager().getFocusOwner())==Launcher.primary.get("R"),"R focused for Enter");key(KeyEvent.VK_ENTER);count(3);capture(Launcher.frame,"ABR");
   check(!edt(()->Launcher.all.isEnabled()),"all button disabled with three nodes");
   click(Launcher.stops.get("A"));JDialog cancel=modal();capture(cancel,"stop-cancel");key(KeyEvent.VK_ESCAPE);count(3);
   check(Launcher.running("A"),"native Escape cancels stop");
   click(Launcher.stops.get("A"));confirm("stop-confirm");count(2);capture(Launcher.frame,"stop-A");
   click(Launcher.stopAll);confirm("stop-all");count(0);
   JButton network=edt(()->button(Launcher.frame,"Xem IPv4"));click(network);
   capture(modal(),"network");key(KeyEvent.VK_ESCAPE);
   JButton downloads=edt(()->button(Launcher.frame,"Tệp đã nhận"));click(downloads);capture(modal(),"downloads");key(KeyEvent.VK_ESCAPE);
   JButton guide=edt(()->button(Launcher.frame,"Hướng dẫn offline"));click(guide);capture(modal(),"missing-guide");key(KeyEvent.VK_ESCAPE);
   click(Launcher.labButton);JDialog lab=modal();capture(lab,"http-idle");
   click(Launcher.primary.get("LAB_A"));
   for(int i=0;i<80;i++){if(edt(()->Launcher.labels.get("LAB_A").getText().equals("Đang chạy"))&&!Launcher.BUSY.get())break;Thread.sleep(150);}
   check(Launcher.running("LAB_A"),"native lab starts");
   check(edt(()->Launcher.count.getText().replace(" ","").startsWith("0/3")),"lab excluded from count");
   capture(lab,"http-running");click(Launcher.stops.get("LAB_A"));confirm("http-stop");
   for(int i=0;i<80&&Launcher.BUSY.get();i++)Thread.sleep(150);
   check(!Launcher.running("LAB_A"),"native lab stops");key(KeyEvent.VK_ESCAPE);
   edt(()->{Launcher.frame.setState(JFrame.ICONIFIED);return null;});Thread.sleep(250);
   edt(()->{Launcher.frame.setState(JFrame.NORMAL);Launcher.frame.toFront();return null;});Thread.sleep(300);
   capture(Launcher.frame,"restored");
   click(Launcher.primary.get("A"));count(1);
   ownFocus();
   Rectangle closeBounds=edt(()->Launcher.frame.getBounds());Insets chrome=edt(()->Launcher.frame.getInsets());
   robot.mouseMove(closeBounds.x+closeBounds.width-chrome.right-22,closeBounds.y+chrome.top/2);
   robot.mousePress(InputEvent.BUTTON1_DOWN_MASK);robot.mouseRelease(InputEvent.BUTTON1_DOWN_MASK);robot.delay(200);
   capture(modal(),"close");key(KeyEvent.VK_ESCAPE);check(edt(()->Launcher.frame.isShowing()),"native close canceled");
   ownFocus();robot.keyPress(KeyEvent.VK_ALT);key(KeyEvent.VK_F4);robot.keyRelease(KeyEvent.VK_ALT);confirm("close-confirm");
   check(Launcher.running("A"),"native close preserves supervisor");Thread.sleep(250);
   Launcher.menu();edt(()->{Launcher.frame.setAlwaysOnTop(true);Launcher.frame.toFront();return null;});Thread.sleep(300);count(1);
   capture(Launcher.frame,"reopened");click(Launcher.stops.get("A"));confirm("final-stop");count(0);
   System.out.println("TOTAL "+checks);
  }finally{
   for(int i=0;i<100&&Launcher.BUSY.get();i++)Thread.sleep(100);
   for(String role:Launcher.ROLES)try{Launcher.stop(role);}catch(Exception ignored){}
   edt(()->{Launcher.frame.setAlwaysOnTop(false);Launcher.frame.dispose();return null;});
  }
 }
}
