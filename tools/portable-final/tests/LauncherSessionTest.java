import vn.doan.laptrinhmang.DesktopMain;
import java.awt.*;import java.awt.image.*;import javax.swing.*;import javax.imageio.*;import java.nio.file.*;import java.nio.charset.*;import java.net.*;import java.net.http.*;import java.time.*;import java.util.*;import java.util.List;import java.util.concurrent.*;import java.io.*;
/** Controlled test session. Hidden Swing component + real owned JVMs; never a production command endpoint. */
public final class LauncherSessionTest {
 static Path out;static volatile String ack="";static long requestCount;static final List<String> opened=new CopyOnWriteArrayList<>();static ServerSocket conflict;
 static <T>T edt(Callable<T> task)throws Exception{FutureTask<T> f=new FutureTask<>(task);SwingUtilities.invokeAndWait(f);return f.get();}
 static String json(Object o){if(o==null)return "null";if(o instanceof Boolean||o instanceof Number)return o.toString();if(o instanceof Map<?,?>m){var l=new ArrayList<String>();m.forEach((k,v)->l.add(json(k.toString())+":"+json(v)));return "{"+String.join(",",l)+"}";}if(o instanceof Iterable<?> list){var l=new ArrayList<String>();list.forEach(x->l.add(json(x)));return "["+String.join(",",l)+"]";}return "\""+o.toString().replace("\\","\\\\").replace("\"","\\\"").replace("\n","\\n").replace("\r","\\r")+"\"";}
 static synchronized void state()throws Exception{
  long start=System.nanoTime();Map<String,Object> m=edt(()->{
   var a=new LinkedHashMap<String,Object>();a.put("ack",ack);a.put("time",System.currentTimeMillis());a.put("pid",ProcessHandle.current().pid());a.put("frame",Launcher.frame.isDisplayable());a.put("visible",Launcher.frame.isVisible());a.put("title",Launcher.frame.getTitle());a.put("count",Launcher.count.getText());a.put("busy",Launcher.BUSY.get());a.put("openEnabled",Launcher.openAll.isEnabled());a.put("openRequests",requestCount);a.put("urls",List.copyOf(opened));
   var roles=new LinkedHashMap<String,Object>();for(String r:Launcher.ROLES){var v=Launcher.observed.get(r);var row=new LinkedHashMap<String,Object>();if(v!=null){row.put("ready",v.ready());row.put("owned",v.owned());row.put("error",v.error());row.put("state",Launcher.pending.getOrDefault(r,v.status()));}roles.put(r,row);}a.put("roles",roles);
   a.put("displayableFrames",Arrays.stream(Frame.getFrames()).filter(Frame::isDisplayable).count());a.put("threads",Thread.getAllStackTraces().keySet().size());a.put("workerThreads",Thread.getAllStackTraces().keySet().stream().filter(t->t.getName().equals("launcher-browser")).count());return a;
  });m.put("edtRoundtripMillis",(System.nanoTime()-start)/1e6);Files.writeString(out.resolve("session-state.json"),json(m),StandardCharsets.UTF_8); // Reader retries incomplete JSON; Windows readers may deny atomic rename.
 }
 static void layout(Container c){c.doLayout();for(Component x:c.getComponents())if(x instanceof Container child)layout(child);}
 static void image(String name)throws Exception{edt(()->{JFrame f=Launcher.frame;f.validate();layout(f.getContentPane());var b=new BufferedImage(f.getContentPane().getWidth(),f.getContentPane().getHeight(),BufferedImage.TYPE_INT_RGB);var g=b.createGraphics();f.getContentPane().printAll(g);g.dispose();ImageIO.write(b,"png",out.resolve(name+"_component.png").toFile());return null;});}
 static void detail(String role)throws Exception{edt(()->{var d=Launcher.roleDetail(Launcher.observed.get(role));JPanel body=Launcher.dialogBody("Chi tiết vai trò "+role,d.message(),d.icon());body.setSize(body.getPreferredSize());layout(body);var b=new BufferedImage(body.getWidth()+24,body.getHeight()+24,BufferedImage.TYPE_INT_RGB);var g=b.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,b.getWidth(),b.getHeight());g.translate(12,12);body.printAll(g);g.dispose();ImageIO.write(b,"png",out.resolve("detail_"+role+"_"+d.icon()+"_component.png").toFile());Files.writeString(out.resolve("detail-last.json"),json(Map.of("role",role,"icon",d.icon(),"text",d.message())),StandardCharsets.UTF_8);return null;});}
 static void waitIdle()throws Exception{long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(65);while(Launcher.BUSY.get()){if(System.nanoTime()>end)throw new AssertionError("Managed action did not finish");Thread.sleep(60);}Launcher.pollNodes();edt(()->null);}
 public static void main(String[]args)throws Exception{
  if(!Boolean.getBoolean("lan.transfer.test"))throw new IllegalStateException("Test mode required");out=Path.of(args[0]);Files.createDirectories(out);DesktopMain.main(new String[0]);
  Launcher.testDialogHandler=(t,c,i,confirmation)->JOptionPane.OK_OPTION;
  edt(()->{for(int i=0;i<Launcher.adapters.getItemCount();i++)if(Launcher.adapters.getItemAt(i).contains("127.0.0.1"))Launcher.adapters.setSelectedIndex(i);return null;});
  Launcher.browserOpener=u->{opened.add(u.toString());requestCount++;
   if(args.length>1&&!args[1].equals("none"))try(var client=HttpClient.newHttpClient()){
    // Only a dedicated headless test Chrome CDP endpoint supplied by the test runner.
    String base=args[1];if(!base.matches("http://127\\.0\\.0\\.1:[0-9]+"))throw new IOException("Invalid test browser endpoint");
    var q=HttpRequest.newBuilder(URI.create(base+"/json/new?"+u)).PUT(HttpRequest.BodyPublishers.noBody()).timeout(Duration.ofSeconds(5)).build();if(client.send(q,HttpResponse.BodyHandlers.discarding()).statusCode()!=200)throw new IOException("Test browser refused target");
   }
   Files.writeString(out.resolve("browser-requests.jsonl"),json(Map.of("url",u.toString(),"at",System.currentTimeMillis()))+"\n",StandardCharsets.UTF_8,StandardOpenOption.CREATE,StandardOpenOption.APPEND);
  };
  var sampler=Executors.newSingleThreadScheduledExecutor();sampler.scheduleWithFixedDelay(()->{try{state();}catch(Exception e){System.err.println("STATE "+e);}},0,1,TimeUnit.SECONDS);
  try(var input=new BufferedReader(new InputStreamReader(System.in,StandardCharsets.UTF_8))){
   for(String line;(line=input.readLine())!=null;){String[] parts=line.split(" ",2);String id=parts[0],command=parts[1];
    if(command.equals("ALL"))edt(()->{Launcher.all.doClick();return null;});
    else if(command.equals("OPEN"))edt(()->{Launcher.openAll.doClick();return null;});
    else if(command.startsWith("OPEN_"))edt(()->{String role=command.substring(5);var view=Launcher.observed.get(role);if(view==null||!view.ready()||!view.owned())throw new IllegalStateException("Test OPEN requires a ready owned node; do not click its Start action");Launcher.primary.get(role).doClick();return null;});
    else if(command.startsWith("START_"))edt(()->{Launcher.primary.get(command.substring(6)).doClick();return null;});
    else if(command.startsWith("STOP_"))edt(()->{if(command.equals("STOP_ALL"))Launcher.stopAll.doClick();else Launcher.stops.get(command.substring(5)).doClick();return null;});
    else if(command.startsWith("DETAIL_"))detail(command.substring(7));
    else if(command.equals("CONFLICT_A")){conflict=new ServerSocket(Launcher.port("A"));edt(()->{Launcher.primary.get("A").doClick();return null;});}
    else if(command.equals("CLEAR_CONFLICT")){if(conflict!=null){conflict.close();conflict=null;}}
    else if(command.equals("FAULT_A")){if(Launcher.running("A"))throw new AssertionError("A must be stopped");Path data=Launcher.ROOT.resolve("data/A"),hold=Launcher.ROOT.resolve("data/A-held");Files.move(data,hold);Files.writeString(data,"Owned test: block directory creation");edt(()->{Launcher.primary.get("A").doClick();return null;});}
    else if(command.equals("RESTORE_A")){Path data=Launcher.ROOT.resolve("data/A"),hold=Launcher.ROOT.resolve("data/A-held");if(!Files.readString(data).equals("Owned test: block directory creation"))throw new AssertionError("Unknown fixture");Files.delete(data);Files.move(hold,data);Launcher.errors.remove("A");Files.deleteIfExists(Launcher.state("A").resolve("error.txt"));Launcher.pollNodes();edt(()->null);}
    else if(command.equals("DUPLICATE_MENU")){JFrame f=Launcher.frame;Launcher.menu();if(f!=Launcher.frame)throw new AssertionError("Duplicate view");}
    else if(command.equals("SNAPSHOT")){}
    else if(command.equals("EXIT")){break;}
    else throw new IllegalArgumentException(command);
    image(id+"_"+command+"_pending");waitIdle();long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(10);while(List.of("A","B","R").stream().anyMatch(Launcher.adminRequests::busy)&&System.nanoTime()<end)Thread.sleep(20);
    ack=id;state();image(id+"_"+command);System.out.println("ACK "+id+" "+command);System.out.flush();
   }
  }finally{if(conflict!=null)conflict.close();for(String role:Launcher.ROLES)try{Launcher.stop(role);}catch(Exception e){System.err.println(e.getClass().getSimpleName());}sampler.shutdownNow();edt(()->{Launcher.frame.dispose();return null;});}
 }
}
