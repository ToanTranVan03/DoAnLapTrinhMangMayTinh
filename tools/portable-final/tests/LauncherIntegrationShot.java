import javax.swing.*;
import java.awt.*;
import java.nio.file.*;
import java.util.concurrent.*;
import javax.imageio.*;
public class LauncherIntegrationShot {
 static <T>T edt(Callable<T> task)throws Exception{FutureTask<T> f=new FutureTask<>(task);SwingUtilities.invokeAndWait(f);return f.get();}
 public static void main(String[] args)throws Exception{
  Path out=Path.of(args[0]);
  Launcher.environment();Launcher.menu();
  try{
   if(Toolkit.getDefaultToolkit().getScreenSize().width<1920)throw new IllegalStateException("Full HD desktop required");
   edt(()->{Launcher.frame.setBounds(0,50,960,724);Launcher.frame.setAlwaysOnTop(true);Launcher.frame.toFront();return null;});
   boolean ready=false;
   for(int i=0;i<100;i++){
    if(edt(()->Launcher.count.getText().replace(" ","").startsWith("3/3"))){ready=true;break;}
    Thread.sleep(100);
   }
   if(!ready)throw new AssertionError("A/B/R not ready");
   Files.writeString(out.resolve("launcher-ready.flag"),"ready");
   for(int i=0;i<200&&!Files.exists(out.resolve("capture-ready.flag"));i++)Thread.sleep(100);
   if(!Files.exists(out.resolve("capture-ready.flag")))throw new IllegalStateException("Chrome foreground not verified");
   Thread.sleep(250);
   Robot robot=new Robot();
   ImageIO.write(robot.createScreenCapture(new Rectangle(0,50,1920,724)),"png",out.resolve("native-integration.png").toFile());
   System.out.println("PASS native Launcher and Dashboard capture");
  }finally{edt(()->{Launcher.frame.setAlwaysOnTop(false);Launcher.frame.dispose();return null;});}
 }
}
