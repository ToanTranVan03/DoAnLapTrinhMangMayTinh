"""Real JVM load staircase. One sandbox per topology, finally cleanup. HTTP loopback only."""
from pathlib import Path
from java_tools import java_tool
import subprocess,os,time,json,tempfile,shutil,socket,re,hashlib,psutil,statistics
import requests
import threading
R=Path(__file__).resolve().parents[1];OUT=R/'CUOI_KY/CK07_2/evidence/load';OUT.mkdir(parents=True,exist_ok=True);JAVA=java_tool('jlink').with_name('java.exe');rows=json.loads((OUT/'results.json').read_text()) if (OUT/'results.json').exists() else []
def safeSize(p):
 try:return p.stat().st_size
 except FileNotFoundError:return 0
def until(fn,seconds=35):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  value=fn()
  if value:return value
  time.sleep(.08)
 raise TimeoutError('fixed35second load deadline')
sseMode=os.environ.get('CK072_SSE_SUPPLEMENT')=='1'
detail=os.environ.get('CK072_DETAIL_SUPPLEMENT')=='1' or sseMode
for sources,receivers in [(1,1),(2,1),(3,1),(3,2),(5,5)]:
 if detail and (sources,receivers)!=(5,5):continue
 if not detail and all(any(x.get('sources')==sources and x.get('receivers')==receivers and x.get('maxConcurrentFiles')==c and x.get('status')=='PASS' for x in rows) for c in [1,2,3,4]):continue
 if shutil.disk_usage(R).free<8*2**30 or psutil.virtual_memory().available<2*2**30:
  rows.append({'sources':sources,'receivers':receivers,'status':'BLOCKED','reason':'resource guard'});break
 work=Path(tempfile.mkdtemp(prefix='ck072-load-',dir=R/'target'));nodes={};logfiles=[];streams={};readerThreads=[];frameCounts={};readerErrors=[];closing=threading.Event()
 def api(role,path,form=None):
  n=nodes[role];res=requests.request('GET' if form is None else 'POST',n['url']+'/api/'+path,headers={'X-Lan-Token':n['token'],'Origin':n['url']},data=form,timeout=15);res.raise_for_status();return res.json()
 try:
  for role in ['S'+str(i) for i in range(sources)]+['R'+str(i) for i in range(receivers)]:
   with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
   data=work/role;log=(work/(role+'.log')).open('wb');logfiles.append(log);p=subprocess.Popen([str(JAVA),'-Xmx128m','-jar',str(R/'target/lan-transfer.jar'),'--bind','127.0.0.1','--port',str(port),'--data',str(data)],stdout=log,stderr=subprocess.STDOUT);nodes[role]={'proc':p,'url':'http://127.0.0.1:'+str(port),'data':data}
   def ready():
    if p.poll() is not None:raise RuntimeError('JVM exited')
    try:
     m=re.search(r'const TOKEN = "([^"]+)"',requests.get(nodes[role]['url'],timeout=2).text);return m.group(1) if m else None
    except requests.ConnectionError:return None
   nodes[role]['token']=until(ready)
  ids=[];fixtures=work/'fixtures';fixtures.mkdir()
  for i,size in enumerate([256*1024,1048576,2*1048576,4*1048576]):
   f=fixtures/('Load-'+str(i)+'.bin');f.write_bytes(hashlib.shake_256(('CK072_LOAD_'+str(i)).encode()).digest(size));id=hashlib.sha256(f.read_bytes()).hexdigest();ids.append((id,size))
   for k in range(sources):dest=nodes['S'+str(k)]['data']/'shared'/f.name;os.link(f,dest);assert api('S'+str(k),'share',{'path':str(dest)})['id']==id
  for k in range(receivers):api('R'+str(k),'peers',{'peers':'\n'.join(nodes['S'+str(j)]['url'] for j in range(sources))});api('R'+str(k),'settings',{'scheduler':'adaptive','downloadLimitKiB':'1024'})
  if sseMode:
   def reader(role,res):
    try:
     for line in res.iter_lines(chunk_size=int(os.environ.get("CK072_SSE_CHUNK_BYTES","1024"))):
      if closing.is_set():break
      if line.startswith(b'data:'):frameCounts[role]+=1
    except Exception as exc:
     if not closing.is_set():readerErrors.append(type(exc).__name__)
   for k in range(receivers):
    role='R'+str(k);n=nodes[role];res=requests.get(n['url']+'/api/events',headers={'X-Lan-Token':n['token'],'Origin':n['url']},stream=True,timeout=(5,20));assert res.status_code==200;streams[role]=res;frameCounts[role]=0;th=threading.Thread(target=reader,args=(role,res),daemon=True);th.start();readerThreads.append(th)
  for concurrent in [1,2,3,4]:
   if detail and concurrent!=4:continue
   if not detail and any(x.get('sources')==sources and x.get('receivers')==receivers and x.get('maxConcurrentFiles')==concurrent and x.get('status')=='PASS' for x in rows):continue
   assert shutil.disk_usage(R).free>8*2**30
   for k in range(receivers):api('R'+str(k),'queue/settings',{'maxConcurrent':str(concurrent)})
   cpu0=sum(sum(psutil.Process(n['proc'].pid).cpu_times()[:2]) for n in nodes.values());gcBefore={role:subprocess.run([str(java_tool('jstat')),'-gc',str(n['proc'].pid)],capture_output=True,text=True).stdout for role,n in nodes.items()}
   samples=[];start=time.monotonic()
   for k in range(receivers):
    for id,size in ids:api('R'+str(k),'queue/add',{'id':id,'workers':'4'})
   jobs=[];end=start+45
   while time.monotonic()<end:
    jobs=[(role,j) for role in nodes if role.startswith('R') for j in api(role,'status')['jobs'] if j['id'] in dict(ids)];procs=[psutil.Process(n['proc'].pid) for n in nodes.values()]
    samples.append({'seconds':time.monotonic()-start,'rssBytes':sum(p.memory_info().rss for p in procs),'threads':sum(p.num_threads() for p in procs),'connections':sum(len(p.net_connections()) for p in procs),'handles':sum(p.num_handles() for p in procs),'jobSeries':[{'receiver':role,'id':j['id'],'bytes':j['received'],'bytesPerSecond':j.get('bytesPerSecond'),'activeMillis':j.get('activeMillis'),'state':j['state']} for role,j in jobs],'receivedByJob':[j['received'] for role,j in jobs],'normalizedProgress':[j['received']/j['size'] if j['size'] else 1 for role,j in jobs],'sqliteBytes':sum(safeSize(f) for f in work.rglob('*') if f.is_file() and ('.db' in f.name or f.name.endswith(('-wal','-shm')))),'dashboardEvents':[api('R'+str(k),'dashboard').get('events',{}) for k in range(receivers)]})
    if len(jobs)==len(ids)*receivers and all(j['state']=='COMPLETED' for role,j in jobs):break
    if any(j['state'] in ['ERROR','FAILED'] for role,j in jobs):break
    assert shutil.disk_usage(R).free>8*2**30;time.sleep(.25)
   elapsed=time.monotonic()-start;hashes=[]
   for role,j in jobs:
    f=Path(j['output']);actual=hashlib.file_digest(f.open('rb'),'sha256').hexdigest() if f.exists() else None;hashes.append({'receiver':role,'id':j['id'],'actual':actual,'match':actual==j['id']})
   progress=samples[len(samples)//2]['normalizedProgress'];fair=sum(progress)**2/(len(progress)*sum(x*x for x in progress)) if progress and sum(x*x for x in progress)>0 else None
   row={'detailedSupplement':detail,'sseSubscribersPerReceiver':1 if sseMode else 0,'sseReaderChunkBytes':int(os.environ.get('CK072_SSE_CHUNK_BYTES','1024')) if sseMode else None,'sseFrames':dict(frameCounts),'sseReaderErrors':list(readerErrors),'sources':sources,'receivers':receivers,'maxConcurrentFiles':concurrent,'seconds':elapsed,'payloadBytes':sum(size for id,size in ids)*receivers,'cpuSecondsAllJVM':sum(sum(psutil.Process(n['proc'].pid).cpu_times()[:2]) for n in nodes.values())-cpu0,'peakRSSBytes':max(x['rssBytes'] for x in samples),'jainNormalizedProgressMidSample':fair,'completionRate':sum(j['state']=='COMPLETED' for role,j in jobs)/(len(ids)*receivers),'hashes':hashes,'status':'PASS' if len(hashes)==len(ids)*receivers and all(h['match'] for h in hashes) else 'FAIL','samples':samples,'gcBefore':gcBefore,'gcAfter':{role:subprocess.run([str(java_tool('jstat')),'-gc',str(n['proc'].pid)],capture_output=True,text=True).stdout for role,n in nodes.items()},'scope':'real independent JVMs on one laptop,HTTP loopback,not physical LAN;1024KiB/s per receiver;128MiB max Java heap per JVM'};row['goodputBytesPerSecond']=row['payloadBytes']/elapsed;rows.append(row);(OUT/'results.json').write_text(json.dumps(rows,indent=2));print(sources,receivers,concurrent,row['status'],round(elapsed,2),flush=True)
   for role,j in jobs:
    api(role,'remove',{'id':j['id']});f=Path(j['output']);assert f.resolve().parent==(nodes[role]['data']/'downloads').resolve();f.unlink(missing_ok=True)
 finally:
  closing.set()
  for res in streams.values():res.close()
  for th in readerThreads:th.join(timeout=3)
  for role,n in nodes.items():
   if n['proc'].poll() is None:
    try:api(role,'launcher/stop',{});n['proc'].wait(timeout=15)
    except Exception:n['proc'].kill();n['proc'].wait()
  for f in logfiles:f.close()
  for f in work.glob('*.log'):shutil.copyfile(f,OUT/(str(sources)+'S-'+str(receivers)+'R-'+f.name))
  assert work.resolve().parent==(R/'target').resolve();shutil.rmtree(work)
(OUT/'cleanup.json').write_text(json.dumps({'removedTopologies':5,'remainingSandbox':False,'freeAfter':shutil.disk_usage(R).free}))
