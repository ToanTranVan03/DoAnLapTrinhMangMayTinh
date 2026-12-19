"""Controlled 20-pair recorder benchmark; same 32MiB file, sources, JVMs and scheduler. No browser/video."""
import ck06_final_helpers as t
import argparse,time,os,json,statistics,threading,sqlite3,psutil,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--jar',type=Path,default=t.JAR);p.add_argument('--tag',required=True);p.add_argument('--fixture',type=Path);p.add_argument('--pairs',type=int,default=20);args=p.parse_args();t.JAR=args.jar.resolve()
rows=[];size=32*1048576
if args.fixture and args.fixture.stat().st_size!=size:p.error('Fixture must be exactly 32MiB')
if args.pairs<2:p.error('At least two pairs required; use20+ for performance conclusions')
try:
 for r in 'ABR':t.start(r)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']})
 f=t.WORK/'A/shared/Controlled-32MiB.bin';os.link(args.fixture,f) if args.fixture else f.write_bytes(__import__('hashlib').shake_256(b'CK06_FINAL_CONTROLLED_V1').digest(size));os.link(f,t.WORK/'B/shared'/f.name)
 id=t.api('A','share',{'path':str(f)})['id'];assert t.api('B','share',{'path':str(t.WORK/'B/shared'/f.name)})['id']==id
 def trial(pair,enabled,warm):
  t.api('R','settings',{'downloadLimitKiB':'1','scheduler':'round-robin'});t.enqueue(id);t.qaction(id,'pause');t.until(lambda:not t.job(id)['running']);before=t.job(id);assert before['completedChunks']==0
  session=t.api('R','replay/start',{'job':id})['id'] if enabled else ''
  t.api('R','settings',{'downloadLimitKiB':'0','scheduler':'round-robin'})
  proc=psutil.Process(t.PROCS['R'].pid);cpu0=sum(proc.cpu_times()[:2]);peak=[proc.memory_info().rss];end=threading.Event()
  def sample():
   while not end.wait(.02):
    try:peak[0]=max(peak[0],proc.memory_info().rss)
    except psutil.NoSuchProcess:return
  th=threading.Thread(target=sample);th.start();begin=time.perf_counter();t.qaction(id,'resume')
  while True:
   job=t.job(id)
   if job['state'] in ['FAILED','ERROR']:raise AssertionError(job['state'])
   if job['state']=='COMPLETED' and not job['running']:break
   if time.perf_counter()-begin>45:raise TimeoutError('transfer')
   time.sleep(.01)
  wall=time.perf_counter()-begin;cpu=sum(proc.cpu_times()[:2])-cpu0;end.set();th.join();output=Path(job['output']);good=t.digest(output)==id;assert good
  stop=time.perf_counter();gaps=frames=0
  if enabled:
   t.api('R','replay/stop',{});meta=next(x for x in t.api('R','replay')['sessions'] if x['id']==session);gaps=meta['gaps'];frames=meta['frames'];assert meta['state']=='STOPPED'
   # Replay source counts and completed snapshot are sampled, so do not invent final snapshots for a sub-second job.
   assert t.api('R','replay/frames?id='+session)['readOnly']
  stopwall=time.perf_counter()-stop
  active=max(.001,(job['activeMillis']-before['activeMillis'])/1000)
  row={'pair':pair,'warmup':warm,'recording':enabled,'wallSeconds':wall,'activeSeconds':active,'queueAndPollingSeconds':wall-active,'MiBPerSecond':32/active,'receiverCPUSeconds':cpu,'peakReceiverRSSBytes':peak[0],'sqliteBytes':(t.WORK/'R/session-replay.db').stat().st_size,'recordedFrames':frames,'lostEvents':gaps,'flushStopSeconds':stopwall,'sha256Valid':good}
  rows.append(row);print('PASS',args.tag,pair,enabled,round(active,4),round(wall,4),'gaps',gaps,flush=True)
  t.api('R','remove',{'id':id});assert output.resolve().parent==(t.WORK/'R/downloads').resolve();output.unlink();time.sleep(.08)
 for pair in range(-3,args.pairs):
  for enabled in ([False,True] if pair%2==0 else [True,False]):trial(pair,enabled,pair<0)
 def stats(values):
  values=sorted(values);return {'median':statistics.median(values),'p95':values[math.ceil(.95*len(values))-1],'min':min(values),'max':max(values),'stdev':statistics.stdev(values),'cv':statistics.stdev(values)/statistics.mean(values)}
 summary={}
 for enabled in [False,True]:
  subset=[x for x in rows if x['recording']==enabled and not x['warmup']]
  summary['ON' if enabled else 'OFF']={key:stats([x[key] for x in subset]) for key in ['activeSeconds','wallSeconds','MiBPerSecond','receiverCPUSeconds','peakReceiverRSSBytes','sqliteBytes','flushStopSeconds']}
 result={'tag':args.tag,'scope':'HTTP IPv4 loopback, three owned JVMs, no SSE subscribers/browser; not physical LAN; no animation render cost mixed in','jarSha256':t.digest(t.JAR),'pairs':args.pairs,'warmupPairs':3,'fixtureBytes':size,'fixtureSha256':id,'scheduler':'round-robin','workers':4,'rows':rows,'summary':summary,'pairedActiveRatioMedian':statistics.median(next(x['activeSeconds'] for x in rows if x['pair']==i and x['recording'])/next(x['activeSeconds'] for x in rows if x['pair']==i and not x['recording']) for i in range(args.pairs)),'lostEvents':sum(x['lostEvents'] for x in rows),'allHashesValid':all(x['sha256Valid'] for x in rows)}
 (t.OUT/('benchmark-'+args.tag+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print('BENCHMARK COMPLETE',args.tag,flush=True)
finally:t.cleanup()
