"""CK07.3.4 Replay regression. Run from root with case and dedicated base port."""
from ck0734 import *
import ck0734 as harness
import sqlite3,math
MiB=1<<20
def encode(data):return json.dumps(data,separators=(',',':'),ensure_ascii=False)
def fixtureArchive(target,tag,broken=False,limit=False):
 # Distribute the requested wire size over valid snapshots with JSON whitespace.
 jobid='b'*64
 def event(i):
  step=i/count
  state='COMPLETED' if i==count else 'WAITING' if .25<=step<.4 else 'RECOVERY' if .4<=step<.55 else 'DOWNLOADING'
  n=100 if i==count else 25 if .25<=step<.55 else int(step*100)
  item=dict(state=state,received=n*MiB,size=100*MiB,chunks=100,completedChunks=n,sourceChunks={'source-1':n},pipeline={'outputVerified':i==count},performance={'sources':[dict(peer='source-1',validChunks=n,validBytes=n*MiB,state='BACKOFF' if state=='WAITING' else 'RESPONDED')]},chunkBins=[dict(total=100,verified=n,restored=25 if step>=.4 else 0)])
  return dict(version=1,id=str(i),timestamp=1700000000000+i*100,type='SNAPSHOT',jobId=jobid,payload=dict(jobs=[item],peers=['source-1'],sourceIdentity=[]))
 count=20000 if limit else math.ceil(target/16384)
 left=target-len(encode(dict(frames=[],corrupt=False,readOnly=True)))
 if limit:left=target
 entries=[];total=0
 for i in range(1,count+1):
  data=event(i);t=i*100
  if count>2 and i==2:data.update(type='FAILOVER_ATTEMPT',payload={'chunk':1,'source':'source-1'})
  goal=left//(count+1-i)
  extra=goal-len(encode(dict(seq=i,time=t,event=data)))-int(i>1)
  if limit:extra=goal-len(encode(data))
  assert extra>=0
  raw=encode(data)[:-1]+' '*extra+'}'
  if broken:raw='{'
  entries.append((tag,i,str(i),t,data['type'],raw));total+=len(raw);left-=goal
 with sqlite3.connect(W/'R/session-replay.db') as con:
  con.execute('insert into sessions values(?,?,?,?,?,?,?)',(tag,jobid,1700000000000,1700000000000+count*100,'STOPPED',total,0))
  con.executemany('insert into frames values(?,?,?,?,?,?)',entries)
 return dict(id=tag,archive=total,count=count,target=target)
def setup(sizes):
 up('R');down('R')
 items=[fixtureArchive(n,'size'+str(n)) for n in sizes]
 fixtureArchive(0,'empty');fixtureArchive(2048,'broken',True)
 up('R');return items
def request(a,suffix=''):
 u=U['R']+'/api/replay/frames?id='+a+suffix
 return requests.get(u,headers={'X-Lan-Token':TOKENS['R'],'Origin':U['R']},timeout=25)
def boundary():
 sizes=[2048,MiB,4*MiB,8*MiB-1,8*MiB,8*MiB+1,12*MiB,16*MiB,32*MiB]
 if case=='before':sizes=sizes[:7]
 else:sizes.append(64*MiB)
 items=setup(sizes)
 result=[]
 for row in items:
  pid=psutil.Process(proc['R'].pid);a=row['id']
  row.update(db=(W/'R/session-replay.db').stat().st_size,rss=pid.memory_info().rss)
  start=time.monotonic();q=request(a)
  row.update(ms=round((time.monotonic()-start)*1000,2),http=q.status_code,bytes=len(q.content),rssAfter=pid.memory_info().rss,peak=pid.memory_info().peak_wset)
  if q.ok:
   frames=q.json()['frames'];row['valid']=len(frames)==row['count'] and all(f['time']==i*100 and f['seq']==i and f['event']['id']==str(i) for i,f in enumerate(frames,1))
  result.append(row);save('boundary.json',result);print(row['target'],row['http'],row['bytes'],flush=True)
  if q.ok:assert row['valid'] and row['bytes']==row['target']
 if case!='before':post(items)
def metrics():
 vals={a['name']:a['value'] for a in cdp('Performance.getMetrics')['metrics'] if a['name'] in ['JSHeapUsedSize','Nodes','JSEventListeners','TaskDuration']}
 process=psutil.Process(proc['R'].pid)
 vals.update(rss=process.memory_info().rss,cpu=sum(process.cpu_times()[:2]),free=shutil.disk_usage(W).free)
 return vals
def post(items):
 for item in items:
  a=item['id'];q=request(a)
  assert q.status_code==(413 if item['target']==64*MiB else 200)
  if q.ok:
   got=[];end=0
   while True:
    part=request(a,'&after='+str(len(got))+'&through='+str(end));assert len(part.content)<2*MiB
    data=part.json();end=data['through'];got.extend(data['frames'])
    if len(got)>=end:break
   assert got==q.json()['frames']
 check('page equality incl 8 MiB and exact adjacent bytes')
 check('empty invalid missing',not request('empty').json()['frames'] and request('broken').json()['corrupt'] and request('absent').status_code==404 and request('empty','&after=-1').status_code==400)
 check('token required',requests.get(U['R']+'/api/replay/frames?id=empty&after=0').status_code==403)
 openui();nav(10);mode('replay');time.sleep(.6);cdp('Network.enable');size(1920,1080)
 results=[]
 for row in items:
  key=row['id'];start=time.monotonic();EVENTS.clear()
  js('LanReplay.load('+json.dumps(key)+')')
  st=js('LanReplay.stats()')
  results.append([key,time.monotonic()-start,st,metrics(),sum(e['method']=='Network.requestWillBeSent' and '/replay/frames' in e['params']['request']['url'] for e in EVENTS),js('nrWarning.textContent')])
  save('open.json',results)
  assert st['frames']==(0 if row['target']==64*MiB else row['count']),results[-1]
 x=items[-2];a=x['id']
 for bad in ['empty','broken','absent']:
  js('LanReplay.load('+json.dumps(bad)+')');check('warning '+bad,js('!!nrWarning.textContent'))
 js('Promise.all([LanReplay.load("'+a+'"),LanReplay.load("size2048")])')
 check('latest wins',js('LanReplay.stats().frames===1'))
 restart();nav(10);mode('replay');time.sleep(.5)
 js('LanReplay.load("'+a+'")');assert js('LanReplay.stats().frames')==x['count']
 check('restart 32 MiB')
 snap('fix_large');click('#nrPlay');time.sleep(.5);snap('fix_play');click('#nrPause')
 t=js('LanReplay.stats().time');time.sleep(.3);assert t>0 and js('LanReplay.stats().time')==t
 click('#nrPlay');time.sleep(.25);assert js('LanReplay.stats().time')>t
 click('#nrReset');assert js('LanReplay.stats().time')==0
 timings=[]
 for rate in ['.5','1','1.5','2']:
  value('#nrSpeed',rate);click('#nrReset');click('#nrPlay');start=time.monotonic();time.sleep(.6);click('#nrPause')
  ratio=js('LanReplay.stats().time')/1000/(time.monotonic()-start)
  check('speed '+rate+' '+str(round(ratio,2)),abs(float(rate)-ratio)<.23)
 for pct in [.1,.25,.5,.75,.9,1,.25,.5]:
  stamp=int(x['count']*100*pct);start=time.monotonic();js('LanReplay.seek('+str(stamp)+')')
  st=js('[LanReplay.stats(),nvProgress.textContent,nvAccessible.textContent]')
  timings.append([pct,(time.monotonic()-start)*1000,st]);save('seek.json',timings)
  assert st[0]['time']==stamp and st[0]['id']==a and st[0]['cursor']==stamp//100
  if pct==.5:assert 'RECOVERY' in st[2];snap('fix_recovery')
  if pct==.75:snap('fix_seek')
  if pct==1:assert 'COMPLETED' in st[2];snap('fix_end')
 js('nrMarker.selectedIndex=1;nrMarker.dispatchEvent(new Event("change"))');assert js('LanReplay.stats().time')==200
 cdp('Runtime.evaluate',dict(expression='nrFullscreen.click()',userGesture=True));until(lambda:js('!!document.fullscreenElement'));js('document.exitFullscreen()')
 for i in range(4):
  js('LanReplay.load("size2048")');js('LanReplay.load("'+a+'")')
  js('(()=>{for(let i=0;i<90;i++)LanReplay.seek((i*8191)%LanReplay.stats().duration)})()')
  mode('live');mode('replay');cdp('HeapProfiler.collectGarbage');results.append(metrics());save('cycles.json',results)
 check('90 seeks x4')
 click('#gdOpen');js('LanGuided.load("'+a+'")');assert js('LanGuided.stats().archiveFrames')==x['count']
 value('#gdChapter',18);click('#gdPlay');time.sleep(3.52);snap('fix_guided');click('#gdClose')
 cdp('Page.reload');until(lambda:js('!!window.LanLive?.healthy'));nav(10);mode('replay')
 js('void LanReplay.load("'+a+'")');nav(0);time.sleep(.5);assert not js('LanReplay.stats().active')
 down('R');nav(10);mode('replay');js('LanReplay.load("'+a+'")');check('offline',js('!!nrWarning.textContent'))
 up('R');ready('R');cdp('Page.reload');time.sleep(.7);until(lambda:js('!!window.LanLive?.healthy'))
 nav(10);mode('replay');js('LanReplay.load("'+a+'")');check('back online',js('LanReplay.stats().frames')==x['count'])
 save('errors.json',[m['method'] for m in EVENTS if m['method']=='Runtime.exceptionThrown'])
def real():
 if case=='dense':return dense()
 src=R/'target/ck734'/os.environ['CK734_PREVIOUS']/'R/session-replay.db'
 assert src.resolve().is_relative_to((R/'target/ck734').resolve()) and src.parent.parent.name.startswith(('before-','fix_stable-'))
 db=W/'R/session-replay.db';db.parent.mkdir()
 before=digest(src);shutil.copyfile(src,db)
 with sqlite3.connect(db) as c:
  a,count,total=c.execute("select session,count(*),sum(length(cast(json as blob))) from frames group by session order by 3 desc limit 1").fetchone()
  fingerprint=lambda:hashlib.sha256(''.join(f[0] for f in c.execute('select json from frames where session=? order by seq',(a,))).encode()).hexdigest()
  sha=fingerprint()
 c.close()
 up('R');openui();nav(10);mode('replay');time.sleep(.6);cdp('Network.enable')
 wire=request(a);wire.raise_for_status()
 frames=wire.json()['frames']
 with sqlite3.connect(db) as c:
  assert all(f['seq']==seq and f['time']==stamp and f.get('event')==json.loads(e) for f,(seq,stamp,e) in zip(frames,c.execute('select seq,time,json from frames where session=? order by seq',(a,)),strict=True))
  kinds=c.execute('select type,count(*) from frames where session=? group by type',(a,)).fetchall()
  save('actual.json',dict(http=wire.status_code,body=len(wire.content),archive=total,frames=count,types=kinds,equal=True))
 del frames,wire
 def heap():
  out=subprocess.check_output(['C:/Program Files/Java/jdk-21/bin/jstat.exe','-gc',str(proc['R'].pid)]).decode().splitlines()
  return dict(zip(out[0].split(),out[1].split()))
 samples=[]
 for i in range(3):
  EVENTS.clear();m=metrics();m['gc']=heap()
  start=time.monotonic()
  js('LanReplay.load("'+a+'")')
  m['elapsed']=time.monotonic()-start
  frames=js('LanReplay.stats().frames')
  assert frames==count
  requestsMade=[e['params']['request'] for e in EVENTS if e['method']=='Network.requestWillBeSent']
  assert all(q['method']=='GET' for q in requestsMade)
  m['reads']=sum('/replay/frames?' in q['url'] for q in requestsMade)
  replies=[e['params']['response'] for e in EVENTS if e['method']=='Network.responseReceived' and '/replay/frames?' in e['params']['response']['url']]
  m['pageBytes']=[int(next(v for k,v in q['headers'].items() if k.lower()=='content-length')) for q in replies]
  m['firstPageMs']=replies[0]['timing']['receiveHeadersEnd']
  click('#nrPlay');time.sleep(.6);click('#nrPause')
  if i==0 and src.parent.parent.name.startswith('fix_stable'):
   size(1920,1080);snap('fix_actual')
   js('LanGuided.show()');js('LanGuided.load('+json.dumps(a)+')');assert js('LanGuided.stats().archiveFrames')==count
   value('#gdChapter',18);click('#gdPlay');time.sleep(1.5);snap('fix_actual_guided');click('#gdClose')
  timings=[]
  for n in (10,25,50,75,90,100,25):
   start=time.monotonic();js('LanReplay.seek(LanReplay.stats().duration*'+str(n)+'/100)');timings.append((time.monotonic()-start)*1000)
  m['seekMs']=timings;m['after']=metrics();m['afterGC']=heap()
  samples.append(m);save('measurements.json',samples)
  mode('live');mode('replay');js('LanReplay.load("")');cdp('HeapProfiler.collectGarbage')
 with sqlite3.connect(db) as c:
  assert fingerprint()==sha and digest(src)==before
 c.close()
 check('archive unchanged')
 save('compatibility.json',dict(count=count,archive=total,db=src.stat().st_size,sourceSHA=before,eventsSHA=sha))
 if src.parent.parent.name.startswith('fix_stable'):return
 nav(4)
 for i in range(25):
  api('R','devices/refresh',{'ports':str(BASE+10001)})
  if js('activityLog.scrollHeight>activityLog.clientHeight+60'):break
 time.sleep(.8)
 if js('activityLog.scrollHeight>activityLog.clientHeight+60'):
  js('auto.checked=false;activityLog.scrollTop=50');time.sleep(2.3)
  off=js('activityLog.scrollTop');click('#auto');time.sleep(2.3);on=js('activityLog.scrollTop')
  save('log-scroll.json',dict(off=off,on=on))
 else:save('log-scroll.json',dict(reason='not enough rows'))

def dense():
 up('R');down('R')
 item=fixtureArchive(32*MiB,'dense',limit=True);assert item['archive']==32*MiB
 init();openui()
 data=request('dense');assert data.ok
 sourceBytes=len(data.content)
 with sqlite3.connect(W/'R/session-replay.db') as c:
  assert all(f['seq']==i and f['time']==t and f['event']==json.loads(s) for f,(i,t,s) in zip(data.json()['frames'],c.execute("select seq,time,json from frames where session='dense' order by seq"),strict=True))
 check('32 MiB event budget and 20,000 events')
 del data
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'2048'})
 measurements=[]
 for n in range(4):
  key=fixture('Đo song song '+str(n)+'.bin',16*MiB)
  harness.fileid=key;nav(10);mode('replay' if n in [1,2] else 'live');time.sleep(.35)
  t=time.monotonic();api('R','queue/add',{'id':key,'workers':'4'})
  if n in [1,2]:
   js('LanReplay.load("dense")')
   assert js('LanReplay.stats().frames')==20000
   click('#nrPlay');time.sleep(.5);click('#nrPause');js('LanReplay.seek(1000000)')
   check('midpoint',js('nvAccessible.textContent.includes("RECOVERY")&&nvProgress.textContent.includes("25/100")'))
   click('#nrPlay')
  out=waitstate('COMPLETED')
  measurements.append(dict(mode='replay' if n in [1,2] else 'live',sec=time.monotonic()-t,hash=key,output=digest(out['output']),sources=out['sources'],resources=metrics()))
  save('concurrent.json',measurements)
  assert key==measurements[-1]['output'] and sum(k>0 for k in out['sources'].values())==2
 nav(4);time.sleep(1)
 info=js('[activityLog.scrollHeight,activityLog.clientHeight,activityLog.innerText.length]')
 if info[0]>info[1]+60:
  js('auto.checked=false;activityLog.scrollTop=50;kind.dispatchEvent(new Event("change"))');time.sleep(.3)
  off=js('activityLog.scrollTop');click('#auto');js('kind.dispatchEvent(new Event("change"))');time.sleep(.3);on=js('activityLog.scrollTop')
  info.extend([off,on])
 save('log-scroll.json',info)
 nav(10);mode('replay');time.sleep(.4)
 cdp('Network.enable');EVENTS.clear()
 start=time.monotonic();js('LanReplay.load("dense")');elapsed=time.monotonic()-start
 clicks=[]
 for pct in [.1,.25,.5,.75,.9,1,.4]:
  t=time.monotonic();js('LanReplay.seek('+str(int(2000000*pct))+')')
  clicks.append([pct,time.monotonic()-t,js('[LanReplay.stats().cursor,nvProgress.textContent,nvAccessible.textContent]')])
 snap('fix_20k');click('#gdOpen');js('LanGuided.load("dense")')
 assert js('LanGuided.stats().archiveFrames')==20000
 value('#gdChapter',18);click('#gdPlay');time.sleep(3.7);snap('fix_guided20k');click('#gdClose')
 queries=[m['params']['request'] for m in EVENTS if m['method']=='Network.requestWillBeSent']
 save('dense.json',dict(bytes=sourceBytes,db=(W/'R/session-replay.db').stat().st_size,archive=item['archive'],count=item['count'],elapsed=elapsed,seeks=clicks,methods=sorted(set(q['method'] for q in queries)),paths=sorted(set(q['url'].split('?')[0].split('/api/')[-1] for q in queries)),errors=sum(e['method']=='Runtime.exceptionThrown' for e in EVENTS)))
 check('only GET',all(q['method']=='GET' for q in queries))

try:
 if case in ('before','after'):boundary()
 else:real()
finally:finish()
