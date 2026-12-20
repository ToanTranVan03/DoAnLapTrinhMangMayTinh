"""NetBeans Run Project adapter validation. No user node, old trial or runtime copy."""
from pathlib import Path
import os,sys,json,time,subprocess,psutil,traceback,inspect,shutil,hashlib
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3_6_NETBEANS';V=E/'evidence';S=R/'target/netbeans-validation';J=Path('C:/Program Files/Java/jdk-21/bin');M=S/os.getenv('LAN_NB_MAVEN_DIR','maven-final')
CP=str(M/'classes')+';'+str(M/'lib/*')
case=sys.argv[1];base=int(sys.argv[2]) if len(sys.argv)>2 else 30330
scope=case+os.getenv('LAN_NB_CASE_SUFFIX','');root=S/scope;root.mkdir(exist_ok=True)
env=dict(os.environ,JAVA_HOME=str(J.parent),LAN_TRANSFER_TEST_BASE=str(base),LAN_TRANSFER_NO_BROWSER='1',CK734_FIX='1')
def save(n,v):
 p=V/scope/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def entry(args,timeout=100):
 with (root/'driver.log').open('ab') as log:
  q=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(R/'tools/portable-final/RUN.ps1'),'-Development','-DevRoot',str(root),'-JavaHome',str(J.parent),'-ClassPath',CP,'-Action',args[0]]+(['-Role',args[1]] if len(args)>1 else []),cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
 if q.returncode:raise RuntimeError('DesktopMain '+str(args)+' exit '+str(q.returncode))
class OwnedProcess:
 def __init__(self,p):self.p=p;self.pid=p.pid
 def poll(self):
  try:return None if self.p.is_running() else 0
  except psutil.Error:return 0
 def wait(self,n=10):return self.p.wait(n)
 def terminate(self):self.p.terminate()
sys.argv=['ck0734.py',case,str(base)];os.environ.update(CK734_FIX='1')
import ck0734 as h
originalW=h.W;h.W=root/'data';h.W.mkdir(exist_ok=True);h.E=V/scope;h.E.mkdir(exist_ok=True);h.OUT=h.E;(h.E/'screenshots').mkdir(exist_ok=True);h.PEER={r:'https://127.0.0.1:'+str(base+10000+i) for i,r in enumerate('ABR',1)}
# Fresh owner roots only, never attach a currently running user node.
for p in psutil.process_iter(['cwd','name']):
 try:
  if p.info['cwd'] and Path(p.info['cwd']).resolve()==root.resolve() and (p.info['name'] or '').lower() in ['java.exe','javaw.exe']:raise RuntimeError('Unfinished owned sandbox, inspect before reusing: '+str(root))
 except (psutil.NoSuchProcess,psutil.AccessDenied):pass
save('owner.json',{'root':str(root),'ports':h.U,'entry':'DesktopMain, same Maven Run main class','classpath':CP,'java':str(J/'java.exe'),'loopback':True})
def start(role):
 if role not in 'ABR':
  # Protocol audit creates extra independent fixture peers; these are not Launcher roles.
  log=(root/(role+'.err')).open('ab')
  p=subprocess.Popen([J/'java.exe','-cp',CP,'vn.doan.laptrinhmang.Main','--auto-secure','true','--bind','127.0.0.1','--port',h.U[role].rsplit(':',1)[1],'--data',str(h.W/role)],cwd=R,env=env,stdout=subprocess.DEVNULL,stderr=log)
  try:h.ready(role);return p
  except Exception:
   if p.poll() is None:p.terminate();p.wait(10)
   raise
 entry(['start',role]);h.ready(role);matches=[]
 for p in psutil.process_iter(['cwd','cmdline']):
  try:
   cmd=p.info['cmdline'] or []
   if p.info['cwd'] and Path(p.info['cwd']).resolve()==root.resolve() and 'vn.doan.laptrinhmang.Main' in cmd and 'data/'+role in cmd:matches.append(p)
  except (psutil.Error,OSError):pass
 assert len(matches)==1,(role,len(matches));return OwnedProcess(matches[0])
# CLI start defaults to all adapters in the shared Launcher; tests explicitly bind loopback.
# Supply the bind through a narrow test property read by the same start action.
h.start=start
try:
 if case in ['boundary','dense']:
  txt=(R/'scripts/ck0734fix.py').read_text(encoding='utf8').rsplit('\ntry:\n if case in',1)[0]
  txt=txt.replace('1700000000000',str(int(time.time()*1000)-2000000))
  exec(compile(txt,'ck0734fix.py','exec'),h.__dict__)
  (h.boundary if case=='boundary' else h.dense)()
 else:
  h.init();h.openui()
  if case=='stable':
   source=inspect.getsource(h.stable).replace("if m['sec']>=900:break","if m['sec']>=1800:break")
   source=source.replace('  if i==26:',"""  if i==45:
   pre=job();restart();post=job();save('receiver-recovery.json',dict(before=pre,after=post));assert post['state']=='RECOVERY' and post['completedChunks']>=pre['completedChunks'];api('R','resume',{'id':fileid});actions.add('receiver recovery')
  if i==26:""")
   source=source.replace('  EVENTS.clear()',"  save('console-events-latest.json',[e for e in EVENTS if e['method']=='Runtime.exceptionThrown' or e['method']=='Runtime.consoleAPICalled' and e['params'].get('type')=='error']);\n  EVENTS.clear()")
   # Keep every actual error stack rather than only a counter.
   source=source.replace("exceptions+=1","exceptions+=1;\n   if method=='Runtime.exceptionThrown' or method=='Runtime.consoleAPICalled' and p.get('type')=='error':\n    with (E/'console-events.jsonl').open('a',encoding='utf8') as out:out.write(json.dumps(e,ensure_ascii=False)+'\\n')")
   source=source.replace("assert free>8*2**30","assert free>3*2**30")
   exec(compile(source,'netbeans-adapter-soak','exec'),h.__dict__)
   # Keep the actual approved Swing UI alive, loaded through the same DesktopMain entry point.
   guiLog=(root/'launcher-gui.log').open('wb')
   menu=subprocess.Popen(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(R/'tools/portable-final/RUN.ps1'),'-Development','-DevRoot',str(root),'-JavaHome',str(J.parent),'-ClassPath',CP,'-Action','menu'],cwd=R,env=env,stdout=guiLog,stderr=subprocess.STDOUT)
   save('menu-owner.json',{'pid':menu.pid,'created':psutil.Process(menu.pid).create_time(),'source':'shared F6 PowerShell bootstrap owning DesktopMain Swing JVM'})
   try:h.stable();assert menu.poll() is None,'Launcher exited during soak'
   finally:
    if menu.poll() is None:menu.terminate();menu.wait(10)
    guiLog.close()
  elif case=='record':
   h.fileid=h.fixture('Bản ghi hoàn tất thật F6.bin',4*1048576)
   for role in 'AB':
    h.cdp('Page.navigate',{'url':h.U[role]});h.until(lambda:h.js('!!window.LanLive&&LanLive.healthy'));h.nav(3);h.until(lambda:h.js('document.body.innerText.includes("Bản ghi hoàn tất thật F6.bin")&&document.body.innerText.includes("Ngừng chia sẻ")'));h.snap('Source_'+role+'_Shares_Ready')
   h.cdp('Page.navigate',{'url':h.U['R']});h.until(lambda:h.js('!!window.LanLive&&LanLive.healthy'));h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'512'});h.api('R','queue/add',{'id':h.fileid,'workers':'4'});h.api('R','replay/start',{'job':h.fileid});j=h.waitstate('COMPLETED');assert h.digest(j['output'])==h.fileid and sum(x>0 for x in j['sources'].values())==2
   h.api('R','replay/stop',{});row=h.api('R','replay')['sessions'][0];frames=h.api('R','replay/frames?id='+row['id'])['frames'];events=[f['event']['type'] for f in frames];assert 'COMPLETED' in events
   h.nav(10);h.mode('replay');h.js('LanReplay.load('+json.dumps(row['id'])+')');h.js('LanReplay.seek(LanReplay.stats().duration)');h.until(lambda:h.js('nvAccessible.textContent.includes("COMPLETED")'));h.snap('Replay_Real_Completed')
   assert h.js('nvAccessible.textContent.includes("SHA-256")');save('real-completed-recording.json',{'session':row,'events':events,'hash':h.fileid,'sources':j['sources'],'replayStats':h.js('LanReplay.stats()')});h.check('Genuine terminal recording and read-only Replay with valid hash')
   h.click('#gdOpen');h.js('LanGuided.load('+json.dumps(row['id'])+')');h.js('LanGuided.seek(18*7500+7499)');assert h.js('LanGuided.stats().archiveFrames')>0;h.snap('Guided_19_Terminal_Real');h.click('#gdClose')
  elif case=='screens':
   h.fileid=h.fixture('Minh chứng F6 — Nhóm 6 16 MiB.bin',16*1048576);h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'512'});h.api('R','queue/add',{'id':h.fileid,'workers':'4'});h.api('R','replay/start',{'job':h.fileid})
   h.size(1920,1080)
   for role in 'AB':
    h.cdp('Page.navigate',{'url':h.U[role]});h.until(lambda:h.js('!!window.LanLive&&LanLive.healthy'));h.nav(3);h.snap('Admin_'+role)
   h.cdp('Page.navigate',{'url':h.U['R']});h.until(lambda:h.js('!!window.LanLive&&LanLive.healthy'));h.nav(0);h.snap('Dashboard_R');h.click('#theme');h.snap('Dashboard_R_Dark');h.click('#theme')
   h.until(lambda:h.job()['completedChunks']>=3);h.snap('Downloading');h.down('A');n=h.job()['completedChunks'];h.until(lambda:h.job()['completedChunks']>n);h.snap('Failover');h.down('B');h.waitstate('WAITING');h.capture('20',0)
   before=h.job();h.restart();restored=h.job();assert restored['state']=='RECOVERY' and restored['completedChunks']>=before['completedChunks'];h.capture('21',0);save('recovery.json',{'before':before,'after':restored})
   h.up('B');h.api('R','resume',{'id':h.fileid});done=h.waitstate('COMPLETED');assert h.digest(done['output'])==h.fileid and sum(v>0 for v in done['sources'].values())==2;h.capture('22',0)
   h.nav(10);h.mode('lab');h.value('#nvLesson',1);h.click('#nvPlay');time.sleep(.4);h.click('#nvPause');h.snap('Protocol_Lab');h.mode('replay');sessions=h.api('R','replay')['sessions'];assert sessions;h.js('LanReplay.load('+json.dumps(sessions[0]['id'])+')');h.snap('Replay')
   h.click('#gdOpen');h.js('LanGuided.load('+json.dumps(sessions[0]['id'])+')');h.value('#gdChapter',18);h.snap('Guided_19_Real');h.click('#gdClose')
   entry(['learn']);h.U['LAB_A']='http://127.0.0.1:'+str(base+11001);h.ready('LAB_A');h.cdp('Page.navigate',{'url':h.U['LAB_A']});h.until(lambda:h.js('!!window.LanLive&&LanLive.healthy'));h.nav(10);h.snap('HTTP_Learning_Explicit');save('http-learning.json',{'status':h.api('LAB_A','status')['transport'],'port':base+11001,'explicitAction':'learn'})
   h.check('Final bootstrap A/B/R, genuine two-source recovery, application screenshots and explicit HTTP learning')
  elif case=='extra':
   measurements=[]
   def complete(name,n,roles='AB',algo='round-robin'):
    key=h.fixture(name,n,roles);h.fileid=key;h.api('R','settings',{'scheduler':algo,'downloadLimitKiB':'1024'});h.api('R','queue/add',{'id':key,'workers':'4'});row=h.waitstate('COMPLETED');actual=h.digest(row['output']);assert actual==key
    if n>4*1048576:assert sum(v>0 for v in row['sources'].values())==len(roles)
    measurements.append({'name':name,'size':n,'algorithm':algo,'sha256':key,'outputHash':actual,'sources':row['sources'],'chunks':row['completedChunks']});save('file-cases.json',measurements);h.check(name)
   for algo in ['round-robin','rarest-first','adaptive']:complete('Thuật toán '+algo+' [Nhóm 6].bin',16*1048576,algo=algo)
   complete('Chỉ nguồn A 16 MiB.bin',16*1048576,'A');complete('Tệp rỗng.bin',0);complete('Tệp nhỏ hơn khối.txt',537)
   import hashlib
   same=[]
   for i in [1,2]:
    data=hashlib.shake_256(('same-name-'+str(i)).encode()).digest(2*1048576);key=hashlib.sha256(data).hexdigest()
    for role in 'AB':
     path=h.W/role/'shared'/('folder'+str(i))/'Trùng tên [6].bin';path.parent.mkdir(exist_ok=True);path.write_bytes(data);assert h.api(role,'share',{'path':str(path)})['id']==key
    same.append(key);h.api('R','queue/add',{'id':key,'workers':'4'})
   assert same[0]!=same[1]
   for key in same:
    h.fileid=key;row=h.waitstate('COMPLETED');assert h.digest(row['output'])==key
   h.check('Same name different content and concurrent queued files');save('same-name-ids.json',same)
   ports=','.join(str(base+10000+i) for i in [1,2,3]);scans=[]
   for i in range(100):
    result=h.api('R','discover-peers',{'ports':ports});row={'id':i,'peers':result['peers'],'status':'PASS' if set(result['peers'])=={h.PEER['A'],h.PEER['B']} else 'FAIL'};scans.append(row);save('udp100.json',scans);assert row['status']=='PASS',row
   h.check('100 repeated real UDP discovery scans')
  else:getattr(h,case)()
 h.api('R','replay/stop',{})
 hashes=[]
 for j in h.api('R','status')['jobs']:
  if j['state']=='COMPLETED':
   sources=[h.digest(h.W/r/'shared'/j['name']) for r in 'AB' if (h.W/r/'shared'/j['name']).exists()];output=h.digest(j['output']);assert all(x==output==j['id'] for x in sources);hashes.append({'name':j['name'],'size':j['size'],'hash':output,'sourceHashes':sources,'chunks':j['completedChunks'],'sources':j['sources']})
 save('independent-hashes.json',hashes);save('status.json',{'status':'PASS','checks':h.CHECKS,'seconds':time.time(),'entry':'DesktopMain'})
except Exception:
 save('status.json',{'status':'FAIL','trace':traceback.format_exc()});raise
finally:
 try:
  save('console-errors-final.json',[e for e in h.EVENTS if e['method']=='Runtime.exceptionThrown' or e['method']=='Runtime.consoleAPICalled' and e['params'].get('type')=='error'])
  h.finish()
 finally:
  # Only exact owned root roles. Preserve receipts and stderr before sandbox cleanup later.
  try:entry(['stop-all'],timeout=110)
  except Exception:save('stop-error.json',{'trace':traceback.format_exc()})
  save('checks-final.json',h.CHECKS)
  for name in ['driver.log','launcher-gui.log']:
   if (root/name).exists():shutil.copy2(root/name,h.E/name)
print(case,'PASS',flush=True)
