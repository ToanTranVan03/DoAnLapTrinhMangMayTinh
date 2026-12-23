package vn.doan.laptrinhmang;

import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.io.IOException;
import java.net.URLClassLoader;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import javax.swing.JFrame;
import javax.swing.SwingUtilities;
import javax.tools.ToolProvider;
import static java.nio.file.StandardOpenOption.*;

/** IDE entry point: compile the approved shared Launcher, never duplicate its node logic. */
public final class DesktopMain {
    private static URLClassLoader launcherLoader; // Retained for Swing's lifetime.
    public static Path projectRoot(Path start) throws IOException {
        for(Path p=start.toAbsolutePath().normalize();p!=null;p=p.getParent())
            if(Files.isRegularFile(p.resolve("pom.xml"))&&Files.isRegularFile(p.resolve("tools/portable-final/Launcher.java")))return p;
        throw new IOException("Không tìm thấy project. Run Project từ thư mục chứa pom.xml.");
    }
    /** Resolve through existing ancestors so a junction cannot put durable state in target. */
    static Path physicalPath(Path path) throws IOException {
        Path absolute=path.toAbsolutePath().normalize(), ancestor=absolute;
        while(ancestor!=null&&!Files.exists(ancestor))ancestor=ancestor.getParent();
        return ancestor==null?absolute:ancestor.toRealPath().resolve(ancestor.relativize(absolute)).normalize();
    }
    static Path dataRoot(Path project) throws IOException {
        Path root=Path.of(System.getProperty("lan.transfer.dev.root",project.resolve("app-state/desktop").toString()));
        if(!root.isAbsolute())root=project.resolve(root);
        root=root.toAbsolutePath().normalize();
        Path physical=physicalPath(root);
        if(physical.startsWith(physicalPath(project.resolve("target")))||physical.startsWith(physicalPath(project.resolve(".build"))))
            throw new IOException("Dữ liệu Launcher phải nằm ngoài target và .build; chọn app-state/desktop hoặc thư mục bền vững khác.");
        Path legacy=project.resolve("target/desktop");
        if(physical.equals(physicalPath(project.resolve("app-state/desktop")))&&Files.isDirectory(legacy.resolve("data"))&&!Files.exists(root.resolve("data")))
            throw new IOException("Còn dữ liệu tại target/desktop. Hãy sao lưu và di chuyển có kiểm chứng trước khi chạy; không tạo database trống thay thế.");
        return root;
    }
    static Path runningProject() throws IOException {
        String explicit=System.getProperty("lan.transfer.project");
        if(explicit!=null)return projectRoot(Path.of(explicit));
        try{return projectRoot(Path.of(System.getProperty("user.dir")));}
        catch(IOException absent){
            try{return projectRoot(Path.of(DesktopMain.class.getProtectionDomain().getCodeSource().getLocation().toURI()));}
            catch(Exception fallback){absent.addSuppressed(fallback);throw absent;}
        }
    }
    private static void watchBootstrap() {
        long pid=Long.getLong("lan.transfer.bootstrap.pid",-1),start=Long.getLong("lan.transfer.bootstrap.start",-1);
        if(pid<1||start<0)return;
        Thread watcher=new Thread(()->{
            try{
                while(ProcessHandle.of(pid).flatMap(p->p.info().startInstant()).map(t->t.toEpochMilli()==start).orElse(false))Thread.sleep(400);
                // NetBeans cancellation may terminate PowerShell rather than this JVM.
                // Exiting here lets the shared supervisor reclaim only this UI's owned nodes.
                System.exit(0);
            }catch(InterruptedException e){Thread.currentThread().interrupt();}
        },"desktop-bootstrap-owner");
        watcher.setDaemon(true);watcher.start();
    }
    public static void main(String[] args) throws Exception {
        watchBootstrap();
        Path project=runningProject();
        Path source=project.resolve("tools/portable-final/Launcher.java");
        Path root=dataRoot(project);
        Path output=project.resolve("target/desktop-classes");Files.createDirectories(output);
        Files.createDirectories(root);Files.createDirectories(root.resolve("state"));
        var compiler=ToolProvider.getSystemJavaCompiler();
        if(compiler==null||Runtime.version().feature()<21)throw new IOException("Run Project cần JDK 21 trở lên, không dùng JRE.");
        // Incremental shared-source compilation. No runtime copy, test JAR or shell command.
        String fingerprint=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(source)));
        Path stamp=output.resolve("launcher.sha256");
        try(var channel=FileChannel.open(output.resolve("compile.lock"),CREATE,WRITE);var lock=channel.lock()){
            if(!Files.isRegularFile(output.resolve("Launcher.class"))||!Files.exists(stamp)||!Files.readString(stamp).equals(fingerprint)){
                int exit=compiler.run(null,System.out,System.err,"--release","21","-encoding","UTF-8","-d",output.toString(),source.toString());
                if(exit!=0)throw new IOException("Biên dịch Launcher thất bại; xem Output NetBeans.");
                Files.writeString(stamp,fingerprint,StandardCharsets.UTF_8,CREATE,TRUNCATE_EXISTING);
            }
        }
        try(var channel=FileChannel.open(root.resolve("state/setup.lock"),CREATE,WRITE);var lock=channel.lock()){
            Path guide=project.resolve("tools/portable-final/HUONG_DAN_NHANH.html"),dest=root.resolve("HUONG_DAN_NHANH.html");
            if(!Files.exists(dest)||Files.mismatch(guide,dest)!=-1)Files.copy(guide,dest,StandardCopyOption.REPLACE_EXISTING);
        }
        System.setProperty("lan.transfer.development","true");System.setProperty("lan.transfer.root",root.toString());
        String classpath=System.getProperty("java.class.path")+java.io.File.pathSeparator+output;
        // Maven supplies absolute classpath entries; avoid relative entries changing with child cwd.
        classpath=java.util.Arrays.stream(classpath.split(java.util.regex.Pattern.quote(java.io.File.pathSeparator)))
            .map(p->Path.of(p).toAbsolutePath().normalize().toString()).collect(java.util.stream.Collectors.joining(java.io.File.pathSeparator));
        System.setProperty("lan.transfer.classpath",classpath);
        launcherLoader=new URLClassLoader(new java.net.URL[]{output.toUri().toURL()},DesktopMain.class.getClassLoader());
        Class<?> launcher=Class.forName("Launcher",true,launcherLoader);
        System.out.println("LAN Transfer Pro — Nhóm 6 — Launcher từ source hiện tại");
        System.out.println("Project: "+project+" | Data: "+root.resolve("data"));
        // Optional CLI actions use exactly the same supervisor as the UI, useful for repeatable testing.
        launcher.getMethod("main",String[].class).invoke(null,(Object)(args.length==0?new String[]{"menu"}:args));
        if(args.length>0&&(args[0].equals("start")||args[0].equals("learn"))){
            long pid=ProcessHandle.current().pid(),start=ProcessHandle.current().info().startInstant().orElseThrow().toEpochMilli();
            Files.writeString(root.resolve("state/detached-"+pid+"-"+start),"Explicit CLI start: supervisor remains managed",StandardCharsets.UTF_8);
        }
        if(args.length==0){
            var field=launcher.getDeclaredField("frame");field.setAccessible(true);JFrame frame=(JFrame)field.get(null);
            if(frame!=null)SwingUtilities.invokeAndWait(()->frame.addWindowListener(new WindowAdapter(){
                @Override public void windowClosed(WindowEvent event){
                    long pid=ProcessHandle.current().pid();long start=ProcessHandle.current().info().startInstant().orElseThrow().toEpochMilli();
                    try{Files.writeString(root.resolve("state/detached-"+pid+"-"+start),"Intentional Launcher close: supervisors remain managed",StandardCharsets.UTF_8);}
                    catch(IOException e){System.err.println("Không lưu được lựa chọn giữ node: "+e.getMessage());}
                }
            }));
        }
    }
}
