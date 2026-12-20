import java.net.*;import java.util.*;import java.util.concurrent.*;import javax.swing.*;
/** Headless logic/mock-opener tests; not native Windows/browser acceptance. */
public final class LauncherAdminTest {
 static int checks;static final List<String> events=new CopyOnWriteArrayList<>();static final List<List<String>> reports=new CopyOnWriteArrayList<>();
 static void check(boolean b,String n){if(!b)throw new AssertionError(n);checks++;System.out.println("PASS "+checks+" "+n);}
 static Map<String,Launcher.NodeView> views(int bits){var map=new LinkedHashMap<String,Launcher.NodeView>();int i=0;for(String r:List.of("A","B","R")){boolean on=(bits&(1<<i++))!=0;map.put(r,new Launcher.NodeView(on?"Đang chạy":"Đã dừng",on,on,null));}return map;}
 static List<String> eligible(Map<String,Launcher.NodeView> v,Map<String,String> p){return Launcher.adminRoles(v,p,List.of("R","A","B"));}
 static void edt(Runnable r)throws Exception{SwingUtilities.invokeAndWait(r);}
 static void reset(int bits)throws Exception{edt(()->{Launcher.observed.clear();Launcher.observed.putAll(views(bits));Launcher.pending.clear();});synchronized(Launcher.adminRequests){Launcher.adminRequests.last.clear();Launcher.adminRequests.active.clear();}events.clear();reports.clear();Launcher.adminProbe=r->Launcher.observed.get(r);Launcher.browserOpener=u->events.add(u.toString());Launcher.testOpenReport=reports::add;}
 static void open(List<String> roles)throws Exception{edt(()->Launcher.openAdmins(roles));}
 static void done()throws Exception{long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(5);while(List.of("A","B","R").stream().anyMatch(Launcher.adminRequests::busy)){if(System.nanoTime()>end)throw new AssertionError("opener stuck");Thread.sleep(5);}if(Launcher.browserWorker!=null&&!Launcher.browserWorker.isShutdown())Launcher.browserWorker.submit(()->{}).get(5,TimeUnit.SECONDS);edt(()->{});}
 public static void main(String[]args)throws Exception{
  for(int mask=0;mask<8;mask++){var v=views(mask);List<String> got=eligible(v,Map.of());List<String> expected=new ArrayList<>();int i=0;for(String r:List.of("A","B","R"))if((mask&(1<<i++))!=0)expected.add(r);check(got.equals(expected),"01-08 state mask "+mask+" ordered A/B/R");}
  for(String r:List.of("A","B","R"))check(!eligible(views(7),Map.of(r,"Đang khởi động")).contains(r),"09-11 skip starting "+r);
  check(!eligible(views(7),Map.of("B","Đang dừng")).contains("B"),"12 skip stopping");
  var v=views(7);v.put("B",new Launcher.NodeView("FAILED",true,true,"Lỗi thật"));check(!eligible(v,Map.of()).contains("B"),"13 skip failed");
  v=views(7);v.put("B",new Launcher.NodeView("PORT_CONFLICT",true,false,"Cổng bận"));check(!eligible(v,Map.of()).contains("B"),"14 reject foreign owner");
  v=views(7);v.put("B",new Launcher.NodeView("CRASHED",false,false,null));check(!eligible(v,Map.of()).contains("B"),"15 skip crash");
  v=views(7);v.put("B",new Launcher.NodeView("unready",false,true,null));check(!eligible(v,Map.of()).contains("B"),"16 skip not healthy");
  check(Launcher.adminAddress("A").getPort()==Launcher.BASE+1&&Launcher.adminAddress("R").getPort()==Launcher.BASE+3,"17 actual custom base URLs");
  boolean denied=false;try{Launcher.adminAddress("LAB_A");}catch(Exception good){denied=true;}check(denied,"18 never open HTTP learning or peer port");
  var gate=new Launcher.AdminRequests();long now=System.nanoTime();check(gate.reserve(List.of("A"),now).equals(List.of("A"))&&gate.reserve(List.of("A"),now).isEmpty(),"19 double click reservation");
  boolean quiet=true;for(int n=0;n<10;n++)quiet&=gate.reserve(List.of("A"),now).isEmpty();check(quiet,"20 ten rapid clicks no duplicate");
  reset(7);open(List.of("A","B","R"));done();check(events.equals(List.of(Launcher.url("A"),Launcher.url("B"),Launcher.url("R"))),"21 mock initially closed browser opens A B R");
  reset(7);open(List.of("A","B","R"));done();check(events.size()==3,"22 mock existing browser same request contract");
  reset(7);Launcher.browserOpener=u->{events.add(u.toString());if(u.getPort()==Launcher.port("A"))throw new java.io.IOException("test failure");};open(List.of("A","B","R"));done();check(events.size()==3&&reports.size()==1&&reports.get(0).size()==1,"23 one failure does not block B/R, one report");
  reset(7);Launcher.browserOpener=u->{throw new java.io.IOException("No default browser (fixture)");};open(List.of("A","B","R"));done();check(reports.size()==1&&reports.get(0).size()==3,"24 missing browser aggregated once");
  for(String role:List.of("A","B","R")){reset(7);open(List.of(role));done();check(events.equals(List.of(Launcher.url(role))),"25-27 individual "+role);}
  reset(6);open(List.of("A","B","R"));done();check(events.equals(List.of(Launcher.url("B"),Launcher.url("R"))),"28 stop A then all");
  reset(5);open(List.of("A","B","R"));done();check(events.equals(List.of(Launcher.url("A"),Launcher.url("R"))),"29 stop B then all");
  reset(0);open(List.of("A","B","R"));done();check(events.isEmpty(),"30 all stopped no requests");
  reset(1);open(List.of("A"));done();check(events.size()==1,"31 restarted ready node opens");
  reset(7);open(List.of("A","B","R"));done();check(!Launcher.BUSY.get()&&Launcher.pending.isEmpty(),"32 download action untouched");
  reset(7);open(List.of("R"));done();check(events.size()==1&&Launcher.pending.isEmpty(),"33 recovery data untouched");
  reset(7);CountDownLatch entered=new CountDownLatch(1),release=new CountDownLatch(1);Launcher.browserOpener=u->{entered.countDown();release.await();events.add(u.toString());};open(List.of("A","B","R"));check(entered.await(2,TimeUnit.SECONDS),"34 opener worker entered");long t=System.nanoTime();edt(()->{});check(System.nanoTime()-t<TimeUnit.MILLISECONDS.toNanos(250),"34 slow opener never blocks EDT");
  open(List.of("A","B","R"));open(List.of("A"));release.countDown();done();check(events.size()==3,"34 bulk/single overlap deduplicated");
  Thread.sleep(730);events.clear();open(List.of("A"));done();check(events.equals(List.of(Launcher.url("A"))),"35 later explicit retry allowed");
  for(String r:List.of("A","B","R")){check(Launcher.roleDetail(views(7).get(r)).icon().equals("check"),"healthy detail never red "+r);check(Launcher.roleDetail(new Launcher.NodeView("Đã dừng",false,false,"")).icon().equals("info"),"blank error is info "+r);}
  check(Launcher.roleDetail(new Launcher.NodeView("failed",false,false,"Cổng TCP bị chiếm")).icon().equals("warning"),"port conflict warning icon");
  check(Launcher.roleDetail(new Launcher.NodeView("failed",false,false,"Disk failure")).icon().equals("error"),"real error retained");
  if(Launcher.browserWorker!=null)Launcher.browserWorker.shutdown();System.out.println("ADMIN OPENER TESTS PASSED ("+checks+" assertions;35 scenarios plus detail/EDT checks)");
 }
}
