import javax.swing.*;import java.awt.*;import java.awt.image.*;import javax.imageio.*;import java.nio.file.*;
public class DialogChecks {
 static JButton find(Container c,String text){for(Component x:c.getComponents()){if(x instanceof JButton b&&b.getText().contains(text))return b;if(x instanceof Container n){JButton b=find(n,text);if(b!=null)return b;}}return null;}
 static void saveDialog(String name){new javax.swing.Timer(400,e->{for(Window w:Window.getWindows())if(w instanceof JDialog d&&d.isShowing()){try{var im=new BufferedImage(d.getWidth(),d.getHeight(),1);var g=im.createGraphics();d.paint(g);g.dispose();ImageIO.write(im,"png",Path.of("dialog-"+name+".png").toFile());System.out.println("PASS dialog "+name);}catch(Exception ex){throw new RuntimeException(ex);}d.dispose();((javax.swing.Timer)e.getSource()).stop();}}).start();}
 public static void main(String[] args)throws Exception{
 Launcher.environment();Launcher.menu();Thread.sleep(2400);
 try{
 for(String[] test:new String[][]{{"Xem IPv4","network"},{"HTTP","http"},{"Tệp","downloads-cancel"},{"Hướng dẫn","missing-guide"},{"Đóng Launcher","close-cancel"}}){
 SwingUtilities.invokeAndWait(()->{saveDialog(test[1]);JButton b=find(Launcher.frame,test[0]);if(b==null)throw new AssertionError(test[0]);b.doClick();});Thread.sleep(1200);
 }
 }finally{SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}
 }}
