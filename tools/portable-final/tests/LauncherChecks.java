import javax.swing.*;import java.awt.*;import java.nio.file.*;import java.net.*;import java.util.*;import javax.imageio.*;
public class LauncherChecks {
 static int checks;
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);System.out.println("PASS "+(++checks)+" "+name);}
 static void waitCount(int n)throws Exception{for(int i=0;i<80;i++){boolean[] ok={false};SwingUtilities.invokeAndWait(()->ok[0]=Launcher.count.getText().replace(" ","").startsWith(n+"/3"));if(ok[0])return;Thread.sleep(200);}throw new AssertionError("count "+n);}
 static void click(AbstractButton b)throws Exception{for(int i=0;i<80;i++){boolean[] enabled={false};SwingUtilities.invokeAndWait(()->enabled[0]=b.isEnabled());if(enabled[0]){SwingUtilities.invokeAndWait(b::doClick);for(int k=0;k<100&&Launcher.BUSY.get();k++)Thread.sleep(150);return;}Thread.sleep(200);}throw new AssertionError("button disabled: "+b.getText());}
 static void confirmation(int value){new javax.swing.Timer(250,e->{for(Window w:Window.getWindows())if(w instanceof JDialog d&&d.isShowing()){findPane(d,value);((javax.swing.Timer)e.getSource()).stop();}}).start();}
 static void findPane(Container c,int value){for(Component x:c.getComponents()){if(x instanceof JOptionPane p)p.setValue(value);else if(x instanceof Container n)findPane(n,value);}}
 static void shot(String name)throws Exception{SwingUtilities.invokeAndWait(()->{try{var f=Launcher.frame;var image=new java.awt.image.BufferedImage(f.getWidth(),f.getHeight(),1);var g=image.createGraphics();f.paint(g);g.dispose();ImageIO.write(image,"png",Path.of(name+".png").toFile());}catch(Exception e){throw new RuntimeException(e);}});}
 public static void main(String[] args)throws Exception{
 Launcher.environment();Launcher.menu();
 try{
 waitCount(0);check(!Launcher.stopAll.isEnabled(),"stop all disabled idle");shot("idle");
 click(Launcher.primary.get("A"));waitCount(1);check(Launcher.running("A"),"start A button owns process");shot("A");
 click(Launcher.all);waitCount(3);check(Launcher.running("B")&&Launcher.running("R"),"start all adds missing nodes");shot("ABR");
 SwingUtilities.invokeAndWait(()->confirmation(JOptionPane.CANCEL_OPTION));click(Launcher.stopAll);Thread.sleep(400);check(Launcher.running("A"),"cancel stop preserves node");
 SwingUtilities.invokeAndWait(()->confirmation(JOptionPane.OK_OPTION));click(Launcher.stops.get("A"));waitCount(2);check(!Launcher.running("A")&&Launcher.running("B"),"stop one preserves other");shot("stop-A");
 SwingUtilities.invokeAndWait(()->confirmation(JOptionPane.OK_OPTION));click(Launcher.stopAll);waitCount(0);check(!Launcher.running("B")&&!Launcher.running("R"),"stop all owns roles");
 try(var socket=new ServerSocket(Launcher.port("A"))){
 click(Launcher.primary.get("A"));Thread.sleep(2400);check(!Launcher.running("A"),"foreign port preserved");check(Launcher.errors.containsKey("A"),"port failure recorded");shot("port-conflict");
 }
 click(Launcher.primary.get("A"));waitCount(1);check(Launcher.running("A"),"retry after port release");
 SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());Thread.sleep(300);check(Launcher.running("A"),"closing UI preserves supervisor");
 Launcher.menu();waitCount(1);check(Launcher.running("A"),"reopened UI recognizes existing node");shot("reopened");
 for(int[] wh:new int[][]{{1280,720},{1366,768},{1536,864},{1600,900},{1920,1080},{2560,1440}}){
 SwingUtilities.invokeAndWait(()->Launcher.frame.setSize(Math.min(1100,wh[0]),Math.min(720,wh[1]-50)));
 shot("size-"+wh[0]);check(Launcher.frame.isDisplayable(),"render size "+wh[0]);
 }
 }finally{for(int k=0;k<100&&Launcher.BUSY.get();k++)Thread.sleep(150);for(String r:Launcher.ROLES)try{Launcher.stop(r);}catch(Exception e){System.out.println("CLEANUP "+e);}SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}
 System.out.println("TOTAL "+checks);
 }}
