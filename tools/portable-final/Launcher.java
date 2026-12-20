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
 static final boolean DEVELOPMENT=Boolean.getBoolean("lan.transfer.development");
 static final Path ROOT=Path.of(System.getProperty("lan.transfer.root", "")).toAbsolutePath().normalize();
 static final String DEVELOPMENT_CP=System.getProperty("lan.transfer.classpath",System.getProperty("java.class.path"));
 static final int BASE=Integer.parseInt(System.getenv().getOrDefault("LAN_TRANSFER_TEST_BASE","8080"));
 static final List<String> ROLES=List.of("A","B","R","LAB_A");
 static final AtomicBoolean BUSY=new AtomicBoolean();
 static JFrame frame;static JTextArea status;static JComboBox<String> adapters;
 static String hash(Path p)throws Exception {var d=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(Files.newInputStream(p),d)){in.transferTo(OutputStream.nullOutputStream());}return HexFormat.of().formatHex(d.digest());}
 static void require(boolean b,String m)throws IOException {if(!b)throw new IOException(m);}
 static Path java(boolean background){return (DEVELOPMENT?Path.of(System.getProperty("java.home")):ROOT.resolve("runtime")).resolve("bin/"+(background?"javaw.exe":"java.exe"));}
 static List<String> launcherCommand(String... args){
  var cmd=new ArrayList<String>();cmd.add(java(true).toString());
  cmd.addAll(List.of("-Dstdout.encoding=UTF-8","-Dstderr.encoding=UTF-8"));
  if(DEVELOPMENT){
   cmd.addAll(List.of("-Dlan.transfer.development=true","-Dlan.transfer.root="+ROOT,"-Dlan.transfer.classpath="+DEVELOPMENT_CP,
     "-Dlan.transfer.owner.pid="+ProcessHandle.current().pid(),"-Dlan.transfer.owner.start="+ProcessHandle.current().info().startInstant().orElseThrow().toEpochMilli(),
     "-classpath",DEVELOPMENT_CP,"Launcher"));
  }else cmd.addAll(List.of("-jar","app/launcher.jar"));
  cmd.addAll(List.of(args));return cmd;
 }
 static boolean developmentOwnerGone(){
  if(!DEVELOPMENT)return false;
  long pid=Long.getLong("lan.transfer.owner.pid",-1);if(pid<0)return false;
  if(Files.exists(ROOT.resolve("state/detached-"+pid+"-"+System.getProperty("lan.transfer.owner.start"))))return false;
  return ProcessHandle.of(pid).flatMap(p->p.info().startInstant()).map(t->t.toEpochMilli()!=Long.getLong("lan.transfer.owner.start",-1)).orElse(true);
 }
 static void environment()throws Exception {
  require(DEVELOPMENT?Runtime.version().feature()>=21:Runtime.version().feature()==21,"Bộ chạy cần Java 21 tích hợp. Hãy giải nén đầy đủ ZIP.");
  require(BASE>=1024&&BASE<=35000,"Cổng nền không hợp lệ.");
  require(Files.isRegularFile(java(false))&&Files.isRegularFile((DEVELOPMENT?Path.of(System.getProperty("java.home")):ROOT.resolve("runtime")).resolve("bin/keytool.exe")),"Thiếu runtime/keytool. Hãy giải nén lại bộ chạy.");
  Path test=null;try{test=Files.createTempFile(ROOT,".write-check-",null);}catch(IOException e){throw new IOException("Không có quyền ghi. Hãy giải nén vào thư mục cá nhân, tránh Program Files và file ZIP đang mở.");}finally{if(test!=null)Files.deleteIfExists(test);}
  // Release file contains only public relative paths and hashes; never executable commands.
  for(String line:DEVELOPMENT?List.<String>of():Files.readAllLines(ROOT.resolve("app/SHA256SUMS.txt"),StandardCharsets.UTF_8)){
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
   require(lock!=null,"Vai trò "+r+" đã được bộ chạy này khởi động.");Files.deleteIfExists(dir.resolve("active"));int p=port(r);probe(p,false);if(!r.startsWith("LAB_")){probe(p+10000,true);probe(p+20000,false);}
   Files.createDirectories(ROOT.resolve("logs"));Files.createDirectories(ROOT.resolve("data/"+r));
   var cmd=new ArrayList<>(List.of(java(false).toString(),"-Xmx512m","-Dstdout.encoding=UTF-8","-Dstderr.encoding=UTF-8"));
   if(DEVELOPMENT)cmd.addAll(List.of("-classpath",DEVELOPMENT_CP,"vn.doan.laptrinhmang.Main"));
   else cmd.addAll(List.of("-jar","app/lan-transfer.jar"));
   cmd.addAll(List.of("--port",""+p,"--bind",r.startsWith("LAB_")?"127.0.0.1":bind,"--data","data/"+r));
   if(!r.startsWith("LAB_"))cmd.addAll(List.of("--auto-secure","true"));
   Process child=new ProcessBuilder(cmd).directory(ROOT.toFile()).redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.appendTo(ROOT.resolve("logs/"+r+".log").toFile())).start();
   String secret="",key=UUID.randomUUID().toString();Path active=dir.resolve("active"),stop=dir.resolve("stop-"+key);String failure=null;
   for(int i=0;i<160&&child.isAlive();i++)try{secret=token(url(r));break;}catch(IOException pending){Thread.sleep(250);}
   if(secret.isEmpty())failure="Node "+r+" chưa sẵn sàng. Xem logs/"+r+".log.";
   // Write owner generation only after readiness; never persist administration tokens.
   if(failure==null){Files.writeString(active,key,CREATE,TRUNCATE_EXISTING);Files.deleteIfExists(dir.resolve("error.txt"));System.out.println(r+": SẴN SÀNG "+url(r));}
   else Files.writeString(dir.resolve("error.txt"),failure,StandardCharsets.UTF_8);
   while(child.isAlive()){
    if(developmentOwnerGone()){halt(child,url(r),secret);break;}
    if(Files.exists(stop)){
     try{halt(child,url(r),secret);}catch(Exception e){Files.writeString(dir.resolve("error.txt"),"Dừng chưa hoàn tất: "+e.getMessage(),StandardCharsets.UTF_8);Files.deleteIfExists(stop);}
    }
    Thread.sleep(150);
   }
   Files.deleteIfExists(active);Files.deleteIfExists(stop);
   if(child.exitValue()!=0){Files.writeString(dir.resolve("error.txt"),"Backend kết thúc với mã "+child.exitValue()+". Xem logs/"+r+".log.",StandardCharsets.UTF_8);throw new IOException("Backend không chạy được.");}
   if(failure!=null)throw new IOException(failure);
   Files.deleteIfExists(dir.resolve("error.txt"));
  }
 }
 static void start(String r,String bind)throws Exception {
  role(r);if(running(r)){System.out.println(r+": đã chạy, không tạo bản trùng.");return;}
  int p=port(r);probe(p,false);if(!r.startsWith("LAB_")){probe(p+10000,true);probe(p+20000,false);}
  Files.createDirectories(state(r));Files.deleteIfExists(state(r).resolve("error.txt"));Files.createDirectories(ROOT.resolve("logs"));
  Path active=state(r).resolve("active");
  String previousGeneration=Files.isRegularFile(active)?Files.readString(active):"";
  Process supervisor=new ProcessBuilder(launcherCommand("serve",r,bind)).directory(ROOT.toFile()).redirectErrorStream(true).redirectOutput(ProcessBuilder.Redirect.appendTo(ROOT.resolve("logs/supervisor-"+r+".log").toFile())).start();
  for(int i=0;i<200;i++){
   if(Files.isRegularFile(active)&&running(r)){
    try{
     String currentGeneration=UUID.fromString(Files.readString(active)).toString();
     if(!currentGeneration.equals(previousGeneration)){token(url(r));System.out.println(r+": SẴN SÀNG "+url(r));return;}
    }catch(IOException|IllegalArgumentException pending){}
   }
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

 static final Color NAVY = new Color(0x142940), TEAL = new Color(0x007966);
 static final Color PAPER = new Color(0xf4f8fb), MUTED = new Color(0x597087);
 static final Color BORDER = new Color(0xd9e4ed), RED = new Color(0xa33e43);
 static final String FONT = Arrays.asList(GraphicsEnvironment.getLocalGraphicsEnvironment()
         .getAvailableFontFamilyNames()).contains("Segoe UI") ? "Segoe UI" : Font.SANS_SERIF;
 static final Map<String,JLabel> labels = new LinkedHashMap<>();
 static final Map<String,JButton> primary = new LinkedHashMap<>(), stops = new LinkedHashMap<>(), details = new LinkedHashMap<>();
 static final Map<String,String> errors = new ConcurrentHashMap<>(), pending = new ConcurrentHashMap<>();
 static final Map<String,NodeView> observed = new LinkedHashMap<>();
 static FileChannel uiChannel;
 static FileLock uiLock;
 static JLabel count;
 static JButton all, openAll, stopAll, labButton;
 static ScheduledExecutorService monitor;
 static javax.swing.Timer animation;
 static final java.util.concurrent.atomic.AtomicLong generation = new java.util.concurrent.atomic.AtomicLong();
 record NodeView(String status, boolean ready, boolean owned, String error) {}
 static final boolean TEST_MODE=Boolean.getBoolean("lan.transfer.test");
 static final Map<String,String> painted=new HashMap<>();
 interface BrowserOpener {void open(URI address)throws Exception;}
 static volatile java.util.function.Function<String,NodeView> adminProbe=Launcher::observe;
 static final Set<String> stopErrors=ConcurrentHashMap.newKeySet();
 static volatile BrowserOpener browserOpener=address->{
     if("1".equals(System.getenv("LAN_TRANSFER_NO_BROWSER")))return;
     if(!Desktop.isDesktopSupported()||!Desktop.getDesktop().isSupported(Desktop.Action.BROWSE))
         throw new IOException("Không có trình duyệt mặc định. Hãy sao chép URL quản trị để mở thủ công.");
     Desktop.getDesktop().browse(address);
 };
 record Detail(String message,String icon) {}
 interface DialogHandler {int show(String title,Object content,String icon,boolean confirm);}
 static volatile DialogHandler testDialogHandler;
 static volatile java.util.function.Consumer<List<String>> testOpenReport;
 static final class AdminRequests {
     final Set<String> active=new HashSet<>();final Map<String,Long> last=new HashMap<>();
     synchronized List<String> reserve(List<String> roles,long now){
         var result=new ArrayList<String>();
         for(String r:roles)if(!active.contains(r)&&now-last.getOrDefault(r,now-1_000_000_000L)>=700_000_000L){active.add(r);result.add(r);}
         return result;
     }
     synchronized void release(String role){active.remove(role);last.put(role,System.nanoTime());}
     synchronized boolean busy(String role){return active.contains(role);}
 }
 static final AdminRequests adminRequests=new AdminRequests();
 static ExecutorService browserWorker;static JFrame browserOwner;
 static List<String> adminRoles(Map<String,NodeView> views,Map<String,String> transitions,List<String> requested){
     var result=new ArrayList<String>();
     for(String role:List.of("A","B","R")){
         NodeView v=views.get(role);
         if(requested.contains(role)&&v!=null&&v.owned()&&v.ready()&&!transitions.containsKey(role)
                 &&(v.error()==null||v.error().isBlank()))result.add(role);
     }
     return result;
 }
 static URI adminAddress(String role)throws IOException {
     require(List.of("A","B","R").contains(role),"Chỉ mở quản trị A/B/R do Launcher quản lý.");
     URI uri=URI.create(url(role));
     require(uri.getScheme().equals("http")&&uri.getHost().equals("127.0.0.1")&&uri.getPort()==port(role)
             &&uri.getRawQuery()==null&&uri.getRawFragment()==null,"URL quản trị cục bộ không hợp lệ.");return uri;
 }
 static Detail roleDetail(NodeView view){
     if(view==null)return new Detail("Chưa có thông tin trạng thái.","info");
     if(view.error()!=null&&!view.error().isBlank())return new Detail(view.error()+"\nKiểm tra cổng và logs của vai trò, sau đó thử lại.",view.error().startsWith("Cổng")?"warning":"error");
     return new Detail(view.status()+".\nKhông có lỗi.",view.ready()?"check":"info");
 }
 static void openAdmins(List<String> requested){
     if(!SwingUtilities.isEventDispatchThread()){SwingUtilities.invokeLater(()->openAdmins(requested));return;}
     List<String> roles=adminRequests.reserve(adminRoles(observed,pending,requested),System.nanoTime());
     if(roles.isEmpty())return;
     if(browserWorker==null||browserWorker.isShutdown()||browserOwner!=frame){
         if(browserWorker!=null)browserWorker.shutdown();browserOwner=frame;
         browserWorker=Executors.newSingleThreadExecutor(r->{Thread t=new Thread(r,"launcher-browser");t.setDaemon(true);return t;});
     }
     JFrame owner=frame;refreshUi();
     browserWorker.execute(()->{
         var failures=new ArrayList<String>();
         try{
             for(String role:roles)try{
                 // Recheck ownership and health off EDT; never start nodes from this action.
                 if(owner!=null&&!owner.isDisplayable())continue;
                 NodeView current=adminProbe.apply(role);
                 if(!adminRoles(Map.of(role,current),pending,List.of(role)).isEmpty())browserOpener.open(adminAddress(role));
             }catch(Exception ex){failures.add(role+": "+url(role)+"\n"+ex.getClass().getSimpleName()+": "+Objects.toString(ex.getMessage(),"Không mở được trình duyệt."));}
             finally{adminRequests.release(role);}
         }finally{
             SwingUtilities.invokeLater(()->{
                 if(TEST_MODE&&testOpenReport!=null)testOpenReport.accept(List.copyOf(failures));
                 if(frame!=owner||owner==null||!owner.isDisplayable())return;
                 refreshUi();
                 if(!failures.isEmpty())dialog("Một số trang quản trị chưa mở được",String.join("\n\n",failures)+"\nCó thể chọn và sao chép URL, rồi thử mở thủ công.","warning",false);
             });
         }
     });
 }

 static JLabel label(String text, int size, boolean bold) {
     JLabel result = new JLabel(text);
     result.setFont(new Font(FONT, bold ? Font.BOLD : Font.PLAIN, size));
     result.setForeground(NAVY);
     return result;
 }
 static JPanel transparent(LayoutManager layout) {
     JPanel panel = new JPanel(layout);panel.setOpaque(false);return panel;
 }
 static JPanel vertical() {
     JPanel panel = transparent(null);
     panel.setLayout(new BoxLayout(panel, BoxLayout.Y_AXIS));return panel;
 }
 static void addFixed(JPanel parent, JComponent child) {
     Dimension preferred = child.getPreferredSize();
     child.setMaximumSize(new Dimension(Integer.MAX_VALUE, preferred.height));
     child.setAlignmentX(Component.LEFT_ALIGNMENT);parent.add(child);
 }
 static void gap(JPanel panel, int height) {panel.add(Box.createRigidArea(new Dimension(0,height)));}
 static final class RoundedPanel extends JPanel {
     final int radius;
     RoundedPanel(int radius) {this.radius=radius;setOpaque(false);setBackground(Color.WHITE);}
     protected void paintComponent(Graphics graphics) {
         Graphics2D g=(Graphics2D)graphics.create();
         g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
         g.setColor(getBackground());g.fillRoundRect(0,0,getWidth()-1,getHeight()-1,radius*2,radius*2);
         g.setColor(BORDER);g.drawRoundRect(0,0,getWidth()-1,getHeight()-1,radius*2,radius*2);
         g.dispose();super.paintComponent(graphics);
     }
 }
 static final class VectorIcon implements Icon {
     final String name;final int size;final Color fixedColor;
     VectorIcon(String name,int size,Color color) {this.name=name;this.size=size;this.fixedColor=color;}
     public int getIconWidth() {return size;}
     public int getIconHeight() {return size;}
     public void paintIcon(Component component,Graphics graphics,int x,int y) {
         Graphics2D g=(Graphics2D)graphics.create();g.translate(x,y);
         g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
         Color color=fixedColor==null?component.getForeground():fixedColor;
         if(!component.isEnabled())color=new Color(0x8b9ca9);
         if(name.length()==1) {
             int background=switch(name){case "A"->0xe8f1ff;case "B"->0xf2ebff;default->0xdef8f1;};
             g.setColor(new Color(background));g.fillRoundRect(0,0,size,size,22,22);
             g.setColor(color);g.setFont(new Font(FONT,Font.BOLD,24));FontMetrics metrics=g.getFontMetrics();
             g.drawString(name,(size-metrics.stringWidth(name))/2,(size+metrics.getAscent()-metrics.getDescent())/2);
         } else {
             g.scale(size/24.0,size/24.0);g.setColor(color);
             g.setStroke(new BasicStroke(1.7f,BasicStroke.CAP_ROUND,BasicStroke.JOIN_ROUND));
             switch(name) {
                 case "logo" -> {
                     g.drawPolygon(new int[]{2,12,22,12},new int[]{7,2,7,12},4);
                     g.drawPolyline(new int[]{2,12,22},new int[]{12,17,12},3);
                     g.drawPolyline(new int[]{2,12,22},new int[]{17,22,17},3);
                 }
                 case "play" -> g.drawPolygon(new int[]{7,7,20},new int[]{3,21,12},3);
                 case "stop" -> g.drawRoundRect(5,5,14,14,2,2);
                 case "network" -> {
                     g.drawRect(9,2,6,6);g.drawLine(12,8,12,12);
                     g.drawPolyline(new int[]{5,5,19,19},new int[]{16,12,12,16},4);
                     g.drawRect(2,16,6,6);g.drawRect(16,16,6,6);
                 }
                 case "folder" -> g.drawPolyline(new int[]{2,2,10,12,22,22,2},new int[]{20,5,5,8,8,20,20},7);
                 case "book" -> g.drawPolyline(new int[]{12,7,2,2,7,12,17,22,22,17,12,12},new int[]{6,4,5,19,18,20,18,19,5,4,6,20},12);
                 case "lab" -> {
                     g.drawLine(8,2,16,2);g.drawPolyline(new int[]{10,10,3,21,14,14},new int[]{2,9,21,21,9,2},6);g.drawLine(7,15,17,15);
                 }
                 case "shield" -> {
                     java.awt.geom.Path2D path=new java.awt.geom.Path2D.Double();
                     path.moveTo(12,2);path.lineTo(21,6);path.quadTo(21,18,12,22);path.quadTo(3,18,3,6);path.closePath();g.draw(path);
                     g.drawPolyline(new int[]{8,11,16},new int[]{12,15,9},3);
                 }
                 case "external" -> {
                     g.drawPolyline(new int[]{14,21,21},new int[]{3,3,10},3);g.drawLine(21,3,11,13);
                     g.drawPolyline(new int[]{10,4,4,20,20},new int[]{4,4,20,20,14},5);
                 }
                 case "chevron" -> g.drawPolyline(new int[]{7,12,17},new int[]{9,14,9},3);
                 case "info" -> {g.drawOval(4,4,24,24);g.drawLine(16,14,16,23);g.fillOval(15,9,2,2);}
                 case "refresh" -> {
                     g.drawArc(4,4,16,16,40,290);g.drawPolyline(new int[]{17,21,21},new int[]{5,5,1},3);
                 }
                 case "warning" -> {
                     g.drawPolygon(new int[]{12,2,22},new int[]{2,21,21},3);g.drawLine(12,8,12,13);g.fillOval(11,16,2,2);
                 }
                 case "error" -> {g.drawOval(3,3,18,18);g.drawLine(8,8,16,16);g.drawLine(16,8,8,16);}
                 case "check" -> g.drawPolyline(new int[]{4,10,21},new int[]{12,18,5},3);
                 case "loading" -> g.drawArc(4,4,16,16,(int)((System.nanoTime()/4_000_000)%360),260);
                 case "copy" -> {g.drawRect(8,8,13,13);g.drawPolyline(new int[]{16,16,3,3,8},new int[]{5,2,2,16,16},5);}
                 default -> throw new IllegalArgumentException(name);
             }
         }
         g.dispose();
     }
 }
 static final class ModernButton extends JButton {
     boolean flat;
     ModernButton(String text,String icon) {
         super(text);setFont(new Font(FONT,Font.BOLD,13));setForeground(NAVY);setBackground(Color.WHITE);
         setContentAreaFilled(false);setBorderPainted(false);setFocusPainted(false);setOpaque(false);
         setBorder(new EmptyBorder(10,14,10,14));setIconTextGap(8);
         if(icon!=null)setIcon(new VectorIcon(icon,17,null));
         setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));setRolloverEnabled(true);
         addFocusListener(new FocusAdapter(){public void focusGained(FocusEvent e){scrollRectToVisible(new Rectangle(0,0,getWidth(),getHeight()));repaint();}public void focusLost(FocusEvent e){repaint();}});
         getInputMap(JComponent.WHEN_FOCUSED).put(KeyStroke.getKeyStroke(KeyEvent.VK_ENTER,0,false),"pressed");
         getInputMap(JComponent.WHEN_FOCUSED).put(KeyStroke.getKeyStroke(KeyEvent.VK_ENTER,0,true),"released");
     }
     public Dimension getPreferredSize() {
         Dimension preferred=super.getPreferredSize();
         return new Dimension(preferred.width,Math.max(40,preferred.height));
     }
     protected void paintComponent(Graphics graphics) {
         Graphics2D g=(Graphics2D)graphics.create();
         g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
         Color background=getBackground();
         if(!isEnabled())background=flat?PAPER:new Color(0xf7fafc);
         else if(getModel().isPressed())background=background.equals(TEAL)?new Color(0x006252):new Color(0xdce8f0);
         else if(getModel().isRollover())background=background.equals(TEAL)?new Color(0x006e5d):new Color(0xe7f0f6);
         g.setColor(background);g.fillRoundRect(0,0,getWidth()-1,getHeight()-1,16,16);
         if(!flat||hasFocus()){
             g.setColor(hasFocus()||getForeground().equals(TEAL)?TEAL:BORDER);g.setStroke(new BasicStroke(hasFocus()?2:1));
             g.drawRoundRect(1,1,getWidth()-3,getHeight()-3,15,15);
         }
         g.dispose();super.paintComponent(graphics);
     }
 }
 static final class StatusBadge extends JLabel {
     StatusBadge() {super("Đã dừng");setFont(new Font(FONT,Font.PLAIN,12));setBorder(new EmptyBorder(4,22,4,10));}
     protected void paintComponent(Graphics graphics) {
         Graphics2D g=(Graphics2D)graphics.create();
         g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
         String state=getText();Color background=new Color(0xedf2f6);
         if(state.equals("Đang chạy"))background=new Color(0xdff8ee);
         else if(state.startsWith("Đang"))background=new Color(0xe8f1ff);
         else if(state.contains("Cổng")||state.contains("kết nối"))background=new Color(0xfff3d9);
         else if(!state.equals("Đã dừng"))background=new Color(0xffe9e9);
         g.setColor(background);g.fillRoundRect(0,0,getWidth(),getHeight(),getHeight(),getHeight());g.setColor(getForeground());
         if(state.equals("Đang khởi động")||state.equals("Đang dừng"))new VectorIcon("loading",12,null).paintIcon(this,g,6,(getHeight()-12)/2);
         else g.fillOval(9,(getHeight()-5)/2,5,5);
         g.dispose();super.paintComponent(graphics);
     }
 }

 static final class ModernComboUI extends javax.swing.plaf.basic.BasicComboBoxUI {
     protected JButton createArrowButton() {
         ModernButton arrow=new ModernButton("","chevron");
         arrow.flat=true;arrow.setBackground(Color.WHITE);arrow.setBorder(new EmptyBorder(4,8,4,8));return arrow;
     }
     public void paintCurrentValue(Graphics g,Rectangle bounds,boolean focus) {
         Component item=comboBox.getRenderer().getListCellRendererComponent(listBox,comboBox.getSelectedItem(),-1,false,false);
         item.setFont(comboBox.getFont());item.setForeground(comboBox.isEnabled()?NAVY:MUTED);
         item.setBackground(Color.WHITE);
         currentValuePane.paintComponent(g,item,comboBox,bounds.x,bounds.y,bounds.width,bounds.height,true);
     }
     public void paintCurrentValueBackground(Graphics g,Rectangle bounds,boolean focus) {
         g.setColor(Color.WHITE);g.fillRect(bounds.x,bounds.y,bounds.width,bounds.height);
     }
 }
 static void styleCombo(JComboBox<String> combo) {
     combo.setFont(new Font(FONT,Font.PLAIN,13));combo.setForeground(NAVY);combo.setBackground(Color.WHITE);
     combo.setBorder(new javax.swing.border.AbstractBorder(){
         public Insets getBorderInsets(Component c){return new Insets(1,8,1,2);}
         public Insets getBorderInsets(Component c,Insets insets){insets.set(1,8,1,2);return insets;}
         public void paintBorder(Component c,Graphics graphics,int x,int y,int width,int height){
             Graphics2D g=(Graphics2D)graphics.create();
             g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
             g.setColor(c.isFocusOwner()?TEAL:BORDER);g.drawRoundRect(x,y,width-1,height-1,14,14);g.dispose();
         }
     });
     combo.setUI(new ModernComboUI());
     combo.setRenderer(new DefaultListCellRenderer() {
         public Component getListCellRendererComponent(JList<?> list,Object value,int index,boolean selected,boolean focus) {
             JLabel item=(JLabel)super.getListCellRendererComponent(list,value,index,selected,focus);
             item.setFont(new Font(FONT,Font.PLAIN,13));item.setBorder(new EmptyBorder(6,6,6,6));
             item.setForeground(NAVY);item.setBackground(selected?new Color(0xe8f1f6):Color.WHITE);
             item.setToolTipText(Objects.toString(value,""));return item;
         }
     });
     combo.addActionListener(e->combo.setToolTipText(Objects.toString(combo.getSelectedItem(),"")));
 }
 static JButton action(String text,String icon,Runnable action) {
     ModernButton button=new ModernButton(text,icon);button.addActionListener(e->action.run());return button;
 }
 static JButton flatAction(String text,String icon,Runnable action) {
     ModernButton button=(ModernButton)action(text,icon,action);button.flat=true;button.setBackground(PAPER);return button;
 }
 static void primaryStyle(JButton button,boolean active) {
     button.setBackground(active?TEAL:Color.WHITE);button.setForeground(active?Color.WHITE:NAVY);
 }
 static JPanel dialogBody(String title,Object content,String icon) {
     JPanel body=vertical();body.setBackground(Color.WHITE);body.setOpaque(true);
     JLabel heading=label(title,18,true);
     heading.setIcon(new VectorIcon(icon,24,icon.equals("warning")||icon.equals("error")?RED:TEAL));
     heading.setIconTextGap(10);addFixed(body,heading);gap(body,14);
     if(content instanceof String text) {
         JTextArea message=new JTextArea(text);
         message.setEditable(false);message.setFont(new Font(FONT,Font.PLAIN,14));message.setForeground(MUTED);
         message.setBackground(Color.WHITE);message.setLineWrap(true);message.setWrapStyleWord(true);
         message.setColumns(44);message.setRows(Math.min(17,Math.max(3,text.split("\n").length+1)));
         JScrollPane scroll=new JScrollPane(message);scroll.setBorder(null);scroll.setOpaque(false);
         scroll.getViewport().setBackground(Color.WHITE);addFixed(body,scroll);
     } else body.add((Component)content);
     return body;
 }
 static int dialog(String title,Object content,String icon,boolean confirm) {
     if(TEST_MODE&&testDialogHandler!=null)return testDialogHandler.show(title,content,icon,confirm);
     JOptionPane pane=new JOptionPane();
     pane.setMessageType(JOptionPane.PLAIN_MESSAGE);pane.setBorder(new EmptyBorder(20,22,20,22));pane.setBackground(Color.WHITE);
     JPanel body=dialogBody(title,content,icon);
     pane.setMessage(body);
     JButton accept=action(confirm?"Đồng ý":"Đóng",confirm?"check":null,()->pane.setValue(JOptionPane.OK_OPTION));
     primaryStyle(accept,true);
     JButton cancel=action("Hủy",null,()->pane.setValue(JOptionPane.CANCEL_OPTION));
     pane.setOptions(confirm?new Object[]{cancel,accept}:new Object[]{accept});pane.setInitialValue(accept);
     JDialog window=pane.createDialog(frame,title);
     window.setDefaultCloseOperation(WindowConstants.DISPOSE_ON_CLOSE);
     window.getRootPane().setDefaultButton(accept);
     window.getRootPane().registerKeyboardAction(e->{pane.setValue(JOptionPane.CANCEL_OPTION);window.dispose();},
             KeyStroke.getKeyStroke(KeyEvent.VK_ESCAPE,0),JComponent.WHEN_IN_FOCUSED_WINDOW);
     window.setResizable(false);window.pack();window.setLocationRelativeTo(frame);window.setVisible(true);
     Object selected=pane.getValue();window.dispose();
     return selected instanceof Integer value?value:JOptionPane.CANCEL_OPTION;
 }
 static void work(Callable<Void> task) {
     if(!BUSY.compareAndSet(false,true))return;
     refreshUi();
     new SwingWorker<Void,Void>() {
         protected Void doInBackground() throws Exception {return task.call();}
         protected void done() {
             BUSY.set(false);
             try{get();}catch(Exception ex){
                 Throwable cause=ex.getCause()==null?ex:ex.getCause();
                 dialog("Thao tác chưa hoàn tất",Objects.toString(cause.getMessage(),"Vui lòng thử lại."),"error",false);
             }
             generation.incrementAndGet();
             if(monitor!=null&&!monitor.isShutdown())monitor.execute(Launcher::pollNodes);
             refreshUi();
         }
     }.execute();
 }
 static String selectedBind() {
     String selected=(String)adapters.getSelectedItem();
     return selected==null||selected.startsWith("Tự động")?"0.0.0.0":selected.split("\\|",3)[1].trim();
 }
 static void manage(List<String> roles,boolean launch) {
     if(BUSY.get())return;
     if(!launch&&dialog(roles.size()==1?"Dừng vai trò "+roles.get(0)+"?":"Dừng tất cả vai trò?",
             "Phiên truyền đang hoạt động có thể bị gián đoạn. Dữ liệu đã xác minh, checkpoint và lịch sử được giữ lại.",
             "warning",true)!=JOptionPane.OK_OPTION)return;
     String bind=selectedBind();generation.incrementAndGet();
     roles.forEach(r->{pending.put(r,launch?"Đang khởi động":"Đang dừng");errors.remove(r);stopErrors.remove(r);});
     work(()->{
         for(String role:roles){
             try{if(launch)start(role,role.equals("LAB_A")?"127.0.0.1":bind);else stop(role);}
             catch(Exception ex){if(!launch)stopErrors.add(role);errors.put(role,Objects.toString(ex.getMessage(),"Thao tác thất bại."));}
             finally{pending.remove(role);}
         }
         return null;
     });
 }
 static NodeView observe(String role) {
     boolean owned=running(role),ready=false;
     String status="Đã dừng",error=errors.get(role);
     if(error!=null&&error.isBlank()){errors.remove(role,error);error=null;}
     if(owned){
         status="Đang khởi động";
         if(Files.isRegularFile(state(role).resolve("active"))){
             try{token(url(role));ready=true;status="Đang chạy";}
             catch(IOException ex){status="Mất kết nối";}
             if(ready&&!stopErrors.contains(role)){if(error!=null)errors.remove(role,error);error=null;}
         }
     } else {
         try{
             Path errorFile=state(role).resolve("error.txt");
             if(error==null&&Files.isRegularFile(errorFile))error=Files.readString(errorFile);
         }catch(IOException ignored){}
         if(error!=null&&error.isBlank())error=null;
         if(error!=null)status=error.startsWith("Cổng")?"Cổng bị chiếm":"Lỗi khởi động";
     }
     return new NodeView(status,ready,owned,error);
 }
 static void pollNodes() {
     long ticket=generation.get();Map<String,NodeView> next=new LinkedHashMap<>();
     ROLES.forEach(role->next.put(role,observe(role)));
     boolean focus=false;
     try{focus=Files.deleteIfExists(ROOT.resolve("state/focus"));}catch(IOException ignored){}
     boolean raise=focus;
     SwingUtilities.invokeLater(()->{
         if(frame==null||!frame.isDisplayable())return;
         if(generation.get()!=ticket)return;
         if(raise){frame.setExtendedState(JFrame.NORMAL);frame.toFront();}
         observed.clear();observed.putAll(next);refreshUi();
     });
 }
 static void refreshUi() {
     if(frame==null||labels.isEmpty()||count==null||labButton==null)return;
     int runningCount=0;boolean anyOwned=false,spinning=false;
     for(String role:ROLES){
         NodeView view=observed.getOrDefault(role,new NodeView("Đã dừng",false,false,null));
         String state=pending.getOrDefault(role,view.status());
         if(view.ready()&&!role.equals("LAB_A"))runningCount++;
         anyOwned|=view.owned();spinning|=state.equals("Đang khởi động")||state.equals("Đang dừng");
         JLabel badge=labels.get(role);
         String fingerprint=state+"|"+view.ready()+"|"+view.owned()+"|"+view.error()+"|"+BUSY.get()+"|"+adminRequests.busy(role);
         if(fingerprint.equals(painted.get(role)))continue;painted.put(role,fingerprint);badge.setText(state);
         badge.setForeground(state.equals("Đang chạy")?new Color(0x00705b):
                 state.equals("Đã dừng")?new Color(0x50667a):state.startsWith("Đang")?new Color(0x2464be):RED);
         badge.setToolTipText(view.error());
         JButton button=primary.get(role);
         boolean inProgress=pending.containsKey(role)||state.equals("Đang khởi động")||state.equals("Đang dừng");
         button.setText(inProgress?state+"…":view.ready()?"Mở quản trị":
                 (view.owned()||view.error()!=null)?"Thử lại":"Khởi động "+(role.equals("LAB_A")?"HTTP":role));
         button.setIcon(new VectorIcon(inProgress?"loading":view.ready()?"external":(view.owned()||view.error()!=null)?"refresh":"play",17,null));
         primaryStyle(button,view.ready());button.setEnabled(!inProgress&&(view.ready()?!adminRequests.busy(role):!BUSY.get()));
         stops.get(role).setVisible(view.owned()&&!inProgress);stops.get(role).setEnabled(!BUSY.get()&&view.owned());
         details.get(role).setVisible(view.error()!=null&&!view.owned()&&!inProgress);details.get(role).setEnabled(!BUSY.get());
     }
     String countText=runningCount+" / 3 đang chạy";if(!countText.equals(count.getText()))count.setText(countText);all.setEnabled(!BUSY.get()&&runningCount<3);
     if(openAll!=null)openAll.setEnabled(adminRoles(observed,pending,List.of("A","B","R")).stream().anyMatch(r->!adminRequests.busy(r)));
     stopAll.setEnabled(!BUSY.get()&&anyOwned);adapters.setEnabled(!BUSY.get()&&!anyOwned);
     adapters.setToolTipText(anyOwned?"Dừng các node trước khi chọn lại card mạng.":Objects.toString(adapters.getSelectedItem(),""));
     NodeView lab=observed.get("LAB_A");
     labButton.setText("HTTP học tập · "+(lab==null?"Localhost":pending.getOrDefault("LAB_A",lab.status())));
     if(animation!=null){
         if(spinning&&!animation.isRunning())animation.start();
         if(!spinning&&animation.isRunning())animation.stop();
     }
 }

 static JPanel connection(String name,String value) {
     JPanel row=transparent(new BorderLayout(8,0));
     JLabel key=label(name,13,false);key.setForeground(MUTED);
     row.add(key,BorderLayout.WEST);row.add(label(value,13,false),BorderLayout.EAST);
     row.setPreferredSize(new Dimension(230,21));return row;
 }
 static JPanel card(String role,Color accent) {
     boolean lab=role.equals("LAB_A");
     RoundedPanel box=new RoundedPanel(13);box.setLayout(new BorderLayout(0,14));box.setBorder(new EmptyBorder(18,18,18,18));
     JPanel content=vertical();
     JPanel identity=transparent(new BorderLayout(12,0));
     identity.add(new JLabel(new VectorIcon(lab?"lab":role,50,accent)),BorderLayout.WEST);
     JPanel names=vertical();names.add(Box.createVerticalGlue());
     names.add(label(lab?"HTTP học tập":role.equals("R")?"Máy nhận R":"Máy chia sẻ "+role,16,true));gap(names,4);
     JLabel description=label(lab?"Chỉ trên localhost":role.equals("R")?"Có thể chia sẻ tệp":"Có thể nhận tệp",12,false);
     description.setForeground(MUTED);names.add(description);names.add(Box.createVerticalGlue());
     identity.add(names,BorderLayout.CENTER);addFixed(content,identity);gap(content,14);
     JPanel badgeRow=transparent(new FlowLayout(FlowLayout.LEFT,0,0));
     StatusBadge badge=new StatusBadge();labels.put(role,badge);badgeRow.add(badge);addFixed(content,badgeRow);gap(content,12);
     JSeparator separator=new JSeparator();separator.setForeground(new Color(0xe6edf2));
     separator.setBackground(Color.WHITE);separator.setPreferredSize(new Dimension(1,1));addFixed(content,separator);gap(content,10);
     addFixed(content,connection("Quản trị",URI.create(url(role)).getAuthority()));
     if(!lab){
         gap(content,6);addFixed(content,connection("HTTPS / mTLS",""+(port(role)+10000)));
         gap(content,6);addFixed(content,connection("Ghép nối",""+(port(role)+20000)));
     }
     box.add(content,BorderLayout.CENTER);
     JPanel controls=transparent(new BorderLayout(7,0));
     JButton start=action("Khởi động "+role,"play",()->{
         NodeView view=observed.get(role);
         if(view!=null&&view.owned()&&view.error()!=null){Detail d=roleDetail(view);dialog("Chi tiết vai trò "+role,d.message(),d.icon(),false);}
         else if(view!=null&&view.ready()&&!role.equals("LAB_A"))openAdmins(List.of(role));
         else if(view!=null&&view.ready())work(()->{browse(url(role));return null;});
         else manage(List.of(role),true);
     });
     JButton stop=action("Dừng","stop",()->manage(List.of(role),false));stop.setForeground(RED);
     JButton detail=action("Chi tiết","warning",()->{
         NodeView view=observed.get(role);
         Detail detailView=roleDetail(view);dialog("Chi tiết vai trò "+role,detailView.message(),detailView.icon(),false);
     });
     primary.put(role,start);stops.put(role,stop);details.put(role,detail);
     JPanel secondary=transparent(new FlowLayout(FlowLayout.RIGHT,0,0));
     secondary.add(stop);secondary.add(detail);stop.setVisible(false);detail.setVisible(false);
     secondary.setPreferredSize(new Dimension(0,40));secondary.setVisible(false);
     controls.add(start,BorderLayout.CENTER);controls.add(secondary,BorderLayout.EAST);controls.setPreferredSize(new Dimension(240,40));
     // Reserve the same control width in every state; no resize listeners on refresh.
     secondary.setVisible(true);secondary.setPreferredSize(new Dimension(Math.max(stop.getPreferredSize().width,detail.getPreferredSize().width),40));
     box.add(controls,BorderLayout.SOUTH);box.setPreferredSize(new Dimension(330,lab?225:283));return box;
 }
 static Path downloadDirectory(String role) throws IOException {
     Path root=ROOT.toRealPath(),directory=root.resolve("data").resolve(role).resolve("downloads");
     for(Path parent=directory;!parent.equals(root);parent=parent.getParent()){
         if(Files.exists(parent,LinkOption.NOFOLLOW_LINKS))
             require(parent.toRealPath().equals(parent),"Thư mục nhận có liên kết không hợp lệ.");
     }
     Files.createDirectories(directory);return directory;
 }
 static void downloads() {
     JComboBox<String> selection=new JComboBox<>(ROLES.toArray(String[]::new));selection.setSelectedItem("R");styleCombo(selection);
     JPanel body=vertical();body.add(label("Chọn vai trò để mở thư mục tệp đã nhận.",14,false));gap(body,14);body.add(selection);
     if(dialog("Tệp đã nhận",body,"folder",true)!=JOptionPane.OK_OPTION)return;
     String role=(String)selection.getSelectedItem();
     work(()->{Desktop.getDesktop().open(downloadDirectory(role).toFile());return null;});
 }
 static void closeMenu() {
     if(dialog("Đóng Launcher?","Các node đang chạy tiếp tục được supervisor giám sát. Bạn có thể mở lại Launcher để quản lý.",
             "shield",true)==JOptionPane.OK_OPTION)frame.dispose();
 }
 static final class ViewportPanel extends JPanel implements Scrollable {
     ViewportPanel(){super(new BorderLayout());setBackground(PAPER);}
     public Dimension getPreferredScrollableViewportSize(){return getPreferredSize();}
     public int getScrollableUnitIncrement(Rectangle visible,int orientation,int direction){return 24;}
     public int getScrollableBlockIncrement(Rectangle visible,int orientation,int direction){return Math.max(24,visible.height-48);}
     public boolean getScrollableTracksViewportWidth(){return true;}
     public boolean getScrollableTracksViewportHeight(){return getParent()!=null&&getPreferredSize().height<getParent().getHeight();}
 }
 static void menu() throws Exception {
     if(frame!=null&&frame.isDisplayable()){SwingUtilities.invokeLater(()->{frame.setExtendedState(JFrame.NORMAL);frame.toFront();});return;}
     Files.createDirectories(ROOT.resolve("state"));
     FileChannel candidate=FileChannel.open(ROOT.resolve("state/ui.lock"),CREATE,WRITE);FileLock acquired;
     try{acquired=candidate.tryLock();}catch(OverlappingFileLockException duplicate){candidate.close();Files.writeString(ROOT.resolve("state/focus"),"focus",CREATE,TRUNCATE_EXISTING);return;}
     if(acquired==null){Files.writeString(ROOT.resolve("state/focus"),"focus",CREATE,TRUNCATE_EXISTING);candidate.close();return;}
     uiChannel=candidate;uiLock=acquired;
     generation.incrementAndGet();
     List<String> networks=ips();
     SwingUtilities.invokeAndWait(()->{
         labels.clear();primary.clear();stops.clear();details.clear();observed.clear();painted.clear();
         UIManager.put("OptionPane.background",Color.WHITE);UIManager.put("Panel.background",Color.WHITE);
         UIManager.put("OptionPane.messageFont",new Font(FONT,Font.PLAIN,14));
         frame=new JFrame("LAN Transfer Pro – Nhóm 6 – HUTECH");frame.setDefaultCloseOperation(JFrame.DO_NOTHING_ON_CLOSE);
         ViewportPanel root=new ViewportPanel();
         JPanel header=new JPanel(new BorderLayout(12,0));
         header.setBackground(new Color(0x102238));header.setBorder(new EmptyBorder(14,30,14,30));
         header.add(new JLabel(new VectorIcon("logo",40,new Color(0x60dfc9))),BorderLayout.WEST);
         JPanel identity=vertical();JLabel brand=label("LAN Transfer Pro",22,true);brand.setForeground(Color.WHITE);
         JLabel team=label("NHÓM 6 · HUTECH",11,true);team.setForeground(new Color(0x9ee8dc));team.setFont(team.getFont().deriveFont(Map.of(java.awt.font.TextAttribute.TRACKING,0.08f)));
         identity.add(brand);gap(identity,4);identity.add(team);header.add(identity,BorderLayout.CENTER);root.add(header,BorderLayout.NORTH);
         JPanel section=vertical();section.setBorder(new EmptyBorder(16,30,8,30));
         JPanel intro=transparent(new BorderLayout(24,0));JPanel copy=vertical();
         copy.add(label("Khởi động hệ thống",24,true));gap(copy,5);
         JLabel subtitle=label("<html>Chọn vai trò của máy này hoặc chạy cả ba vai trò<br>để thử trên một laptop.</html>",13,false);
         subtitle.setForeground(MUTED);copy.add(subtitle);intro.add(copy,BorderLayout.CENTER);
         all=action("Chạy A / B / R trên máy này","play",()->manage(ROLES.subList(0,3),true));primaryStyle(all,true);
         openAll=action("Mở tất cả trang quản trị","external",()->openAdmins(List.of("A","B","R")));openAll.setForeground(TEAL);
         openAll.setToolTipText("Mở lần lượt A → B → R đang sẵn sàng; không khởi động node mới.");
         JPanel launchSlot=transparent(new FlowLayout(FlowLayout.RIGHT,10,0));launchSlot.add(all);launchSlot.add(openAll);intro.add(launchSlot,BorderLayout.EAST);
         addFixed(section,intro);gap(section,16);
         RoundedPanel network=new RoundedPanel(11);network.setLayout(new BorderLayout(12,0));network.setBorder(new EmptyBorder(11,16,11,16));
         JPanel networkTitle=transparent(new FlowLayout(FlowLayout.LEFT,10,0));networkTitle.add(new JLabel(new VectorIcon("network",20,TEAL)));
         networkTitle.add(label("Kết nối mạng",13,true));network.add(networkTitle,BorderLayout.WEST);
         adapters=new JComboBox<>();adapters.addItem("Tự động · Các card mạng LAN riêng");networks.forEach(adapters::addItem);styleCombo(adapters);
         adapters.setPreferredSize(new Dimension(400,40));adapters.setMinimumSize(new Dimension(80,40));network.add(adapters,BorderLayout.CENTER);
         network.add(action("Xem IPv4 và cổng LAN","external",()->work(()->{
             String info=String.join("\n",ips())+"\n\n"+summary();
             SwingUtilities.invokeLater(()->dialog("IPv4 và cổng LAN",info,"network",false));return null;
         })),BorderLayout.EAST);
         addFixed(section,network);gap(section,16);
         JPanel roles=transparent(new BorderLayout());roles.add(label("Vai trò trên máy này",17,true),BorderLayout.WEST);
         count=label("0 / 3 đang chạy",13,false);count.setPreferredSize(new Dimension(150,24));count.setForeground(MUTED);roles.add(count,BorderLayout.EAST);addFixed(section,roles);gap(section,11);
         JPanel cards=transparent(new GridLayout(1,3,16,0));
         cards.add(card("A",new Color(0x2464be)));cards.add(card("B",new Color(0x794abb)));cards.add(card("R",new Color(0x007b6b)));
         addFixed(section,cards);gap(section,12);
         JPanel tools=transparent(new FlowLayout(FlowLayout.LEFT,0,0));
         tools.add(flatAction("Tệp đã nhận","folder",Launcher::downloads));
         tools.add(flatAction("Hướng dẫn offline","book",()->work(()->{
             Path guide=ROOT.resolve("HUONG_DAN_NHANH.html");require(Files.isRegularFile(guide),"Thiếu hướng dẫn offline trong thư mục Portable.");
             Desktop.getDesktop().open(guide.toFile());return null;
         })));
         JPanel lab=card("LAB_A",TEAL);
         labButton=flatAction("HTTP học tập · Localhost","lab",()->dialog("HTTP học tập",lab,"lab",false));tools.add(labButton);addFixed(section,tools);
         root.add(section,BorderLayout.CENTER);
         JPanel footer=new JPanel(new BorderLayout(16,0));footer.setBackground(Color.WHITE);
         footer.setBorder(BorderFactory.createCompoundBorder(BorderFactory.createMatteBorder(1,0,0,0,BORDER),new EmptyBorder(12,30,12,30)));
         JLabel security=label("Quản trị chỉ trên localhost · Chỉ dùng LAN riêng tin cậy",13,false);
         security.setForeground(MUTED);security.setIcon(new VectorIcon("shield",20,MUTED));security.setIconTextGap(12);footer.add(security,BorderLayout.CENTER);
         JPanel footerActions=transparent(new FlowLayout(FlowLayout.RIGHT,10,0));
         stopAll=action("Dừng tất cả","stop",()->manage(ROLES,false));stopAll.setForeground(RED);footerActions.add(stopAll);
         footerActions.add(action("Đóng Launcher",null,Launcher::closeMenu));footer.add(footerActions,BorderLayout.EAST);root.add(footer,BorderLayout.SOUTH);
         JScrollPane scroll=new JScrollPane(root);scroll.setBorder(null);scroll.getVerticalScrollBar().setUnitIncrement(24);scroll.getViewport().setBackground(PAPER);
         frame.setContentPane(scroll);
         boolean[] compact={false};
         root.addComponentListener(new ComponentAdapter(){
             public void componentResized(ComponentEvent event){
                 boolean narrow=root.getWidth()<1040;if(narrow==compact[0])return;compact[0]=narrow;
                 cards.setLayout(new GridLayout(narrow?3:1,narrow?1:3,16,16));
                 cards.setMaximumSize(new Dimension(Integer.MAX_VALUE,narrow?3*283+32:283));
                 intro.remove(launchSlot);intro.add(launchSlot,narrow?BorderLayout.SOUTH:BorderLayout.EAST);
                 launchSlot.setLayout(narrow?new GridLayout(2,1,0,8):new FlowLayout(FlowLayout.RIGHT,10,0));
                 footer.remove(footerActions);footer.add(footerActions,narrow?BorderLayout.SOUTH:BorderLayout.EAST);
                 intro.setMaximumSize(new Dimension(Integer.MAX_VALUE,intro.getPreferredSize().height));root.revalidate();
             }
         });
         Rectangle screen=GraphicsEnvironment.getLocalGraphicsEnvironment().getMaximumWindowBounds();
         if(TEST_MODE&&System.getProperty("lan.transfer.test.bounds","").matches("[0-9]{3,4}x[0-9]{3,4}")){
             String[] b=System.getProperty("lan.transfer.test.bounds").split("x");screen=new Rectangle(0,0,Integer.parseInt(b[0]),Integer.parseInt(b[1]));
         }
         frame.pack();
         frame.setMinimumSize(new Dimension(Math.min(680,screen.width),Math.min(460,screen.height)));
         frame.setSize(Math.min(1120,screen.width),Math.min(frame.getHeight(),screen.height));frame.setLocationRelativeTo(null);
         animation=new javax.swing.Timer(90,event->{labels.values().forEach(JComponent::repaint);primary.values().forEach(JComponent::repaint);});
         monitor=Executors.newSingleThreadScheduledExecutor(r->new Thread(r,"launcher-monitor"));
         monitor.scheduleWithFixedDelay(Launcher::pollNodes,0,2,TimeUnit.SECONDS);
         javax.swing.Timer sessionAnimation=animation;
         ScheduledExecutorService sessionMonitor=monitor;
         FileLock sessionLock=uiLock;FileChannel sessionChannel=uiChannel;
         frame.addWindowListener(new WindowAdapter(){
             public void windowClosing(WindowEvent event){closeMenu();}
             public void windowClosed(WindowEvent event){sessionAnimation.stop();sessionMonitor.shutdownNow();if(browserWorker!=null&&browserOwner==event.getWindow())browserWorker.shutdown();try{sessionLock.release();sessionChannel.close();}catch(IOException ignored){}}
         });
         refreshUi();frame.setVisible(!(TEST_MODE&&Boolean.getBoolean("lan.transfer.test.hidden")));
     });
 }
 public static void main(String[] args){try{
  environment();String action=args.length==0?"menu":args[0];switch(action){
   case "menu"->menu();case "serve"->serve(args[1],args.length>2?args[2]:"0.0.0.0");case "start"->start(args[1],DEVELOPMENT?System.getProperty("lan.transfer.dev.bind","0.0.0.0"):"0.0.0.0");case "learn"->start("LAB_A","127.0.0.1");case "stop"->stop(args[1]);case "stop-all"->{var failures=new ArrayList<String>();for(String r:ROLES)try{stop(r);}catch(Exception e){failures.add(e.getMessage());}if(!failures.isEmpty())throw new IOException(String.join("; ",failures));}case "ip"->{for(String ip:ips())System.out.println(ip);System.out.println(summary());}case "status"->System.out.println(summary());case "downloads"->{Files.createDirectories(ROOT.resolve("data"));Desktop.getDesktop().open(ROOT.resolve("data").toFile());}case "check"->System.out.println("Java 21, thư viện, manifest và quyền ghi hợp lệ.\n"+summary());default->throw new IOException("Lựa chọn không hợp lệ.");}
 }catch(Exception e){String m="LỖI: "+Objects.toString(e.getMessage(),"Không thể thực hiện");System.err.println(m);System.exit(1);}}
}
