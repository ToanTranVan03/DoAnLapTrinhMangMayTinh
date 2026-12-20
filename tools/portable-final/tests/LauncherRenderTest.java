import java.awt.*;import java.awt.image.*;import java.nio.file.*;import javax.swing.*;import javax.imageio.*;import java.util.*;
/** Prints actual Swing components offscreen. Size/DPI cases are simulations, not native screenshots. */
public class LauncherRenderTest {
 public static void main(String[] args)throws Exception{
  Launcher.menu();Path output=Path.of(args[0]);Files.createDirectories(output.getParent());
  try{SwingUtilities.invokeAndWait(()->{try{
   JFrame f=Launcher.frame;f.validate();double scale=Double.parseDouble(args.length>1?args[1]:"1");
   var content=f.getContentPane();var image=new BufferedImage((int)Math.ceil(content.getWidth()*scale),(int)Math.ceil(content.getHeight()*scale),BufferedImage.TYPE_INT_RGB);Graphics2D g=image.createGraphics();g.scale(scale,scale);content.printAll(g);g.dispose();
   var colors=new java.util.HashSet<Integer>();for(int y=0;y<image.getHeight();y+=13)for(int x=0;x<image.getWidth();x+=13)colors.add(image.getRGB(x,y));if(colors.size()<4)throw new AssertionError("Blank component render");ImageIO.write(image,"png",output.toFile());
   var bounds=System.getProperty("lan.transfer.test.bounds","1920x1080").split("x");if(f.getWidth()>Integer.parseInt(bounds[0])+1||f.getHeight()>Integer.parseInt(bounds[1])+1)throw new AssertionError("Window exceeds simulated work area");
   for(JButton b:new JButton[]{Launcher.all,Launcher.openAll}){
    if(b.getText()==null||b.getIcon()==null||b.getWidth()<b.getPreferredSize().width-2)throw new AssertionError("Clipped action: "+b.getText()+" actual="+b.getWidth()+" preferred="+b.getPreferredSize().width);
    if(b.getInputMap(JComponent.WHEN_FOCUSED).get(KeyStroke.getKeyStroke("pressed ENTER"))==null)throw new AssertionError("Enter mapping missing");
   }
   System.out.println("RENDER PASS "+f.getWidth()+"x"+f.getHeight()+" scale="+scale+" test-hidden="+!f.isVisible());
  }catch(Exception e){throw new RuntimeException(e);}});}finally{SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}
 }
}
