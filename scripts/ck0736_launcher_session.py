"""Owned hidden Swing + real A/B/R integration. No personal browser or OS input.
Requires current isolated Maven build and ck0736_launcher_final.py unit compile.
"""
from pathlib import Path
import os,sys,time,json,subprocess,shutil,types,hashlib,inspect,traceback,psutil,requests
from websockets.sync.client import connect
R=Path(__file__).resolve().parents[1];mode=sys.argv[1];assert mode in ('states','soak')
if mode=='soak':
 # Fresh functional preflight after harness transport fixes; run sequentially before starting the clock.
 old=R/'CUOI_KY/CK07_3_6_LAUNCHER_FINAL/evidence/states';archive=old.parent/'history/states-json-transport'
 if (old/'failure.json').exists() and not archive.exists():shutil.copytree(old,archive)
 if (old/'failure.json').exists():(old/'failure.json').unlink()
 subprocess.run([sys.executable,__file__,'states'],check=True)
S=R/'target/launcher-final';M=S/'current';V=R/'CUOI_KY/CK07_3_6_LAUNCHER_FINAL/evidence'/mode;V.mkdir(parents=True,exist_ok=True)
root=S/(mode+'-'+str(time.time_ns()));root.mkdir();tmp=S/'temp';tmp.mkdir(exist_ok=True)
fixture=root/'project';(fixture/'tools/portable-final').mkdir(parents=True)
for name in ['pom.xml','tools/portable-final/Launcher.java','tools/portable-final/HUONG_DAN_NHANH.html']:
 shutil.copy2(R/name,fixture/name)
J=Path('C:/Program Files/Java/jdk-21/bin');CP=';'.join(map(str,[S/'launcher-classes',M/'classes',M/'lib/*']))
base=33600 if mode=='states' else 33700
env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp),JAVA_HOME=str(J.parent),LAN_TRANSFER_TEST_BASE=str(base),LAN_TRANSFER_NO_BROWSER='1',CK734_FIX='1')
env['JAVA_TOOL_OPTIONS']='-Xms16m -Xmx256m -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(tmp)+' -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8'
os.environ.update(env)
def save(n,x):(V/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def wait(f,seconds=90):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  if "menu" in globals() and menu.poll() is not None:raise RuntimeError("Owned Launcher test process exited: "+str(menu.returncode))
  try:
   value=f()
   if value:return value
  except (FileNotFoundError,json.JSONDecodeError,requests.ConnectionError):pass
  time.sleep(.1)
 raise TimeoutError('Owned session condition: '+str(f))
assert shutil.disk_usage('D:/').free>8*2**30
save('resources-before.json',{'freeD':shutil.disk_usage('D:/').free,'memory':psutil.virtual_memory()._asdict(),'root':str(root),'classpath':CP})
# Load existing functional harness with all mutable files redirected into this owned sandbox.
h=types.ModuleType('ck0734');h.__file__=str(R/'scripts/ck0734.py');sys.modules['ck0734']=h
oldargv=sys.argv;sys.argv=['ck0734.py',mode,str(base)]
(V/'web').mkdir(exist_ok=True)
text=(R/'scripts/ck0734.py').read_text(encoding='utf8');lines=text.splitlines()
for i,line in enumerate(lines):
 if line.startswith('R=Path(__file__)'):lines[i]='R=Path('+repr(str(R))+');E=Path('+repr(str(V/'web'))+')';break
text='\n'.join(lines).replace("W=R/'target'/'ck734'/run",'W=Path('+repr(str(root/'data'))+')')
exec(compile(text,h.__file__,'exec'),h.__dict__);sys.argv=oldargv;h.OUT=h.E;(h.OUT/'screenshots').mkdir(exist_ok=True)
profile=root/'chrome';profile.mkdir();chromeLog=(V/'chrome.log').open('wb')
chrome=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--disable-component-update','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=chromeLog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
wait(lambda:(profile/'DevToolsActivePort').exists());cdpbase='http://127.0.0.1:'+(profile/'DevToolsActivePort').read_text().splitlines()[0]
log=(V/'launcher-session.log').open('wb')
menu=subprocess.Popen([str(J/'java.exe'),'-Dlan.transfer.test=true','-Dlan.transfer.test.hidden=true','-Dlan.transfer.dev.bind=127.0.0.1','-Dlan.transfer.dev.root='+str(root),'-cp',CP,'LauncherSessionTest',str(V),cdpbase],cwd=fixture,env=env,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT,text=True,encoding='utf8')
sequence=0;commands=[]
def state():
 # A single writer truncates/replaces JSON bytes. Retry only an incomplete IPC read,
 # never a backend operation, readiness failure or business assertion.
 for attempt in range(20):
  try:return json.loads((V/'session-state.json').read_text(encoding='utf8'))
  except (FileNotFoundError,json.JSONDecodeError) as exc:last=exc;time.sleep(.005)
 raise last
def command(action):
 global sequence
 assert menu.poll() is None,'Launcher session exited'
 sequence+=1;key=str(sequence);start=time.monotonic();menu.stdin.write(key+' '+action+'\n');menu.stdin.flush();result=wait(lambda:(s if (s:=state()).get('ack')==key else None))
 commands.append({'action':action,'seconds':time.monotonic()-start,'state':result});save('commands.json',commands);return result
class Owned:
 def __init__(self,p):self.p=p;self.pid=p.pid
 def poll(self):
  try:return None if self.p.is_running() and self.p.status()!=psutil.STATUS_ZOMBIE else 0
  except psutil.Error:return 0
 def wait(self,n=10):return self.p.wait(n)
def start(role):
 command('START_'+role);h.ready(role)
 matches=[]
 for p in psutil.process_iter(['cwd','cmdline']):
  try:
   if p.info['cwd'] and Path(p.info['cwd']).resolve()==root.resolve() and 'vn.doan.laptrinhmang.Main' in (p.info['cmdline'] or []) and 'data/'+role in p.info['cmdline']:matches.append(p)
  except (psutil.Error,OSError):pass
 assert len(matches)==1,(role,len(matches));return Owned(matches[0])
def down(role):command('STOP_'+role)
h.start=start;h.down=down
# Stream fixture creation; A/B hardlinks share immutable synthetic bytes in the owned sandbox.
def fixturefile(name,n,roles='AB'):
 original=h.W/'A'/'shared'/name
 with original.open('wb') as out:
  for i in range((n+1048575)//1048576):out.write(hashlib.shake_256((name+str(i)).encode()).digest(min(1048576,n-i*1048576)))
 expected=h.digest(original)
 for role in roles:
  path=h.W/role/'shared'/name
  if role!='A':os.link(original,path)
  assert h.api(role,'share',{'path':str(path)})['id']==expected
 return expected
h.fixture=fixturefile
def browser():
 # Same dedicated browser used by the actual new Launcher command. No personal profile.
 command('OPEN');tab=wait(lambda:next((t for t in requests.get(cdpbase+'/json').json() if t.get('url','').startswith(h.U['R'])),None))
 h.BROWSER=chrome;h.ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);h.cdp('Page.bringToFront');h.cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});return cdpbase.rsplit(':',1)[1]
h.browser=browser
started=time.monotonic();passed=False
try:
 wait(lambda:state().get('frame'));command('SNAPSHOT');assert not state()['openEnabled']
 h.init();h.openui();assert state()['count'].startswith('3 / 3')
 if mode=='states':
  for role in 'ABR':command('OPEN_'+role)
  command('DETAIL_A');assert json.loads((V/'detail-last.json').read_text(encoding='utf8'))['icon']!='error'
  command('DUPLICATE_MENU');assert state()['displayableFrames']==1
  command('STOP_A');command('OPEN');command('STOP_B');command('OPEN');command('STOP_R');assert not state()['openEnabled']
  command('CONFLICT_A');command('DETAIL_A');d=json.loads((V/'detail-last.json').read_text(encoding='utf8'));assert d['icon']=='warning',d
  command('CLEAR_CONFLICT');command('FAULT_A');command('DETAIL_A');assert json.loads((V/'detail-last.json').read_text(encoding='utf8'))['icon']=='error';command('RESTORE_A');command('ALL');command('OPEN')
  for role in 'ABR':h.ready(role)
  h.fileid=h.fixture('Launcher - kiểm thử 16 MiB.bin',16*1048576);h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'512'});h.api('R','queue/add',{'id':h.fileid,'workers':'4'});h.api('R','replay/start',{'job':h.fileid})
  h.until(lambda:h.job()['completedChunks']>=3);h.down('A');n=h.job()['completedChunks'];h.until(lambda:h.job()['completedChunks']>n);h.down('B');h.waitstate('WAITING');command('OPEN');before=h.job();h.restart();after=h.job();assert after['state']=='RECOVERY' and after['completedChunks']>=before['completedChunks'];command('OPEN');save('recovery.json',{'before':before,'after':after})
  h.up('B');h.api('R','resume',{'id':h.fileid});done=h.waitstate('COMPLETED');assert sum(x>0 for x in done['sources'].values())==2;h.api('R','replay/stop',{});h.nav(10);h.mode('replay');row=h.api('R','replay')['sessions'][0];h.cdp('Network.enable');h.js('void LanReplay.load('+json.dumps(row['id'])+');true');time.sleep(4)
  beforeFrames=h.js('LanReplay.stats()');tabs=requests.get(cdpbase+'/json').json();beforeTargets=[{'id':t['id'],'url':t.get('url')} for t in tabs if t.get('url','').startswith(h.U['R'])]
  current=h.cdp('Target.getTargetInfo')['targetInfo']['targetId'];closed=[]
  for t in tabs:
   if t.get('url','').startswith(h.U['R']) and t['id']!=current:requests.get(cdpbase+'/json/close/'+t['id']);closed.append(t['id'])
  h.until(lambda:h.js('LanReplay.stats().frames')>0,10);save('browser-connection-diagnostic.json',{'receiverTabsBefore':beforeTargets,'statsBefore':beforeFrames,'closedOwnTestTabs':closed,'statsAfter':h.js('LanReplay.stats()'),'backendCompleted':done['state'],'note':'Repeated open commands created multiple long-lived SSE connections in the same test browser; removing old test tabs releases queued requests. Not a change to production tab policy.'});h.snap('real-replay');save('transfer.json',done)
 elif mode=='soak':
  source=inspect.getsource(h.stable).replace("if m['sec']>=900:break","if m['sec']>=1800:break")
  source=source.replace("  if sec>760 and 'third' not in actions:","  if sec>760 and 'third' not in actions:\n   api('R','settings',{'scheduler':'rarest-first','downloadLimitKiB':'1024'})")
  source=source.replace('  if i==26:',"  if i==45:\n   pre=job();restart();post=job();save('receiver-recovery.json',dict(before=pre,after=post));assert post['state']=='RECOVERY' and post['completedChunks']>=pre['completedChunks'];api('R','resume',{'id':fileid});actions.add('receiver recovery')\n  if i==26:")
  source=source.replace("  free=shutil.disk_usage(W).free;assert free>8*2**30","  free=shutil.disk_usage(W).free;assert free>8*2**30")
  # Sample Launcher responsiveness and duplicate window/process state without disturbing transfers.
  source=source.replace('  samples.append(m)',"  ls=launcher_sample();m['launcher']=ls;assert ls['displayableFrames']==1;assert ls['frame'];\n  samples.append(m)")
  lastOpen=[0.0];openerSamples=[]
  def launcher_sample():
   assert menu.poll() is None,'Launcher exited during soak'
   now=time.monotonic()
   if now-lastOpen[0]>90:
    before=h.job();command('OPEN');readyRole=next((r for r in 'ABR' if state()['roles'][r].get('ready') and state()['roles'][r].get('owned')),None)
    if readyRole:command('OPEN_'+readyRole)
    current=h.cdp('Target.getTargetInfo')['targetInfo']['targetId'];tabs=requests.get(cdpbase+'/json').json();keep={current};closed=[]
    # Long soak deliberately retains one tab per role. It still executes real new open requests;
    # only extra pages belonging to this dedicated test browser are closed, never personal tabs.
    for role in 'AB':
     match=next((t for t in tabs if t.get('url','').startswith(h.U[role])),None)
     if match:keep.add(match['id'])
    for t in tabs:
     if any(t.get('url','').startswith(h.U[r]) for r in 'ABR') and t['id'] not in keep:requests.get(cdpbase+'/json/close/'+t['id']);closed.append(t['id'])
    h.cdp('Page.bringToFront');after=h.job();assert after['completedChunks']>=before['completedChunks'];openerSamples.append({'at':time.time(),'before':before['completedChunks'],'after':after['completedChunks'],'closedOwnExcessTabs':closed});save('soak-open-requests.json',openerSamples);lastOpen[0]=now
   result=state();owned=[]
   for q in psutil.process_iter(['cwd','cmdline','num_threads','memory_info']):
    try:
     if q.info['cwd'] and Path(q.info['cwd']).resolve()==root.resolve() and 'java' in q.name().lower():owned.append({'pid':q.pid,'threads':q.info['num_threads'],'rss':q.info['memory_info'].rss,'cpuSeconds':sum(q.cpu_times()[:2])})
    except psutil.Error:pass
   result['ownedProcesses']=owned;ui=psutil.Process(menu.pid);result['uiRss']=ui.memory_info().rss;result['uiCpuSeconds']=sum(ui.cpu_times()[:2]);return result
  h.launcher_sample=launcher_sample;exec(compile(source,'launcher-final-30minute-soak','exec'),h.__dict__);h.stable();assert menu.poll() is None
 hashes=[]
 for row in h.api('R','status')['jobs']:
  if row['state']=='COMPLETED':
   values={r:h.digest(h.W/r/'shared'/row['name']) for r in 'AB'};values['R']=h.digest(row['output']);assert set(values.values())=={row['id']};assert sum(x>0 for x in row['sources'].values())==2
   hashes.append({'name':row['name'],'size':row['size'],'algorithm':row.get('scheduler'),'sha256':values,'sources':row['sources'],'chunks':row['completedChunks']})
 save('independent-hashes.json',hashes)
 tabs=requests.get(cdpbase+'/json').json();save('browser-tabs.json',[{'url':t.get('url'),'title':t.get('title')} for t in tabs if t.get('type')=='page'])
 for role in 'ABR':
  target=next(t for t in tabs if t.get('url','').startswith(h.U[role]));oldws=h.ws;h.ws=connect(target['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);h.cdp('Page.enable');h.snap('Admin_'+role);h.ws.close();h.ws=oldws
 passed=True
except Exception:
 failure={'trace':traceback.format_exc()}
 try:failure['lastStatus']=h.api('R','status')
 except Exception as exc:failure['statusCaptureError']=repr(exc)
 save('failure.json',failure);raise
finally:
 try:
  if menu.poll() is None:
   command('STOP_ALL');menu.stdin.write('exit EXIT\n');menu.stdin.flush();menu.wait(40)
 finally:
  try:
   if chrome.poll() is None:
    target=requests.get(cdpbase+'/json/version').json();w=connect(target['webSocketDebuggerUrl']);w.send(json.dumps({'id':1,'method':'Browser.close'}));w.close();chrome.wait(10)
  except Exception:
   if chrome.poll() is None:chrome.terminate();chrome.wait(10)
  log.close();chromeLog.close()
  if (root/'logs').exists():shutil.copytree(root/'logs',V/'node-logs',dirs_exist_ok=True)
  leftovers=[]
  for p in psutil.process_iter(['cwd','cmdline']):
   try:
    if p.info['cwd'] and Path(p.info['cwd']).resolve()==root.resolve() and 'java' in p.name().lower():leftovers.append({'pid':p.pid,'cmd':p.info['cmdline']})
   except psutil.Error:pass
  save('receipt.json',{'status':'PASS' if passed and not leftovers else 'FAIL','seconds':time.monotonic()-started,'leftovers':leftovers,'freeD':shutil.disk_usage('D:/').free,'source':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [R/'tools/portable-final/Launcher.java',R/'src/main/java/vn/doan/laptrinhmang/LanNode.java']},'type':'Loopback, hidden real Swing components and dedicated headless Chrome, not native F6 GUI or physical LAN'})
  if not leftovers:
   resolved=root.resolve();assert resolved.parent==S.resolve() and not root.is_symlink();shutil.rmtree(root)
print(mode,'PASS',flush=True)
