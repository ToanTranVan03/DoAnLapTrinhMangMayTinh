import javax.swing.*;
import java.awt.*;
import java.nio.file.*;
import java.util.concurrent.*;
import javax.imageio.*;
public class LauncherLayoutTest {
 static int errors;
 static <T>T edt(Callable<T> task)throws Exception{FutureTask<T> f=new FutureTask<>(task);SwingUtilities.invokeAndWait(f);return f.get();}
 static void audit(Component component){
  if(!component.isVisible())return;
  String text=null;Icon icon=null;Insets insets=null;
  if(component instanceof JLabel label){text=label.getText();icon=label.getIcon();insets=label.getInsets();}
  if(component instanceof AbstractButton button){text=button.getText();icon=button.getIcon();insets=button.getInsets();}
  if(text!=null&&!text.isEmpty()&&component.getWidth()>0&&SwingUtilities.getAncestorOfClass(JComboBox.class,component)==null){
   int needed=component.getFontMetrics(component.getFont()).stringWidth(text)+insets.left+insets.right;
   if(icon!=null)needed+=icon.getIconWidth()+(component instanceof JLabel label?label.getIconTextGap():((AbstractButton)component).getIconTextGap());
   if(needed>component.getWidth()+2){errors++;System.out.println("CLIP "+text+" need="+needed+" width="+component.getWidth());}
  }
  if(component instanceof Container container)for(Component child:container.getComponents())audit(child);
 }
 public static void main(String[] args)throws Exception{
  Launcher.environment();Launcher.menu();Thread.sleep(1800);
  try{
   double scale=Double.parseDouble(args[0]);
   int[][] screens={{1280,720},{1366,768},{1536,864},{1600,900},{1920,1080},{2560,1440}};
   for(int[] screen:screens){
    int width=(int)(screen[0]/scale),height=(int)((screen[1]-40)/scale);
    edt(()->{Launcher.frame.setMinimumSize(new Dimension(Math.min(850,width),Math.min(460,height)));
     Launcher.frame.setSize(Math.min(1120,width),Math.min(724,height));return null;});
    Thread.sleep(300);
    edt(()->{
     JScrollPane scroll=(JScrollPane)Launcher.frame.getContentPane();
     audit(scroll);
     if(scroll.getHorizontalScrollBar().isVisible()){errors++;System.out.println("HORIZONTAL "+screen[0]+" scale "+scale);}
     scroll.getVerticalScrollBar().setValue(scroll.getVerticalScrollBar().getMaximum());
     return null;
    });
    Thread.sleep(100);
    edt(()->{
     JScrollPane scroll=(JScrollPane)Launcher.frame.getContentPane();
     Container root=(Container)scroll.getViewport().getView();
     Component footer=((BorderLayout)root.getLayout()).getLayoutComponent(BorderLayout.SOUTH);
     Rectangle visible=scroll.getViewport().getViewRect();
     if(!visible.intersects(footer.getBounds())){errors++;System.out.println("FOOTER UNREACHABLE");}
     if(screen[0]==1366||screen[0]==1920){
      var image=new java.awt.image.BufferedImage(Launcher.frame.getWidth(),Launcher.frame.getHeight(),1);
      var g=image.createGraphics();Launcher.frame.paint(g);g.dispose();
      ImageIO.write(image,"png",Path.of("layout-"+screen[0]+"-"+args[0]+".png").toFile());
     }
     System.out.println("CASE "+screen[0]+"x"+screen[1]+" scale="+scale+" window="+Launcher.frame.getSize()+" vertical="+scroll.getVerticalScrollBar().isVisible());
     return null;
    });
   }
   if(errors>0)throw new AssertionError("layout failures "+errors);
   System.out.println("PASS layout 6 cases scale "+scale);
  }finally{edt(()->{Launcher.frame.dispose();return null;});}
 }
}
