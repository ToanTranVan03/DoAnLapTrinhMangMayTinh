from pathlib import Path
import sys,os,subprocess,psutil
R=Path(__file__).resolve().parents[1];D=R/'target/CK0735 Launcher';E=R/Path(os.environ.get('CK0735_EVIDENCE','target/ck0735-evidence'));E.mkdir(parents=True,exist_ok=True)
sys.argv=['ck0734.py','proof','32130'];os.environ['CK734_FIX']='1'
import ck0734 as h
h.W=D/'data';h.E=E/'launcher-recovery';h.E.mkdir(exist_ok=True);h.OUT=E
env=dict(os.environ,LAN_TRANSFER_TEST_BASE='32130',LAN_TRANSFER_NO_BROWSER='1')
def action(a,r):
 with (h.E/'commands.log').open('ab') as f:q=subprocess.run([D/'runtime/bin/java.exe','-cp','classes','Launcher',a,r],cwd=D,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=70)
 assert q.returncode==0
class Process:
 def __init__(self,p):self.p=p;self.pid=p.pid
 def poll(self):return None if self.p.is_running() else 0
 def wait(self,n=10):return self.p.wait(n)
 def terminate(self):self.p.terminate()
def up(r):
 action('start',r);h.ready(r)
 for p in psutil.process_iter(['cmdline','cwd']):
  try:
   cmd=p.info['cmdline'] or []
   if 'app/lan-transfer.jar' in cmd and 'data/'+r in cmd and Path(p.info['cwd']).resolve()==D.resolve():h.proc[r]=Process(p);return
  except (psutil.Error,TypeError):pass
 raise AssertionError(r)
h.up=up;h.down=lambda r:action('stop',r)
try:
 h.init();h.openui();h.functional()
 if os.environ.get('CK0735_NATIVE_CAPTURE')=='1':
  from ck0735_native_integration import capture
  capture(h)
finally:h.finish()
