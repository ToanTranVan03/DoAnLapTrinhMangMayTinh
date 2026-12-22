import vn.doan.laptrinhmang.DesktopMain;
import java.nio.file.*;import java.awt.*;import java.awt.event.*;import java.awt.image.*;import javax.swing.*;import javax.imageio.ImageIO;import java.util.concurrent.*;import java.net.*;
public class ComponentLifecycle {
 static int checks;static Path images;
 static void check(boolean b,String n){if(!b)throw new AssertionError(n);checks++;System.out.println("PASS "+n);}
 static <T>T edt(Callable<T> f)throws Exception{FutureTask<T> task=new FutureTask<>(f);SwingUtilities.invokeAndWait(task);return task.get();}
 static void waitFor(Callable<Boolean> f)throws Exception{long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(55);while(System.nanoTime()<end){if(f.call())return;Thread.sleep(60);}throw new AssertionError("State not reached");}
 static void count(int n)throws Exception{waitFor(()->edt(()->!Launcher.BUSY.get()&&Launcher.count.getText().replace(" ","").startsWith(n+"/3")));}
 static void layout(Container c){c.doLayout();for(Component x:c.getComponents())if(x instanceof Container child)layout(child);}
 static void image(String n)throws Exception{edt(()->{JFrame f=Launcher.frame;f.validate();layout(f.getContentPane());BufferedImage b=new BufferedImage(f.getContentPane().getWidth(),f.getContentPane().getHeight(),BufferedImage.TYPE_INT_RGB);Graphics2D g=b.createGraphics();f.getContentPane().printAll(g);g.dispose();ImageIO.write(b,"png",images.resolve(n+".png").toFile());return null;});}
 static JButton find(Container c,String text){for(Component x:c.getComponents()){if(x instanceof JButton b&&b.getText().equals(text))return b;if(x instanceof Container t){JButton got=find(t,text);if(got!=null)return got;}}return null;}
 static void confirm(boolean accept){if(Launcher.TEST_MODE&&Boolean.getBoolean("lan.transfer.test.hidden")){Launcher.testDialogHandler=(t,c,i,confirmation)->accept?JOptionPane.OK_OPTION:JOptionPane.CANCEL_OPTION;return;}javax.swing.Timer t=new javax.swing.Timer(50,null);t.addActionListener(e->{for(Window w:Window.getWindows())if(w instanceof JDialog d&&d.isShowing()&&d.getOwner()==Launcher.frame){JButton b=find(d,accept?"Đồng ý":"Hủy");if(b!=null){t.stop();b.doClick();return;}}});t.start();}
 static void stopAll()throws Exception{edt(()->{confirm(true);Launcher.stopAll.doClick();return null;});count(0);}
 static void open()throws Exception{Launcher.menu();edt(()->{for(int i=0;i<Launcher.adapters.getItemCount();i++)if(Launcher.adapters.getItemAt(i).contains("127.0.0.1"))Launcher.adapters.setSelectedIndex(i);return null;});}
 public static void main(String[] args)throws Exception{
  images=Path.of(args[0]);Files.createDirectories(images);DesktopMain.main(new String[0]);if(Launcher.TEST_MODE)Launcher.testDialogHandler=(t,c,i,confirmation)->JOptionPane.OK_OPTION;
  edt(()->{for(int i=0;i<Launcher.adapters.getItemCount();i++)if(Launcher.adapters.getItemAt(i).contains("127.0.0.1"))Launcher.adapters.setSelectedIndex(i);return null;});
  try{
   count(0);image("04_Launcher_0");check(Launcher.DEVELOPMENT,"shared approved Launcher in development mode");
   if(args.length>1&&args[1].equals("crash")){Launcher.start("A","127.0.0.1");System.out.println("CRASH_READY");Thread.sleep(120000);return;}
   // Close/reopen same Swing view. This is component lifecycle, not native mouse/F6 GUI evidence.
   for(int i=0;i<Math.max(20,Integer.getInteger("lan.transfer.test.viewCycles",20));i++){
    CountDownLatch closed=new CountDownLatch(1);edt(()->{Launcher.frame.addWindowListener(new WindowAdapter(){public void windowClosed(WindowEvent e){closed.countDown();}});Launcher.frame.dispose();return null;});
    check(closed.await(5,TimeUnit.SECONDS),"windowClosed latch "+i);open();count(0);check(Launcher.monitor!=null&&!Launcher.monitor.isShutdown(),"reopened monitor "+i);
   }
   try(ServerSocket foreign=new ServerSocket(Launcher.port("A"))){
    edt(()->{Launcher.primary.get("A").doClick();return null;});waitFor(()->!Launcher.BUSY.get());
    check(!Launcher.running("A")&&!foreign.isClosed()&&Launcher.errors.containsKey("A"),"port conflict preserves foreign listener");image("Port_Conflict");
   }
   String[] subsets={"A","B","R","AB","AR","BR","ABR"};
   for(String group:subsets){int active=0;for(char r:group.toCharArray()){edt(()->{Launcher.primary.get(""+r).doClick();return null;});count(++active);}count(group.length());check(group.chars().allMatch(r->Launcher.running(""+(char)r)),"subset "+group);if(group.equals("A"))image("06_Launcher_A");if(group.equals("AB"))image("07_Launcher_AB");if(group.equals("ABR"))image("08_Launcher_ABR");stopAll();}
   for(int i=0;i<10;i++){
    edt(()->{Launcher.all.doClick();Launcher.all.doClick();Launcher.all.doClick();return null;});count(3);
    check(Launcher.running("A")&&Launcher.running("B")&&Launcher.running("R"),"A/B/R cycle "+i);
    edt(()->{confirm(false);Launcher.stopAll.doClick();return null;});count(3);check(Launcher.running("A"),"cancel stop preserves node "+i);
    stopAll();
   }
   edt(()->{Launcher.all.doClick();return null;});count(3);
   // Explicit administrative open action; browser suppressed by test environment, no automatic tabs.
   edt(()->{Launcher.details.get("A").doClick();return null;});waitFor(()->!Launcher.BUSY.get());
   check(Launcher.running("A"),"open administration action preserves node");
   // Stop each node and restart it through the shared UI controls.
   for(String role:new String[]{"A","B","R"}){
    edt(()->{confirm(true);Launcher.stops.get(role).doClick();return null;});count(2);
    edt(()->{Launcher.primary.get(role).doClick();return null;});count(3);check(Launcher.running(role),"restart role "+role);
   }
   stopAll();image("22_Stopped");
   // HTTP learning is an explicit separate role and port.
   Launcher.start("LAB_A","127.0.0.1");check(Launcher.running("LAB_A")&&Launcher.port("LAB_A")!=Launcher.port("A"),"explicit isolated HTTP learning role");Launcher.stop("LAB_A");
   System.out.println("COMPONENT LIFECYCLE PASSED ("+checks+" checks)");
  }finally{
   for(String role:Launcher.ROLES)try{Launcher.stop(role);}catch(Exception e){e.printStackTrace();}
   edt(()->{Launcher.frame.dispose();return null;});
  }
 }
}
