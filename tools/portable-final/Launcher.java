import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.time.Duration;
import java.util.*;
import java.util.List;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.regex.*;
import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import javax.swing.border.EmptyBorder;
import static java.nio.file.StandardOpenOption.*;

/** Portable-only supervisor. No process-name/PID killing. Administration stays loopback. */
public final class Launcher {
 static final Path ROOT=Path.of("").toAbsolutePath().normalize();
 static final int BASE=Integer.parseInt(System.getenv().getOrDefault("LAN_TRANSFER_TEST_BASE","8080"));
 static final List<String> ROLES=List.of("A","B","R","LAB_A");
 static final AtomicBoolean BUSY=new AtomicBoolean();
 static JFrame frame;static JTextArea status;static JComboBox<String> adapters;
 static String hash(Path p)throws Exception {var d=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(Files.newInputStream(p),d)){in.transferTo(OutputStream.nullOutputStream());}return HexFormat.of().formatHex(d.digest());}
 static void require(boolean b,String m)throws IOException {if(!b)throw new IOException(m);}
 static Path java(boolean background){return ROOT.resolve("runtime/bin/"+(background?"javaw.exe":"java.exe"));}
 static void environment()throws Exception {
  require(Runtime.version().feature()==21,"Bộ chạy cần Java 21 tích hợp. Hãy giải nén đầy đủ ZIP.");
  require(BASE>=1024&&BASE<=35000,"Cổng nền không hợp lệ.");
  require(Files.isRegularFile(java(false))&&Files.isRegularFile(ROOT.resolve("runtime/bin/keytool.exe")),"Thiếu runtime/keytool. Hãy giải nén lại bộ chạy.");
  Path test=null;try{test=Files.createTempFile(ROOT,".write-check-",null);}catch(IOException e){throw new IOException("Không có quyền ghi. Hãy giải nén vào thư mục cá nhân, tránh Program Files và file ZIP đang mở.");}finally{if(test!=null)Files.deleteIfExists(test);}
  // Release file contains only public relative paths and hashes; never executable commands.
  for(String line:Files.readAllLines(ROOT.resolve("app/SHA256SUMS.txt"),StandardCharsets.UTF_8)){
   if(line.isBlank())continue;String[] v=line.split("  ",2);require(v.length==2,"Manifest bản phát hành không hợp lệ.");Path p=ROOT.resolve(v[1]).normalize();
   require(p.startsWith(ROOT)&&Files.isRegularFile(p)&&hash(p).equals(v[0]),"Thành phần không khớp bản phát hành: "+(v.length==2?v[1]:"manifest"));
  }
 }
 static Path state(String r){return ROOT.resolve("state").resolve(r);}
 static int port(String r){return r.startsWith("LAB_")?BASE+11001:BASE+"ABR".indexOf(r)+1;}
 static String url(String r){return "http://127.0.0.1:"+port(r);}
 static void role(String r)throws IOException {require(ROLES.contains(r),"Vai trò không hợp lệ.");}
 static boolean running(String r){
  Path p=state(r).resolve("owner.lock");if(!Files.exists(p))return false;
  try(var c=FileChannel.open(p,WRITE);var lock=c.tryLock()){return lock==null;}catch(OverlappingFileLockException e){return true;}catch(IOException e){return false;}
 }
 static String token(String u)throws IOException {
  var c=(HttpURLConnection)URI.create(u+"/").toURL().openConnection(Proxy.NO_PROXY);c.setConnectTimeout(500);c.setReadTimeout(1500);
  try(var in=c.getInputStream()){String h=new String(in.readNBytes(500000),StandardCharsets.UTF_8);var m=Pattern.compile("const TOKEN = \"([^\"]+)\"").matcher(h);if(!m.find())throw new IOException("Chưa sẵn sàng");return m.group(1);}finally{c.disconnect();}
 }
 static void probe(int p,boolean udp)throws IOException {
  try(var s=new ServerSocket()){s.setReuseAddress(false);s.bind(new InetSocketAddress("0.0.0.0",p));}catch(IOException e){throw new IOException("Cổng TCP "+p+" đang được dùng. Bộ chạy không dừng ứng dụng đang giữ cổng.");}
  if(udp)try(var s=new DatagramSocket(null)){s.setReuseAddress(false);s.bind(new InetSocketAddress("0.0.0.0",p));}catch(IOException e){throw new IOException("Cổng UDP "+p+" đang được dùng.");}
 }
 static void browse(String address){if("1".equals(System.getenv("LAN_TRANSFER_NO_BROWSER")))return;try{Desktop.getDesktop().browse(URI.create(address));}catch(Exception e){System.out.println("Mở trình duyệt: "+address);}}
 static List<String> ips()throws Exception {
  var list=new ArrayList<String>();for(var n:Collections.list(NetworkInterface.getNetworkInterfaces())){
   if(!n.isUp())continue;String name=n.getDisplayName();String lower=name.toLowerCase(Locale.ROOT);boolean virtual=n.isVirtual()||lower.matches(".*(vpn|vmware|virtual|hyper-v|vethernet|tunnel|tap-|tailscale|zerotier).* ".trim());
   for(var a:Collections.list(n.getInetAddresses()))if(a instanceof Inet4Address)list.add((a.isLoopbackAddress()?"Loopback":virtual?"VPN/card ảo":"Wi-Fi/Ethernet")+" | "+a.getHostAddress()+" | "+name);
  }list.sort(Comparator.comparingInt(v->v.startsWith("Wi-Fi")?0:v.startsWith("VPN")?1:2));return list;
 }
 static void halt(Process child,String u,String secret)throws Exception {
  if(!child.isAlive())return;
  try(var client=HttpClient.newBuilder().proxy(new ProxySelector(){public List<Proxy> select(URI uri){return List.of(Proxy.NO_PROXY);}public void connectFailed(URI u,SocketAddress a,IOException e){}}).connectTimeout(Duration.ofSeconds(1)).build()){
   var q=HttpRequest.newBuilder(URI.create(u+"/api/launcher/stop")).timeout(Duration.ofSeconds(5)).header("X-Lan-Token",secret).header("Origin",u).POST(HttpRequest.BodyPublishers.noBody()).build();client.send(q,HttpResponse.BodyHandlers.discarding());
  }
  require(child.waitFor(20,TimeUnit.SECONDS),"Chưa dừng xong. Giữ nguyên dữ liệu và thử STOP lại; không cưỡng bức dừng Java.");
 }
 static void serve(String r,String bind)throws Exception {
  role(r);require(bind.equals("0.0.0.0")||InetAddress.getByName(bind) instanceof Inet4Address,"Địa chỉ IPv4 không hợp lệ.");
  Path dir=state(r);Files.createDirectories(dir);
  try(var c=FileChannel.open(dir.resolve("owner.lock"),CREATE,WRITE);var lock=c.tryLock()){
   require(lock!=null,"Vai trò "+r+" đã được bộ chạy này khởi động.");int p=port(r);probe(p,false);if(!r.startsWith("LAB_")){probe(p+10000,true);probe(p+20000,false);}
   Files.createDirectories(ROOT.resolve("logs"));Files.createDirectories(ROOT.resolve("data/"+r));
   var cmd=new ArrayList<>(List.of(java(false).toString(),"-Xmx512m","-Dstdout.encoding=UTF-8","-Dstderr.encoding=UTF-8","-jar","app/lan-transfer.jar","--port",""+p,"--bind",r.startsWith("LAB_")?"127.0.0.1":bind,"--data","data/"+r));
   if(!r.startsWith("LAB_"))cmd.addAll(List.of("--auto-secure","true"));
   Process child=new ProcessBuilder(cmd).directory(ROOT.toFile()).redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.appendTo(ROOT.resolve("logs/"+r+".log").toFile())).start();
   String secret="",key=UUID.randomUUID().toString();Path active=dir.resolve("active"),stop=dir.resolve("stop-"+key);String failure=null;
   for(int i=0;i<160&&child.isAlive();i++)try{secret=token(url(r));break;}catch(IOException pending){Thread.sleep(250);}
   if(secret.isEmpty())failure="Node "+r+" chưa sẵn sàng. Xem logs/"+r+".log.";
   // Write owner generation only after readiness; never persist administration tokens.
   if(failure==null){Files.writeString(active,key,CREATE,TRUNCATE_EXISTING);Files.deleteIfExists(dir.resolve("error.txt"));System.out.println(r+": SẴN SÀNG "+url(r));browse(url(r));}
   else Files.writeString(dir.resolve("error.txt"),failure,StandardCharsets.UTF_8);
   while(child.isAlive()){
    if(Files.exists(stop)){
     try{halt(child,url(r),secret);}catch(Exception e){Files.writeString(dir.resolve("error.txt"),"Dừng chưa hoàn tất: "+e.getMessage(),StandardCharsets.UTF_8);Files.deleteIfExists(stop);}
    }
    Thread.sleep(150);
   }
   Files.deleteIfExists(active);Files.deleteIfExists(stop);
   if(child.exitValue()!=0){Files.writeString(dir.resolve("error.txt"),"Backend kết thúc với mã "+child.exitValue()+". Xem logs/"+r+".log.",StandardCharsets.UTF_8);throw new IOException("Backend không chạy được.");}
   if(failure!=null)throw new IOException(failure);
  }
 }
 static void start(String r,String bind)throws Exception {
  role(r);if(running(r)){System.out.println(r+": đã chạy, không tạo bản trùng.");return;}
  int p=port(r);probe(p,false);if(!r.startsWith("LAB_")){probe(p+10000,true);probe(p+20000,false);}
  Files.createDirectories(state(r));Files.deleteIfExists(state(r).resolve("error.txt"));Files.createDirectories(ROOT.resolve("logs"));
  Process supervisor=new ProcessBuilder(java(true).toString(),"-Dstdout.encoding=UTF-8","-Dstderr.encoding=UTF-8","-jar","app/launcher.jar","serve",r,bind).directory(ROOT.toFile()).redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.appendTo(ROOT.resolve("logs/supervisor-"+r+".log").toFile())).start();
  for(int i=0;i<200;i++){
   if(Files.exists(state(r).resolve("active"))&&running(r)){System.out.println(r+": SẴN SÀNG "+url(r));return;}
   if(!supervisor.isAlive()){String e=Files.exists(state(r).resolve("error.txt"))?Files.readString(state(r).resolve("error.txt")):"Không khởi động được "+r+"; xem logs/supervisor-"+r+".log";throw new IOException(e);}
   Thread.sleep(250);
  }
  throw new IOException("Đang chờ "+r+" sẵn sàng. Xem trạng thái/log; không bấm mở thêm.");
 }
 static void stop(String r)throws Exception {
  role(r);if(!running(r)){System.out.println(r+": không có tiến trình do bộ này quản lý.");return;}
  Path active=state(r).resolve("active");require(Files.exists(active),r+" đang khởi động, hãy chờ rồi dừng.");String key=UUID.fromString(Files.readString(active)).toString();Files.writeString(state(r).resolve("stop-"+key),key,CREATE,TRUNCATE_EXISTING);
  for(int i=0;i<160;i++){if(!running(r)){System.out.println("Đã dừng "+r+"; dữ liệu được giữ nguyên.");return;}Thread.sleep(200);}
  throw new IOException("Dừng "+r+" chưa hoàn tất. Không dừng cưỡng bức tiến trình khác; xem logs.");
 }
 static Path displayRoot(){try{return ROOT.toRealPath();}catch(IOException e){return ROOT;}}
 static String summary() {
  var out=new StringBuilder();for(String r:ROLES){out.append(r).append("  ").append(running(r)?Files.exists(state(r).resolve("active"))?"ĐANG CHẠY  ":"ĐANG KHỞI ĐỘNG  ":"ĐÃ DỪNG  ").append(url(r));if(!r.startsWith("LAB_"))out.append("  |  HTTPS/mTLS ").append(port(r)+10000).append("  |  Ghép nối ").append(port(r)+20000);out.append('\n');try{Path e=state(r).resolve("error.txt");if(Files.exists(e))out.append("  Lưu ý: ").append(Files.readString(e)).append('\n');}catch(IOException ignored){}}
  out.append("\nQuản trị chỉ mở bằng localhost trên chính máy này.\nDữ liệu: ").append(displayRoot().resolve("data")).append("\nSQLite metadata chưa mã hóa. Không gửi thư mục data cho người khác.");return out.toString();
 }
 static void perform(String name,Callable<Void> work){if(!BUSY.compareAndSet(false,true))return;new Thread(()->{try{work.call();}catch(Exception e){SwingUtilities.invokeLater(()->JOptionPane.showMessageDialog(frame,e.getMessage(),name,JOptionPane.ERROR_MESSAGE));}finally{BUSY.set(false);SwingUtilities.invokeLater(()->status.setText(summary()));}},"launcher-action").start();}
 static String selectedBind(){String s=(String)adapters.getSelectedItem();return s==null||s.startsWith("Tự động")?"0.0.0.0":s.split("\\|",3)[1].trim();}
 static JButton button(String label,Callable<Void> work){JButton b=new JButton(label);b.setFont(new Font("Dialog",Font.PLAIN,15));b.setHorizontalAlignment(SwingConstants.LEFT);b.addActionListener(e->perform(label,work));return b;}
 static FileChannel uiChannel;static FileLock uiLock;
 static void menu()throws Exception {
  Files.createDirectories(ROOT.resolve("state"));uiChannel=FileChannel.open(ROOT.resolve("state/ui.lock"),CREATE,WRITE);uiLock=uiChannel.tryLock();
  if(uiLock==null){Files.writeString(ROOT.resolve("state/focus"),"focus",CREATE,TRUNCATE_EXISTING);uiChannel.close();System.out.println("Launcher đang mở; đã yêu cầu đưa cửa sổ lên trước.");return;}
  SwingUtilities.invokeAndWait(()->{
   frame=new JFrame("LAN Transfer Pro – Nhóm 6 – HUTECH");frame.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);frame.addWindowListener(new WindowAdapter(){public void windowClosed(WindowEvent e){try{uiLock.release();uiChannel.close();}catch(IOException ignored){}System.exit(0);}});
   JPanel pane=new JPanel(new BorderLayout(16,12));pane.setBorder(new EmptyBorder(18,20,18,20));pane.setBackground(new Color(242,246,251));
   JLabel title=new JLabel("<html><b>LAN TRANSFER PRO</b><br><span style='font-size:12px'>NHÓM 6 – HUTECH · Lập trình mạng máy tính</span></html>");title.setFont(new Font("Dialog",Font.BOLD,24));title.setForeground(new Color(24,45,78));pane.add(title,BorderLayout.NORTH);
   JPanel body=new JPanel(new BorderLayout(10,10));body.setOpaque(false);JPanel buttons=new JPanel(new GridLayout(0,1,6,7));buttons.setOpaque(false);
   buttons.add(button("1. Thiết bị chia sẻ A (cũng có thể nhận tệp)",()->{start("A",selectedBind());return null;}));
   buttons.add(button("2. Thiết bị chia sẻ B",()->{start("B",selectedBind());return null;}));
   buttons.add(button("3. Máy nhận R (cũng có thể chia sẻ)",()->{start("R",selectedBind());return null;}));
   buttons.add(button("4. Chạy A / B / R trên một laptop",()->{for(String r:List.of("A","B","R"))start(r,selectedBind());return null;}));
   buttons.add(button("5. Xem địa chỉ IPv4 và cổng LAN",()->{String info=String.join("\n",ips())+"\n\n"+summary();SwingUtilities.invokeLater(()->JOptionPane.showMessageDialog(frame,info,"Thông tin mạng",JOptionPane.INFORMATION_MESSAGE));return null;}));
   buttons.add(button("6. Mở hướng dẫn offline",()->{Desktop.getDesktop().open(ROOT.resolve("HUONG_DAN_NHANH.html").toFile());return null;}));
   buttons.add(button("7. Dừng các node do bộ này khởi tạo",()->{for(String r:ROLES)stop(r);return null;}));
   buttons.add(button("8. Đóng launcher (node vẫn được giám sát)",()->{SwingUtilities.invokeLater(()->frame.dispose());return null;}));
   buttons.add(button("Mở thư mục tệp đã nhận",()->{Path p=ROOT.resolve("data");Files.createDirectories(p);Desktop.getDesktop().open(p.toFile());return null;}));
   buttons.add(button("HTTP học tập riêng – chỉ localhost",()->{start("LAB_A","127.0.0.1");return null;}));
   body.add(buttons,BorderLayout.WEST);JPanel right=new JPanel(new BorderLayout(6,8));right.setOpaque(false);adapters=new JComboBox<>();adapters.addItem("Tự động – lắng nghe các card mạng (LAN riêng)");try{for(String ip:ips())adapters.addItem(ip);}catch(Exception ignored){}adapters.setToolTipText("Chọn trước khi khởi động. Quản trị luôn localhost.");right.add(adapters,BorderLayout.NORTH);
   status=new JTextArea(summary());status.setEditable(false);status.setFont(new Font("Dialog",Font.PLAIN,14));status.setLineWrap(true);status.setWrapStyleWord(true);status.setMargin(new Insets(12,12,12,12));right.add(new JScrollPane(status),BorderLayout.CENTER);body.add(right,BorderLayout.CENTER);pane.add(body,BorderLayout.CENTER);
   JLabel note=new JLabel("Chỉ dùng LAN riêng tin cậy. Không cần Java/Maven/NetBeans. STOP.bat giữ nguyên dữ liệu.");note.setFont(new Font("Dialog",Font.PLAIN,12));pane.add(note,BorderLayout.SOUTH);frame.setContentPane(pane);frame.setSize(1160,710);frame.setLocationRelativeTo(null);frame.setVisible(true);
   new javax.swing.Timer(1200,e->{status.setText(summary());Path f=ROOT.resolve("state/focus");if(Files.exists(f))try{Files.delete(f);frame.setVisible(true);frame.setExtendedState(JFrame.NORMAL);frame.toFront();}catch(IOException ignored){}}).start();
  });
 }
 public static void main(String[] args){try{
  environment();String action=args.length==0?"menu":args[0];switch(action){
   case "menu"->menu();case "serve"->serve(args[1],args.length>2?args[2]:"0.0.0.0");case "start"->start(args[1],"0.0.0.0");case "learn"->start("LAB_A","127.0.0.1");case "stop"->stop(args[1]);case "stop-all"->{var failures=new ArrayList<String>();for(String r:ROLES)try{stop(r);}catch(Exception e){failures.add(e.getMessage());}if(!failures.isEmpty())throw new IOException(String.join("; ",failures));}case "ip"->{for(String ip:ips())System.out.println(ip);System.out.println(summary());}case "status"->System.out.println(summary());case "downloads"->{Files.createDirectories(ROOT.resolve("data"));Desktop.getDesktop().open(ROOT.resolve("data").toFile());}case "check"->System.out.println("Java 21, thư viện, manifest và quyền ghi hợp lệ.\n"+summary());default->throw new IOException("Lựa chọn không hợp lệ.");}
 }catch(Exception e){String m="LỖI: "+Objects.toString(e.getMessage(),"Không thể thực hiện");System.err.println(m);System.exit(1);}}
}
