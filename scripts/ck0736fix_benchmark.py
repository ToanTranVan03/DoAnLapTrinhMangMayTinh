"""Before/after controlled mTLS loopback measurements; no video or package."""
from ck0736fix_common import *
import subprocess,psutil,threading,statistics,math,sys,traceback
RESUME=os.getenv('CK736FIX_BENCH_RESUME')=='1'
if RESUME:
 while not (V/'web-stable-final/receipt.json').exists():time.sleep(5)
 # A receipt is written before final cleanup; let the soak's backend JVMs exit first.
 while any(p.info['cwd'] and Path(p.info['cwd']).resolve()==c.D.resolve() and (p.info['name'] or '').lower() in ['java.exe','javaw.exe'] and 'app/lan-transfer.jar' in (p.info['cmdline'] or []) for p in psutil.process_iter(['cwd','name','cmdline'])):time.sleep(.5)
assert load('progress.json')['unicode']['status'] in ['PASS','FAIL'],'Wait for lifecycle workload before benchmarking'
assert load('progress.json')['robot']['status'] in ['PASS','FAIL','BLOCKED'],'Finish desktop workload first'
if not RESUME:
 try:c.command([sys.executable,'-X','utf8',R/'scripts/ck0736fix_keyboard.py'],'keyboard-console.log',timeout=210)
 except Exception:save('keyboard-extra-failure.json',{'trace':traceback.format_exc()})
 try:c.command([sys.executable,'-X','utf8',R/'scripts/ck0736fix_zero_photo.py'],'zero-photo-console.log',timeout=60)
 except Exception:save('zero-photo-retest-failure.json',{'trace':traceback.format_exc()})
h=c.harness('fix-benchmark-resume' if RESUME else 'fix-benchmark',34930);rows=[];phase='after' if RESUME else 'before';comparison='main';completeKeys=set()
if RESUME:
 prior=load('benchmark-raw.json');save('benchmark-attempt-'+str(time.time_ns())+'.json',prior)
 keys={(r['phase'],r['comparison'],r['mib'],r['pair']) for r in prior}
 for key in keys:
  found={r['kind'] for r in prior if (r['phase'],r['comparison'],r['mib'],r['pair'])==key};expected={'baseline','playing'} if key[1] in ['main','size-64','size-256'] else {'baseline',key[1]}
  if found==expected:completeKeys.add(key)
 rows=[r for r in prior if (r['phase'],r['comparison'],r['mib'],r['pair']) in completeKeys]
 save('benchmark-unpaired-'+str(time.time_ns())+'.json',{'reason':'Incomplete pair at interrupted attempt; retain lone sample, rerun both conditions after fresh warm-up','rows':[r for r in prior if (r['phase'],r['comparison'],r['mib'],r['pair']) not in completeKeys]})
warmStart=min([r['pair'] for r in rows if r['phase']=='after' and r['warmup']]+[-2])-2
checkpoint('benchmark','RUNNING',resumed=RESUME,preservedRows=len(rows))
save('benchmark-meta.json',{'beforeJar':c.sha(S/'before/lan-transfer.jar'),'afterJar':c.sha(S/'maven/lan-transfer.jar'),'mainMiB':128,'pairsPerPhase':20,'warmupPairs':2,'mainOrder':'A/B, B/A alternating','sources':'Java A/B, mTLS loopback, fixed JDK21','versionOrder':'before then after; all three JVMs restarted between phases','sqlitePhysicalReads':'NOT MEASURED'})
def start(role):
 jar=S/('before/lan-transfer.jar' if phase=='before' else 'maven/lan-transfer.jar')
 log=(h.W/(role+'.err')).open('ab')
 p=subprocess.Popen([c.J/'java.exe','-cp',str(jar)+';'+str(S/'maven/lib/*'),'vn.doan.laptrinhmang.Main','--auto-secure','true','--bind','127.0.0.1','--port',h.U[role].rsplit(':',1)[1],'--data',str(h.W/role)],cwd=R,stdout=subprocess.DEVNULL,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
 try:h.ready(role);return p
 except Exception:
  if p.poll() is None:p.terminate();p.wait(10)
  raise
h.start=start
def cpu(p):
 try:t=p.cpu_times();return t.user+t.system
 except psutil.Error:return 0
def gc():
 try:return subprocess.check_output([c.J/'jstat.exe','-gc',str(h.proc['R'].pid)],timeout=5).decode().strip()
 except Exception:return None
def counters():h.js('window.__fixTicks=0;const f=LanAnimation.Engine.prototype.frame;LanAnimation.Engine.prototype.frame=function(t){window.__fixTicks++;return f.call(this,t)};true')
def sqliteSize():
 total=0;missing=[]
 for p in (h.W/'R').glob('*.db*'):
  try:total+=p.stat().st_size
  except FileNotFoundError:
   if not p.name.endswith(('-wal','-shm')):raise
   missing.append(p.name)
 return total,missing
def prepare(kind):
 h.api('R','replay/stop',{});h.mode('live');h.nav(0)
 if kind in ['paused','playing','seeking','small']:
  h.nav(10);h.mode('replay');t=time.monotonic();h.js('LanReplay.load('+json.dumps('small' if kind=='small' else 'large')+')');elapsed=time.monotonic()-t
  assert h.js('LanReplay.stats().frames')==(64 if kind=='small' else 20000)
  if kind!='paused':h.click('#nrPlay')
  if kind=='seeking':h.js('window.__seekIndex=0;window.__seekTimer=setInterval(()=>{const p=[.25,.75,.5,.1,.9];LanReplay.seek(p[window.__seekIndex++%p.length]*LanReplay.stats().duration)},100);true')
  return elapsed
 if kind=='live':h.nav(10);h.mode('live')
 return 0
def one(kind,mib,pair,warmup):
 if (phase,comparison,mib,pair) in completeKeys:return
 assert shutil.disk_usage(R).free>8*2**30
 h.EVENTS.clear();apiTime=prepare(kind);k=files[mib];before=h.api('R','replay')
 replayRequests={m['params']['requestId'] for m in h.EVENTS if m.get('method')=='Network.requestWillBeSent' and '/api/replay/frames' in m['params']['request']['url']}
 replayBytes=sum(m['params'].get('encodedDataLength',0) for m in h.EVENTS if m.get('method')=='Network.loadingFinished' and m['params']['requestId'] in replayRequests);h.EVENTS.clear()
 metrics0={x['name']:x['value'] for x in h.cdp('Performance.getMetrics')['metrics']}
 nodes=[psutil.Process(p.pid) for p in h.proc.values()];chrome=[psutil.Process(h.BROWSER.pid),*psutil.Process(h.BROWSER.pid).children(recursive=True)]
 tracked=nodes+chrome;first={p.pid:cpu(p) for p in tracked};g0=gc();probe0=h.js('({time:performance.now(),ticks:__fixTicks,sse:LanLive.healthy,reconnects:LanLive.reconnects})');stop=threading.Event();samples=[]
 def sample():
  while not stop.wait(.1):
   try:samples.append({'nodeRSS':sum(p.memory_info().rss for p in nodes),'browserRSS':sum(p.memory_info().rss for p in chrome if p.is_running())})
   except psutil.Error:pass
 thread=threading.Thread(target=sample);thread.start();t=time.monotonic()
 try:
  h.api('R','queue/add',{'id':k,'workers':'4'})
  if kind=='recording':h.api('R','replay/start',{'job':k})
  job=h.until(lambda:next((j for j in h.api('R','status')['jobs'] if j['id']==k and j['state']=='COMPLETED'),None),120)
  elapsed=time.monotonic()-t
 finally:stop.set();thread.join(2)
 probe1=h.js('({time:performance.now(),ticks:__fixTicks,sse:LanLive.healthy,reconnects:LanLive.reconnects})');after=h.api('R','replay');metrics1={x['name']:x['value'] for x in h.cdp('Performance.getMetrics')['metrics']};g1=gc()
 assert h.digest(job['output'])==k
 sources=[h.digest(h.W/r/'shared'/job['name']) for r in 'AB'];assert sources==[k,k]
 observedSize,missingFiles=sqliteSize()
 row=dict(phase=phase,kind=kind,mib=mib,pair=pair,warmup=warmup,wallSeconds=elapsed,backendMillis=job['activeMillis'],throughputMiB=mib/elapsed,goodputMiB=mib/(job['activeMillis']/1000),nodeCPU=sum(cpu(p)-first[p.pid] for p in nodes),browserCPU=sum(cpu(p)-first[p.pid] for p in chrome),peakNodeRSS=max((s['nodeRSS'] for s in samples),default=0),peakBrowserRSS=max((s['browserRSS'] for s in samples),default=0),jsHeap=metrics1.get('JSHeapUsedSize'),listeners=metrics1.get('JSEventListeners'),rendererSeconds=metrics1.get('TaskDuration',0)-metrics0.get('TaskDuration',0),replayLoadSeconds=apiTime,gcBefore=g0,gcAfter=g1,sqliteBytes=observedSize,sqliteFilesDisappearedDuringProbe=missingFiles,sqliteSizeAtomic=False,droppedDelta=after['droppedPending']-before['droppedPending'],sha256=k,sourceChunks=job['sources'],frames=h.js('LanReplay.stats().frames') if kind in ['paused','playing','seeking','small'] else None,run=h.run)
 row.update(comparison=comparison,replayFrameRequests=len(replayRequests),replayEncodedBytes=replayBytes,sqlitePhysicalReads='NOT MEASURED: API requests are not physical SQLite reads')
 row.update(engineTicks=probe1['ticks']-probe0['ticks'],engineTickRate=(probe1['ticks']-probe0['ticks'])/((probe1['time']-probe0['time'])/1000),sseHealthy=probe1['sse'],sseReconnectDelta=probe1['reconnects']-probe0['reconnects'])
 rows.append(row);save('benchmark-raw.json',rows);print(phase,kind,mib,pair,round(elapsed,3),flush=True)
 h.js('clearInterval(window.__seekTimer);true');h.api('R','replay/stop',{});h.mode('live');out=Path(job['output']);assert out.resolve().is_relative_to((h.W/'R/downloads').resolve());h.api('R','remove',{'id':k});out.unlink()
try:
 h.init();h.down('R')
 text=(R/'scripts/ck0734fix.py').read_text(encoding='utf8').rsplit('\ntry:\n if case in',1)[0].replace('1700000000000',str(int(time.time()*1000)-2000000));exec(compile(text,'fixture','exec'),h.__dict__)
 h.fixtureArchive(32<<20,'large',limit=True);h.fixtureArchive(1<<20,'small');h.up('R');h.openui();h.size(1920,1080);h.cdp('Network.enable');counters()
 files={n:h.fixture('Controlled-%dMiB.bin'%n,n<<20) for n in ([128] if RESUME else [64,128,256])}
 h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'})
 for phase in ['before','after']:
  if phase=='after' and not RESUME:
   h.close()
   for role in 'RAB':h.down(role)
   for role in 'ABR':h.up(role)
   h.openui();h.size(1920,1080);h.cdp('Network.enable');counters()
  comparison='main'
  if RESUME and phase=='after':
   for warm in [warmStart,warmStart+1]:
    for kind in (['baseline','playing'] if warm%2==0 else ['playing','baseline']):one(kind,128,warm,True)
  for pair in range(-2,20):
   for kind in (['baseline','playing'] if pair%2==0 else ['playing','baseline']):one(kind,128,pair,pair<0)
  for mib in [64,256]:
   comparison='size-'+str(mib)
   for pair in range(2):
    for kind in (['baseline','playing'] if pair%2==0 else ['playing','baseline']):one(kind,mib,pair,False)
  for kind in ['paused','seeking','small','recording','live']:
   comparison=kind
   for pair in range(2):
    for condition in (['baseline',kind] if pair%2==0 else [kind,'baseline']):one(condition,128,pair,False)
 checkpoint('benchmark','PASS',transfers=len(rows),mainPairsPerPhase=20)
except Exception:checkpoint('benchmark','FAIL',trace=traceback.format_exc());raise
finally:h.finish()
