"""Paired controlled measurements, only after soak and other workload have exited."""
import ck0736_run as c
import os,sys,time,inspect,statistics,math,json,threading,psutil,traceback
from pathlib import Path
receipt=c.V/'web-stable-final/receipt.json'
c.checkpoint('performance-paired','WAITING_FOR_SOAK')
while not receipt.exists() or json.loads(receipt.read_text(encoding='utf8')).get('seconds',0)<1800:time.sleep(5)
while any((p.info['name'] or '').lower() in ['java.exe','javaw.exe'] and any('CK0736 Launcher' in str(x) and 'lan-transfer.jar' in str(x) for x in (p.info['cmdline'] or [])) for p in psutil.process_iter(['name','cmdline'])):time.sleep(1)
prior=json.loads((c.V/'paired-performance.json').read_text(encoding='utf8')) if os.getenv('CK0736_PERF_RESUME')=='1' else []
expected={(p,on) for p in range(-2,20) for on in [False,True]}
completed={kind for kind in ['recording','replay','replay-open'] if {(r['pair'],r['on']) for r in prior if r['comparison']==kind}==expected}
rows=[r for r in prior if r['comparison'] in completed]
h=c.harness('performance-resume' if prior else 'performance',33030)
def get(k):return next(j for j in h.api('R','status')['jobs'] if j['id']==k)
def cpu(p):
 try:a=p.cpu_times();return a.user+a.system
 except psutil.Error:return 0
try:
 h.init()
 text=(c.R/'scripts/ck0734fix.py').read_text(encoding='utf8').rsplit('\ntry:\n if case in',1)[0]
 # The synthetic session must not be expired by legitimate 30-day retention during Recording tests.
 text=text.replace('1700000000000',str(int(time.time()*1000)-2000000));exec(compile(text,'ck0734fix.py','exec'),h.__dict__)
 h.down('R');fixture=h.fixtureArchive(32<<20,'controlled32MiB',limit=True);h.up('R');h.openui();h.size(1920,1080);h.nav(10)
 h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'});k=h.fixture('CK0736 benchmark 64 MiB.bin',64<<20)
 processes=[psutil.Process(p.pid) for p in h.proc.values()]
 def one(comparison,on,pair,warmup):
  assert __import__('shutil').disk_usage(c.R).free>8*2**30
  h.api('R','replay/stop',{});h.mode('live')
  if comparison in ['replay','replay-open'] and on:h.mode('replay')
  if comparison=='replay' and on:
   h.js('LanReplay.load("controlled32MiB")');assert h.js('LanReplay.stats().frames')==20000;h.click('#nrPlay');assert h.js('LanReplay.stats().playing')
  beforeRecording=h.api('R','replay');beforeJS={x['name']:x['value'] for x in h.cdp('Performance.getMetrics')['metrics']}
  first={p.pid:cpu(p) for p in processes};peak=[0];stop=threading.Event()
  def sample():
   while not stop.wait(.075):peak[0]=max(peak[0],sum(p.memory_info().rss for p in processes if p.is_running()))
  monitor=threading.Thread(target=sample);monitor.start();t=time.monotonic()
  try:
   h.api('R','queue/add',{'id':k,'workers':'4'})
   if comparison=='recording' and on:h.api('R','replay/start',{'job':k})
   if comparison=='replay-open' and on:
    h.js('LanReplay.load("controlled32MiB")');assert h.js('LanReplay.stats().frames')==20000;h.click('#nrPlay')
   j=h.until(lambda:(x if (x:=get(k))['state']=='COMPLETED' else None),120)
   elapsed=time.monotonic()-t
  finally:stop.set();monitor.join(2)
  digest=h.digest(j['output']);assert digest==k
  rec=h.api('R','replay');afterJS={x['name']:x['value'] for x in h.cdp('Performance.getMetrics')['metrics']};h.api('R','replay/stop',{})
  row=dict(run=h.run,comparison=comparison,on=on,pair=pair,warmup=warmup,seconds=elapsed,backendActiveMillis=j.get('activeMillis'),throughputMiB=64/elapsed,cpuSeconds=sum(cpu(p)-first[p.pid] for p in processes),peakNodeRSS=peak[0],sqliteBytes=sum(p.stat().st_size for p in (h.W/'R').glob('*.db*')),droppedPending=rec['droppedPending'],sha256=digest,sources=j['sources'],rendererTaskSeconds=afterJS.get('TaskDuration',0)-beforeJS.get('TaskDuration',0),browserHeapBefore=beforeJS.get('JSHeapUsedSize'),browserHeapAfter=afterJS.get('JSHeapUsedSize'),droppedDelta=rec['droppedPending']-beforeRecording['droppedPending'],replayPreparedBeforeTiming=comparison=='replay' and on)
  rows.append(row);c.save('paired-performance.json',rows);print(comparison,pair,on,round(elapsed,3),flush=True)
  out=Path(j['output']);assert out.resolve().is_relative_to((h.W/'R/downloads').resolve());h.api('R','remove',{'id':k});out.unlink();h.mode('live')
 for comparison in ['recording','replay','replay-open']:
  if comparison in completed:continue
  for pair in range(-2,20):
   for on in ([False,True] if pair%2==0 else [True,False]):one(comparison,on,pair,pair<0)
 def stat(vals):
  a=sorted(vals);return dict(n=len(a),median=statistics.median(a),p95=a[math.ceil(.95*len(a))-1],stdev=statistics.stdev(a),min=min(a),max=max(a))
 summary={}
 for kind in ['recording','replay','replay-open']:
  item={}
  for on in [False,True]:item[str(on)]=stat([r['seconds'] for r in rows if r['comparison']==kind and r['on']==on and not r['warmup']])
  ratios=[]
  for pair in range(20):
   a={r['on']:r['seconds'] for r in rows if r['comparison']==kind and r['pair']==pair};ratios.append((a[True]/a[False]-1)*100)
  item['pairedPercent']=stat(ratios);summary[kind]=item
 c.save('paired-performance-summary.json',summary);c.checkpoint('performance-paired','PASS',pairsPerComparison=20,warmupPairs=2)
except Exception:c.checkpoint('performance-paired','FAIL',trace=traceback.format_exc());raise
finally:h.finish()

c.checkpoint("final-validation-chain","PASS",performanceResumed=True)
