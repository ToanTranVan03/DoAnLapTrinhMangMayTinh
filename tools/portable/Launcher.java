import java.io.*;
import java.net.*;
import java.net.http.*;
import java.time.Duration;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.regex.*;
import static java.nio.file.StandardOpenOption.*;

/** Each supervisor can stop only the Process object that it created. */
public final class Launcher {
    private static final Path ROOT=Path.of("").toAbsolutePath().normalize();
    private static final String JAR_HASH="__JAR_SHA256__";
    private static final String BC_HASH="12d2d3dd82a9ec15e92ec7c7943ee64f6097c6dc12c07e984f1693b77565b9aa";
    private static final int BASE=Integer.parseInt(System.getenv().getOrDefault("LAN_TRANSFER_TEST_BASE","8080"));
    private static Path java(){return ROOT.resolve("runtime/bin/java.exe");}
    private static void out(String text){System.out.println(text);}
    private static void check(boolean value,String message) throws IOException {if(!value)throw new IOException(message);}
    private static String hash(Path path) throws Exception {
        var md=MessageDigest.getInstance("SHA-256");
        try(var in=new DigestInputStream(Files.newInputStream(path),md)){in.transferTo(OutputStream.nullOutputStream());}
        return HexFormat.of().formatHex(md.digest());
    }
    private static void environment() throws Exception {
        check(Runtime.version().feature()>=21,"Cần runtime Java 21 trở lên của bộ chạy.");
        check(Files.isRegularFile(java()),"Hãy giải nén toàn bộ ZIP trước khi chạy.");
        check(Files.isRegularFile(ROOT.resolve("runtime/bin/keytool.exe")),"Thiếu công cụ tạo danh tính trong runtime.");
        check(hash(ROOT.resolve("lan-transfer.jar")).equals(JAR_HASH),"JAR không khớp phiên bản. Hãy giải nén lại ZIP chính thức.");
        check(hash(ROOT.resolve("lib/bcprov-jdk18on-1.87.jar")).equals(BC_HASH),"Thư viện J-PAKE không hợp lệ.");
        check(Files.isWritable(ROOT),"Hãy đặt ứng dụng trong thư mục cá nhân có quyền ghi.");
        check(BASE>=1024 && BASE<=40000,"Cổng nền thử nghiệm không hợp lệ.");
    }
    private static void probe(int port,boolean udp) throws IOException {
        try(var socket=new ServerSocket()){
            socket.setReuseAddress(false);socket.bind(new InetSocketAddress("0.0.0.0",port));
        }catch(IOException busy){throw new IOException("Cổng TCP "+port+" đang được dùng. Hãy dừng đúng ứng dụng giữ cổng.");}
        if(udp)try(var socket=new DatagramSocket(null)){
            socket.setReuseAddress(false);socket.bind(new InetSocketAddress("0.0.0.0",port));
        }catch(IOException busy){throw new IOException("Cổng UDP "+port+" đang được dùng.");}
    }
    private static void ips() throws Exception {
        out("Mỗi máy mở quản trị bằng localhost của chính máy đó.");
        for(var adapter:Collections.list(NetworkInterface.getNetworkInterfaces())) {
            if(!adapter.isUp() || adapter.isLoopback() || adapter.isVirtual())continue;
            for(var address:Collections.list(adapter.getInetAddresses()))
                if(address instanceof Inet4Address && address.isSiteLocalAddress())
                    out(adapter.getDisplayName()+" · "+address.getHostAddress()+
                            " · HTTPS nguồn A:"+ (BASE+10001)+" · B:"+(BASE+10002));
        }
    }
    private static String token(String url) throws IOException {
        var connection=(HttpURLConnection)URI.create(url+"/").toURL().openConnection(Proxy.NO_PROXY);
        connection.setConnectTimeout(600);connection.setReadTimeout(1500);
        try(var in=connection.getInputStream()){
            String page=new String(in.readNBytes(300000),StandardCharsets.UTF_8);
            var match=Pattern.compile("const TOKEN = \"([^\"]+)\"").matcher(page);
            if(!match.find())throw new IOException("Chưa có giao diện quản trị");return match.group(1);
        }finally{connection.disconnect();}
    }
    private static void halt(Process child,String url,String token) {
        if(!child.isAlive())return;
        try {
            try(var client=HttpClient.newBuilder().connectTimeout(Duration.ofMillis(700)).build()){
                var request=HttpRequest.newBuilder(URI.create(url+"/api/launcher/stop")).timeout(Duration.ofMillis(2000))
                        .header("X-Lan-Token",token).header("Origin",url).POST(HttpRequest.BodyPublishers.noBody()).build();
                client.send(request,HttpResponse.BodyHandlers.discarding());
            }
            if(child.waitFor(8,TimeUnit.SECONDS))return;
        }catch(Exception unavailable){/* The fallback still references only this owned child. */}
        child.destroy();
        try{if(!child.waitFor(4,TimeUnit.SECONDS))child.destroyForcibly();}
        catch(InterruptedException interrupted){Thread.currentThread().interrupt();}
    }
    private static void stop(String role) throws Exception {
        Path dir=ROOT.resolve("state").resolve(role),active=dir.resolve("active");
        if(!Files.exists(active)){out(role+": không có phiên đang quản lý.");return;}
        String key=UUID.fromString(Files.readString(active)).toString();
        Files.writeString(dir.resolve("stop-"+key),key,CREATE,TRUNCATE_EXISTING);
        for(int i=0;i<100;i++){
            if(!Files.exists(active)||!Files.readString(active).equals(key)){out("Đã dừng "+role);return;}
            Thread.sleep(150);
        }
        throw new IOException("Phiên "+role+" chưa trả lời. Giữ nguyên các tiến trình Java khác và kiểm tra cửa sổ START.");
    }
    private static void start(String role,boolean learning) throws Exception {
        int index="ABR".indexOf(role);
        check(index>=0 && role.length()==1,"Vai trò không hợp lệ.");
        int port=BASE+index+1+(learning?11000:0);
        String stateRole=learning?"LAB_"+role:role;
        Path dir=ROOT.resolve("state").resolve(stateRole);
        Files.createDirectories(dir);
        try(var channel=FileChannel.open(dir.resolve("owner.lock"),CREATE,WRITE);var lock=channel.tryLock()){
            check(lock!=null,"Vai trò "+stateRole+" đang chạy trong bộ này.");
            probe(port,false);
            if(!learning){probe(port+10000,true);probe(port+20000,false);}
            Path data=ROOT.resolve("data").resolve(stateRole);Files.createDirectories(data);
            var command=new ArrayList<>(List.of(java().toString(),"-Dstdout.encoding=UTF-8","-Dstderr.encoding=UTF-8",
                    "-jar","lan-transfer.jar","--port",Integer.toString(port),
                    "--bind",learning?"127.0.0.1":"0.0.0.0","--data","data/"+stateRole));
            if(!learning)command.addAll(List.of("--auto-secure","true"));
            Process child=new ProcessBuilder(command).directory(ROOT.toFile()).inheritIO().start();
            String url="http://127.0.0.1:"+port,key=UUID.randomUUID().toString();
            String[] secret={""};
            var hook=new Thread(()->halt(child,url,secret[0]));
            Runtime.getRuntime().addShutdownHook(hook);
            Path active=dir.resolve("active"),stop=dir.resolve("stop-"+key);
            try {
                for(int i=0;i<100 && child.isAlive();i++){
                    try{secret[0]=token(url);break;}catch(IOException pending){Thread.sleep(250);}
                }
                check(!secret[0].isEmpty() && child.isAlive(),"Node chưa sẵn sàng; xem lỗi phía trên.");
                Files.writeString(active,key,CREATE,TRUNCATE_EXISTING);
                out("LAN Transfer Pro – Nhóm 6 · "+stateRole+" · SẴN SÀNG");
                out("Mở "+url+" · Giữ cửa sổ này mở; dùng STOP tương ứng để dừng.");
                if(learning)out("CHẾ ĐỘ HỌC TẬP HTTP · chỉ loopback và dữ liệu mẫu, không có tự hạ cấp từ chế độ bảo mật.");
                else out("Mạng truyền tệp HTTPS/mTLS · ghép nối J-PAKE bằng mã 6 số.");
                ips();
                if(!"1".equals(System.getenv("LAN_TRANSFER_NO_BROWSER")))
                    try{new ProcessBuilder(Path.of(System.getenv("SystemRoot"),"System32","rundll32.exe").toString(),
                            "url.dll,FileProtocolHandler",url).start();}
                    catch(IOException noBrowser){out("Hãy mở trình duyệt và nhập "+url);}
                while(child.isAlive()&&!Files.exists(stop))Thread.sleep(250);
            }finally{
                halt(child,url,secret[0]);
                if(!child.isAlive()){Files.deleteIfExists(active);Files.deleteIfExists(stop);}
                Runtime.getRuntime().removeShutdownHook(hook);
            }
        }
    }
    public static void main(String[] args) {
        try {
            check(args.length>0,"Chọn script START, STOP hoặc CHECK_ENVIRONMENT.");
            environment();
            switch(args[0]){
                case "start" -> start(args[1],false);
                case "learn" -> start(args.length>1?args[1]:"A",true);
                case "stop" -> stop(args[1]);
                case "stop-all" -> {
                    var failures=new ArrayList<String>();
                    for(String role:List.of("A","B","R","LAB_A","LAB_B","LAB_R"))
                        try{stop(role);}catch(Exception failure){failures.add(failure.getMessage());}
                    if(!failures.isEmpty())throw new IOException(String.join("; ",failures));
                }
                case "ip" -> ips();
                case "check" -> {out("Runtime, JAR và thư viện J-PAKE hợp lệ.");ips();}
                default -> throw new IOException("Thao tác không hợp lệ.");
            }
        }catch(Exception failed){out("LỖI: "+Objects.toString(failed.getMessage(),"Không thể hoàn tất"));System.exit(1);}
    }
}
