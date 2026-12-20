import javax.swing.*;
import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.net.ServerSocket;
import java.nio.file.*;
import java.util.concurrent.*;
import javax.imageio.ImageIO;

public class LauncherVisualTest {
    static int assertions;
    static void check(boolean condition,String name) {
        if(!condition)throw new AssertionError(name);
        assertions++;System.out.println("PASS "+name);
    }
    static <T> T edt(Callable<T> task)throws Exception {
        FutureTask<T> future=new FutureTask<>(task);
        SwingUtilities.invokeAndWait(future);return future.get();
    }
    static void paint(Component component,String name)throws Exception {
        BufferedImage image=new BufferedImage(component.getWidth(),component.getHeight(),BufferedImage.TYPE_INT_RGB);
        Graphics2D graphics=image.createGraphics();component.paint(graphics);graphics.dispose();
        ImageIO.write(image,"png",Path.of("visual-"+name+".png").toFile());
    }
    static void settle()throws Exception {
        for(int i=0;i<100&&Launcher.BUSY.get();i++)Thread.sleep(150);
        check(!Launcher.BUSY.get(),"worker released");
    }
    static void count(int value)throws Exception {
        for(int i=0;i<80;i++){
            if(edt(()->Launcher.count.getText().replace(" ","").startsWith(value+"/3")))return;
            Thread.sleep(200);
        }
        throw new AssertionError("counter "+value);
    }
    static void click(AbstractButton button)throws Exception {
        for(int i=0;i<80;i++){
            if(edt(button::isEnabled)){edt(()->{button.doClick(0);return null;});settle();return;}
            Thread.sleep(200);
        }
        throw new AssertionError("disabled "+button.getText());
    }
    static void paneValue(Container container,int value) {
        for(Component component:container.getComponents()){
            if(component instanceof JOptionPane pane)pane.setValue(value);
            else if(component instanceof Container child)paneValue(child,value);
        }
    }
    static void answer(int value,String name)throws Exception {
        edt(()->{
            javax.swing.Timer timer=new javax.swing.Timer(100,event->{
                for(Window window:Window.getWindows()){
                    if(window instanceof JDialog dialog&&dialog.isShowing()){
                        try{paint(dialog,name);}catch(Exception ex){throw new RuntimeException(ex);}
                        paneValue(dialog,value);((javax.swing.Timer)event.getSource()).stop();
                    }
                }
            });
            timer.start();return null;
        });
    }
    public static void main(String[] args)throws Exception {
        Launcher.environment();Launcher.menu();
        try{
            count(0);
            edt(()->{
                check(Launcher.FONT.equals("Segoe UI"),"real Segoe UI available");
                check(Launcher.all.getFont().canDisplayUpTo("Đồ án lập trình mạng – Nhóm 6")==-1,"Vietnamese font glyphs");
                check(Launcher.all.getIcon()!=null,"play icon attached");
                check(Launcher.adapters.getUI() instanceof Launcher.ModernComboUI,"custom combo UI");
                check(Launcher.labels.get("A").getWidth()<160,"content-sized badge");
                check(!Launcher.stops.get("A").isVisible(),"idle stop hidden");
                check(!Launcher.stopAll.isEnabled(),"stop all disabled idle");
                check(Launcher.all.getHeight()>=40,"primary action height");
                paint(Launcher.frame,"idle");
                return null;
            });
            for(int i=0;i<Launcher.adapters.getItemCount();i++){
                final int index=i;
                edt(()->{Launcher.adapters.setSelectedIndex(index);return null;});
                String bind=edt(Launcher::selectedBind);
                check(bind.matches("[0-9.]+"),"adapter "+i+" real IPv4 selection");
            }
            edt(()->{Launcher.adapters.setSelectedIndex(0);return null;});
            edt(()->{
                javax.swing.Timer shot=new javax.swing.Timer(100,event->{
                    try{
                        check(Launcher.pending.containsKey("A"),"real pending state");
                        check(Launcher.animation.isRunning(),"loading timer active");
                        paint(Launcher.frame,"loading");
                    }catch(Exception ex){throw new RuntimeException(ex);}
                    ((javax.swing.Timer)event.getSource()).stop();
                });
                shot.start();Launcher.primary.get("A").doClick(0);
                Launcher.primary.get("A").doClick(0);
                return null;
            });
            settle();count(1);
            edt(()->{check(!Launcher.animation.isRunning(),"loading timer stopped");
                check(!Launcher.adapters.isEnabled(),"live bind selection locked");
                check(Launcher.primary.get("A").getBackground().equals(Launcher.TEAL),"admin button teal");
                check(Launcher.stops.get("A").getForeground().equals(Launcher.RED),"stop action red");
                paint(Launcher.frame,"A");return null;});
            click(Launcher.primary.get("B"));count(2);
            edt(()->{paint(Launcher.frame,"AB");return null;});
            click(Launcher.all);count(3);
            edt(()->{paint(Launcher.frame,"ABR");return null;});
            answer(JOptionPane.CANCEL_OPTION,"cancel-stop");click(Launcher.stopAll);count(3);
            check(Launcher.running("A"),"cancel retains node");
            answer(JOptionPane.OK_OPTION,"confirm-stop-A");click(Launcher.stops.get("A"));count(2);
            edt(()->{paint(Launcher.frame,"stop-A");return null;});
            answer(JOptionPane.OK_OPTION,"confirm-stop-all");click(Launcher.stopAll);count(0);
            try(ServerSocket occupied=new ServerSocket(Launcher.port("A"))){
                click(Launcher.primary.get("A"));Thread.sleep(400);
                edt(()->{check(Launcher.details.get("A").isVisible(),"error details visible");paint(Launcher.frame,"error");return null;});
                answer(JOptionPane.OK_OPTION,"error-detail");click(Launcher.details.get("A"));
            }
            click(Launcher.primary.get("A"));count(1);
            Path active=Launcher.state("A").resolve("active");
            check(Files.exists(active),"owner generation exists");
            answer(JOptionPane.CANCEL_OPTION,"close-cancel");
            edt(()->{Launcher.frame.dispatchEvent(new WindowEvent(Launcher.frame,WindowEvent.WINDOW_CLOSING));return null;});
            check(edt(()->Launcher.frame.isDisplayable()),"X cancel retains window");
            answer(JOptionPane.OK_OPTION,"close-confirm");
            edt(()->{Launcher.frame.dispatchEvent(new WindowEvent(Launcher.frame,WindowEvent.WINDOW_CLOSING));return null;});
            Thread.sleep(250);check(Launcher.running("A"),"X close preserves node");
            Launcher.menu();count(1);
            check(!Launcher.animation.isRunning(),"reopened monitor no idle spinner");
            Launcher.stop("A");count(0);
            Path downloads=Launcher.downloadDirectory("R");
            check(Files.isDirectory(downloads),"missing downloads created");
            check(downloads.equals(Launcher.ROOT.toRealPath().resolve("data/R/downloads")),"downloads canonical role path");
            Path stale=Launcher.state("A").resolve("pid.txt");
            Files.writeString(stale,""+ProcessHandle.current().pid());
            Files.writeString(active,java.util.UUID.randomUUID().toString());
            Launcher.stop("A");
            check(ProcessHandle.current().isAlive(),"stale PID cannot stop arbitrary JVM");
            System.out.println("TOTAL "+assertions);
        }finally{
            for(String role:Launcher.ROLES)try{Launcher.stop(role);}catch(Exception ignored){}
            edt(()->{Launcher.frame.dispose();return null;});
        }
    }
}
