from pathlib import Path
import sys,os,subprocess,psutil,json,time,hashlib,shutil,traceback
R=Path(__file__).resolve().parents[1]
D=R/'target/CK0735 Launcher';E=R/Path(os.environ.get('CK0735_EVIDENCE','target/ck0735-evidence'));E.mkdir(parents=True,exist_ok=True)
ENV=dict(os.environ,LAN_TRANSFER_TEST_BASE='32130',LAN_TRANSFER_NO_BROWSER='1',CK734_FIX='1')
os.environ.update(ENV)
J=Path('C:/Program Files/Java/jdk-21/bin')
def command(args,log,timeout=80):
 with (E/log).open('ab') as f:
  q=subprocess.run(args,cwd=D,env=ENV,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
 assert q.returncode==0,(args,q.returncode)
command([J/'javac.exe','-encoding','UTF-8','-d','classes',R/'tools/portable-final/Launcher.java'],'launcher-build.log')
import zipfile
with zipfile.ZipFile(D/'app/launcher.jar','w') as z:
 z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\nMain-Class: Launcher\n\n'.replace('\\n','\n'))
 for p in (D/'classes').glob('Launcher*.class'):
  if p.name=='Launcher.class' or p.name.startswith('Launcher$'):z.write(p,p.name)
manifest=D/'app/SHA256SUMS.txt'
manifest.write_text('\n'.join(hashlib.sha256((D/line.split('  ',1)[1]).read_bytes()).hexdigest()+'  '+line.split('  ',1)[1] for line in manifest.read_text().splitlines())+'\n')
# Explicit GUI lifecycle, independent of node lifetime.
(D/'MenuLife.java').write_text('public class MenuLife {public static void main(String[] a)throws Exception {for(int i=0;i<Integer.parseInt(a[0]);i++){Launcher.environment();Launcher.menu();Thread.sleep(250);javax.swing.SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());Thread.sleep(150);}if(a.length>1){Launcher.menu();Thread.sleep(Long.parseLong(a[1]));javax.swing.SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}}}')
command([J/'javac.exe','-cp','classes','-d','classes','MenuLife.java'],'launcher-build.log')
command([D/'runtime/bin/java.exe','-cp','classes','MenuLife','20'],'lifecycle.log',60)
(E/'lifecycle.json').write_text(json.dumps({'cycles':20,'exit':0}))
def launch(action,role):
 command([D/'runtime/bin/java.exe','-cp','classes','Launcher',action,role],'launcher-actions.log')
for i in range(10):launch('start','A');launch('stop','A')
(E/'node-cycles.json').write_text(json.dumps({'cycles':10,'exit':0}))
sys.argv=['ck0734.py','stable','32130']
import ck0734 as h
h.W=D/'data';h.W.mkdir(exist_ok=True)
h.E=E/'soak';h.E.mkdir(exist_ok=True);h.OUT=E;(E/'screenshots').mkdir(exist_ok=True)
class Process:
 def __init__(self,p):self.p=p;self.pid=p.pid
 def poll(self):return None if self.p.is_running() else 0
 def wait(self,n=10):return self.p.wait(n)
 def terminate(self):self.p.terminate()
def up(role):
 launch('start',role);h.ready(role)
 candidates=[]
 for p in psutil.process_iter(['cmdline','cwd']):
  try:
   cmd=p.info['cmdline'] or []
   if 'app/lan-transfer.jar' in cmd and 'data/'+role in cmd and Path(p.info['cwd']).resolve()==D.resolve():candidates.append(p)
  except (psutil.Error,TypeError):pass
 assert len(candidates)==1,(role,len(candidates))
 h.proc[role]=Process(candidates[0])
def down(role):launch('stop',role)
h.up=up;h.down=down
menuLog=(E/'menu-soak.log').open('wb')
menu=subprocess.Popen([D/'runtime/bin/java.exe','-cp','classes','MenuLife','0','1100000'],cwd=D,env=ENV,stdout=menuLog,stderr=subprocess.STDOUT)
try:
 h.init();h.openui();h.stable()
 h.api('R','replay/stop',{})
 h.save('replay-summary.json',h.api('R','replay'))
except Exception:
 (E/'soak-error.txt').write_text(traceback.format_exc());raise
finally:
 h.finish()
 if menu.poll() is None:menu.terminate();menu.wait(10)
 menuLog.close()
