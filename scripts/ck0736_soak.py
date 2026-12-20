"""30-minute CK0736 soak; existing stable harness plus explicit receiver recovery."""
import os,sys,inspect,subprocess,psutil,time,json,traceback
from pathlib import Path
import ck0736_run as c
c.checkpoint('soak-30m-final' if os.getenv('CK0736_FINAL_BUILD') else 'soak-30m','RUNNING')
h=c.harness('stable-final' if os.getenv('CK0736_FINAL_BUILD') else 'stable',32230);h.W=c.D/'data';h.W.mkdir(exist_ok=True)
class Process:
 def __init__(self,p):self.p=p;self.pid=p.pid
 def poll(self):return None if self.p.is_running() else 0
 def wait(self,n=10):return self.p.wait(n)
 def terminate(self):self.p.terminate()
def action(a,r):c.command([c.D/'runtime/bin/java.exe','-cp','classes','Launcher',a,r],'soak-launcher.log',cwd=c.D,timeout=90)
def up(r):
 action('start',r);h.ready(r)
 matches=[]
 for p in psutil.process_iter(['cmdline','cwd']):
  try:
   cmd=p.info['cmdline'] or []
   if 'app/lan-transfer.jar' in cmd and 'data/'+r in cmd and Path(p.info['cwd']).resolve()==c.D.resolve():matches.append(p)
  except (psutil.Error,TypeError):pass
 assert len(matches)==1,(r,len(matches));h.proc[r]=Process(matches[0])
h.up=up;h.down=lambda r:action('stop',r)
src=inspect.getsource(h.stable).replace("if m['sec']>=900:break","if m['sec']>=1800:break")
insert="""  if i==45:
   pre=job();restart();post=job();save('restart-recovery.json',dict(before=pre,after=post))
   assert post['state']=='RECOVERY' and post['completedChunks']>=pre['completedChunks']
   api('R','resume',{'id':fileid});actions.add('receiver recovery')
  if i%30==0:
   rec=api('R','replay');save('recording-state-latest.json',rec)
   if not rec['active']:
    with (E/'recording-transitions.jsonl').open('a') as f:f.write(json.dumps(dict(sec=sec,sessions=rec['sessions']))+'\\n')
    api('R','replay/start',{'job':fileid});actions.add('recording restarted after interrupt/limit')
"""
src=src.replace('  if i==26:',insert+'  if i==26:')
exec(compile(src,'ck0736-soak-modifications','exec'),h.__dict__)
# Real visible Swing window retained during the complete soak.
code='public class CK0736Menu { public static void main(String[] a)throws Exception{Launcher.environment();Launcher.menu();Thread.sleep(2000000);javax.swing.SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}}'
(c.S/'CK0736Menu.java').write_text(code)
c.command([c.J/'javac.exe','-cp',c.D/'classes','-d',c.D/'classes',c.S/'CK0736Menu.java'],'soak-menu-build.log')
log=(c.V/'soak-menu.log').open('wb');menu=None
try:
 h.init();h.openui()
 menu=subprocess.Popen([c.D/'runtime/bin/java.exe','-cp','classes','CK0736Menu'],cwd=c.D,env=c.ENV,stdout=log,stderr=subprocess.STDOUT)
 c.save('soak-owner.json',dict(menuPid=menu.pid,backendPids={k:v.pid for k,v in h.proc.items()},sandbox=str(c.D/'data'),source=c.source()))
 h.stable();h.api('R','replay/stop',{});h.save('recording-final.json',h.api('R','replay'))
 proof=[]
 for job in h.api('R','status')['jobs']:
  if job['state']=='COMPLETED':
   hashes=[h.digest(h.W/r/'shared'/job['name']) for r in 'AB']+[h.digest(job['output'])]
   assert len(set(hashes))==1 and hashes[0]==job['id']
   proof.append(dict(size=job['size'],hashes=hashes,sources=job['sources'],chunks=job['completedChunks']))
 h.save('independent-hashes.json',proof)
 h.save('source-at-end.json',c.source())
 c.checkpoint('soak-30m-final' if os.getenv('CK0736_FINAL_BUILD') else 'soak-30m','PASS',receipt='evidence/web-stable/receipt.json')
except Exception:
 c.checkpoint('soak-30m-final' if os.getenv('CK0736_FINAL_BUILD') else 'soak-30m','FAIL',trace=traceback.format_exc());raise
finally:
 h.finish()
 if menu and menu.poll() is None:menu.terminate();menu.wait(10)
 log.close()
