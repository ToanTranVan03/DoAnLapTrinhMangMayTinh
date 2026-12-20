import javax.swing.*;
import java.lang.management.*;
import java.util.concurrent.*;
public class LauncherLifecycleTest {
 public static void main(String[] args)throws Exception{
  var memory=ManagementFactory.getMemoryMXBean();
  var threads=ManagementFactory.getThreadMXBean();
  var cpu=(com.sun.management.OperatingSystemMXBean)ManagementFactory.getOperatingSystemMXBean();
  JFrame previous=null;
  for(int i=0;i<20;i++){
   Launcher.environment();Launcher.menu();
   if(Launcher.frame==previous||!Launcher.frame.isDisplayable())throw new AssertionError("window not recreated");
   Thread.sleep(180);
   previous=Launcher.frame;
   SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());
   if(!Launcher.monitor.awaitTermination(3,TimeUnit.SECONDS))throw new AssertionError("monitor did not terminate");
   for(int j=0;j<30&&Launcher.uiLock.isValid();j++)Thread.sleep(20);
   if(Launcher.uiLock.isValid()||Launcher.animation.isRunning())throw new AssertionError("UI resource retained");
   System.out.println("CYCLE "+i+" HEAP "+memory.getHeapMemoryUsage().getUsed()+" THREADS "+threads.getThreadCount()+" CPU "+cpu.getProcessCpuTime());
  }
  System.out.println("PASS 20 final-source lifecycle cycles");
 }
}
