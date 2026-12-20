from ck0736fix_common import *
import subprocess,traceback
while not (V/'same-soak-photos.json').exists():time.sleep(3)
source=S/'FixUnicodeMenu.java';compiled=S/'unicode-menu-classes';compiled.mkdir(exist_ok=True)
source.write_text('''public class FixUnicodeMenu {
 static void count(int n)throws Exception{for(int i=0;i<150;i++){var ready=new java.util.concurrent.atomic.AtomicBoolean();javax.swing.SwingUtilities.invokeAndWait(()->ready.set(Launcher.frame.isShowing()&&Launcher.count.getText().replace(" ","").startsWith(n+"/3")));if(ready.get())return;Thread.sleep(100);}throw new AssertionError("Unicode menu counter "+n);}
 public static void main(String[] a)throws Exception{
  Launcher.environment();try{Launcher.start("A","127.0.0.1");String generation=Launcher.hash(Launcher.state("A").resolve("active"));Launcher.menu();count(1);
   var closed=new java.util.concurrent.CountDownLatch(1);javax.swing.SwingUtilities.invokeAndWait(()->{Launcher.frame.addWindowListener(new java.awt.event.WindowAdapter(){public void windowClosed(java.awt.event.WindowEvent e){closed.countDown();}});Launcher.frame.dispose();});if(!closed.await(5,java.util.concurrent.TimeUnit.SECONDS))throw new AssertionError("WindowClosed missing");if(!Launcher.running("A"))throw new AssertionError("Closing menu stopped source");Launcher.menu();count(1);
   if(!generation.equals(Launcher.hash(Launcher.state("A").resolve("active"))))throw new AssertionError("Unexpected source restart");Launcher.stop("A");count(0);System.out.println("PASS Unicode Swing open/close/reopen; source generation preserved; counter1/0");
  }finally{for(String r:Launcher.ROLES)try{Launcher.stop(r);}catch(Exception ignored){}if(Launcher.frame!=null)javax.swing.SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}
 }
}''',encoding='utf8')
with (V/'unicode-menu-compile.log').open('wb') as out:q=subprocess.run([c.J/'javac.exe','-cp',c.D/'classes','-d',compiled,source],stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
assert q.returncode==0
roots={Path(r['path']) for r in load('unicode.json')};rows=[]
if (V/'unicode-menu.json').exists():
 if not (V/'unicode-menu-initial.json').exists():save('unicode-menu-initial.json',load('unicode-menu.json'))
 archive=V/'unicode-menu-attempts'/str(time.time_ns());archive.mkdir(parents=True)
 shutil.copy2(V/'unicode-menu.json',archive/'result.json')
 for log in V.glob('unicode-menu-?.log'):shutil.copy2(log,archive/log.name)
for i,p in enumerate(sorted(p for p in roots if p.name in ['Đồ án lập trình mạng','Đường dẫn con thử'])):
 row={'path':str(p),'status':'FAIL','method':'Actual native Swing windows, programmatic dispose/reopen; keyboard/mouse separately tested by native suite'}
 try:
  for helper in compiled.glob('FixUnicodeMenu*.class'):shutil.copy2(helper,p/'classes'/helper.name)
  alias=next(x for parent in Path(os.environ['TEMP']).glob('LANTransferProRuntime-*') for x in parent.iterdir() if x.is_junction() and x.resolve()==p.resolve());assert alias.resolve()==p.resolve()
  env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='34690',JAVA_HOME='C:/NoInstalledJava',PATH=os.environ['WINDIR']+'/System32;'+os.environ['WINDIR']+'/System32/WindowsPowerShell/v1.0')
  with (V/('unicode-menu-%d.log'%i)).open('wb') as out:q=subprocess.run([alias/'runtime/bin/java.exe','-cp','classes','FixUnicodeMenu'],cwd=alias,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
  row['exit']=q.returncode;assert q.returncode==0;row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc()
 rows.append(row);save('unicode-menu.json',rows)
checkpoint('unicode-native-menu','PASS' if len(rows)==2 and all(x['status']=='PASS' for x in rows) else 'FAIL')
