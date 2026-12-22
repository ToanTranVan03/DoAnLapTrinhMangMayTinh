"""Measured loopback benchmark: Java A/B/R, real bytes, optional peer-only HTTP forwarders.
HTTP teaching profile covers controlled rate/delay/fault/availability; HTTPS/mTLS baseline is separate.
No TLS downgrade, trust bypass, synthetic result or modification to product algorithms.
"""
import ck0736_final_fix as q
from ck0736_final_fix import *
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import requests,concurrent.futures,urllib.parse,datetime,re
ONLY_E=os.getenv('CK_FINAL_BENCH_ONLY_E')=='1';SMOKE=os.getenv('CK_FINAL_BENCH_SMOKE')=='1';SIZES=[16] if SMOKE else [16,128,256];LABEL='benchmark-return-verified' if ONLY_E else ('benchmark-smoke' if SMOKE else 'benchmark');RAW=V/(LABEL+'-raw.jsonl');JAR=sha(M/'lan-transfer.jar');COLLECTED=[]
if RAW.exists():
 for line in RAW.read_text(encoding='utf8').splitlines():
  try:COLLECTED.append(json.loads(line))
  except json.JSONDecodeError:pass
DONE={(r['profile'],r['scenario'],r['mib'],r['algorithm'],r['rep']) for r in COLLECTED if r.get('jarSha256')==JAR and r.get('status')=='PASS'}

def record(row):
 row['jarSha256']=JAR;COLLECTED.append(row)
 with RAW.open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
 print('BENCH',row['profile'],row['scenario'],row['mib'],row['algorithm'],row['rep'],row['status'],round(row.get('seconds',0),3),flush=True)

def get(h,k,r='R'):return next((j for j in h.api(r,'status')['jobs'] if j['id']==k),None)
def fresh(h,k):
 j=get(h,k)
 if not j:return
 if j['running']:h.api('R','queue/action',{'id':k,'action':'cancel'});h.until(lambda:not get(h,k)['running'])
 p=Path(j['output']);h.api('R','remove',{'id':k})
 if p.exists():assert p.resolve().is_relative_to((h.W/'R/downloads').resolve());p.unlink()

def profile(name,secure,base):
 h=q.harness(LABEL+'-'+name,base,secure);base=int(h.U['A'].rsplit(':',1)[1])-1;proxies=[];control={'delay':{'A':0,'B':0},'rate':{'A':0,'B':0},'next':{'A':0,'B':0},'aAvailable':True,'aGeneration':0,'trace':[]};lock=threading.Lock();partial=False;rows=[]
 originalStart=h.start
 def start(role):
  if role!='B' or not partial:return originalStart(role)
  with (h.W/'B-partial.err').open('ab') as out:p=subprocess.Popen([str(J/'java.exe'),'-cp',q.CP,'vn.doan.laptrinhmang.Main','--auto-secure','false','--bind','127.0.0.1','--port',h.U['B'].rsplit(':',1)[1],'--data',str(h.W/'B-partial')],cwd=R,env=q.env,stdout=out,stderr=subprocess.STDOUT)
  h.ready('B');return p
 h.start=start
 try:
  if secure:h.init();endpoints=h.PEER
  else:
   for port in [base+i for i in [1,2,3,11,12]]:
    for kind in [socket.SOCK_STREAM,socket.SOCK_DGRAM]:
     with socket.socket(type=kind) as probe:probe.bind(('127.0.0.1',port))
   for role in 'ABR':h.up(role)
   for role in 'AB':
    def handler(role):
     class Proxy(BaseHTTPRequestHandler):
      protocol_version='HTTP/1.1'
      def log_message(self,*args):pass
      def handle(self):
       try:super().handle()
       except (ConnectionResetError,BrokenPipeError):pass
      def do_GET(self):
       if not self.path.startswith('/peer/'):self.send_error(403);return
       try:
        with lock:available=control['aAvailable'];generation=control['aGeneration']
        if role=='A' and not available:self.send_error(503,'Controlled source outage');return
        requested=time.time()
        if control['delay'][role]:time.sleep(control['delay'][role])
        r=requests.get(h.U[role]+self.path,timeout=8);self.send_response(r.status_code);self.send_header('Content-Type',r.headers.get('Content-Type','application/octet-stream'));self.send_header('Content-Length',str(len(r.content)));self.end_headers()
        for at in range(0,len(r.content),16384):
         block=r.content[at:at+16384];rate=control['rate'][role]
         if rate:
          with lock:now=time.monotonic();startAt=max(now,control['next'][role]);control['next'][role]=startAt+len(block)/rate
          time.sleep(max(0,startAt-time.monotonic()))
         self.wfile.write(block)
        if self.path.startswith('/peer/chunk?') and r.status_code==200:
         query=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
         with lock:control['trace'].append({'role':role,'generation':generation,'requestedEpoch':requested,'finishedEpoch':time.time(),'id':query['id'][0],'index':int(query['index'][0])})
       except requests.RequestException:
        try:self.send_error(503,'Owned test source unavailable')
        except (BrokenPipeError,ConnectionResetError,OSError):pass
       except (BrokenPipeError,ConnectionResetError,OSError):pass
     return Proxy
    server=ThreadingHTTPServer(('127.0.0.1',base+11+('AB'.index(role))),handler(role));server.daemon_threads=True;threading.Thread(target=server.serve_forever,daemon=True).start();proxies.append(server)
   endpoints={r:'http://127.0.0.1:'+str(proxies[i].server_port) for i,r in enumerate('AB')}
  ids={m:h.fixture('Benchmark-'+str(m)+'MiB.bin',m<<20) for m in SIZES};h.api('R','peers',{'peers':endpoints['A']+'\n'+endpoints['B']});cases=['E-return'] if ONLY_E else (['A-equal'] if secure else ['A-equal','B-slow','C-latency','D-offline','E-return','F-partial'])
  q.save(LABEL+'-meta-'+name+'.json',{'profile':name,'secure':secure,'sources':'Three independent actual Java JVMs; HTTP profile has peer-only forwarding to those Java sources','controlledProxy':not secure,'input':ids,'chunkBytes':1048576,'workers':4,'sourceOrderRotation':True,'warmup':'Receiver restarted per trial, then full 16MiB round-robin warm-up excluded from timing; no claim of full steady-state JIT','actualTransport':'HTTPS/mTLS' if secure else 'Explicit isolated HTTP teaching mode, no secure node auto-downgrade','jarSha256':JAR})
  def one(key,alg,limit,label,fault=None):
   h.api('R','settings',{'scheduler':alg,'downloadLimitKiB':str(limit)});state={'stop':False,'returned':False,'actions':[],'backendReceipts':{}};control['aAvailable']=True;control['aGeneration']=0;control['trace']=[];end=threading.Event();cpu={};peak=[0]
   def sample():
    while not end.wait(.075):
     total=0
     for child in list(h.proc.values()):
      try:
       p=psutil.Process(child.pid);c=p.cpu_times();t=c.user+c.system;first,last=cpu.get(p.pid,(t,t));cpu[p.pid]=(first,t);total+=p.memory_info().rss
      except psutil.Error:pass
     peak[0]=max(peak[0],total)
   monitor=threading.Thread(target=sample);monitor.start();beg=time.monotonic();begEpoch=time.time();j=None
   try:
    h.api('R','queue/add',{'id':key,'workers':'4','name':label+'.bin'})
    while time.monotonic()-beg<120:
     j=get(h,key)
     if j and state.get('returnPublishedEpoch'):
      for message in j['events']:
       if re.fullmatch(r'\S+ Khối \d+ đã xác minh từ '+re.escape(endpoints['A']),message):
        try:stamp=datetime.datetime.fromisoformat(message.split(' ')[0].replace('Z','+00:00')).timestamp()
        except ValueError:continue
        if stamp>=state['returnPublishedEpoch']:state['backendReceipts'][message]=stamp
     if j and fault and not state['stop'] and j['completedChunks']>=1 and j['state']!='COMPLETED':
      state['offRequestedEpoch']=time.time();state['cutProgress']={k:j[k] for k in ['completedChunks','received','sources','state','running']};control['aAvailable']=False;state['stop']=True;state['actions'].append(['A-terminated',time.monotonic()-beg]);h.proc['A'].terminate();h.proc['A'].wait(10);state['offExitedEpoch']=time.time()
     if fault=='E-return' and state['stop'] and not state['returned'] and j and j['state']!='COMPLETED' and time.monotonic()-beg-state['actions'][0][1]>.25:
      h.up('A');state['returnedEpoch']=time.time();state['readyProgress']=get(h,key);assert state['readyProgress']['running'] and state['readyProgress']['state']!='COMPLETED';control['aGeneration']=1;state['returnPublishedEpoch']=time.time();control['aAvailable']=True;state['returned']=True;state['actions'].append(['A-ready-again',time.monotonic()-beg])
     if j and j['state']=='COMPLETED' and not j['running']:break
     if j and j['state'] in ['FAILED','ERROR']:raise AssertionError(j['state']+': '+j['message'])
     time.sleep(.05)
    else:raise TimeoutError('Benchmark completion deadline')
    seconds=time.monotonic()-beg;assert j and j['state']=='COMPLETED' and j['completedChunks']==j['chunks'];received=sha(j['output']);assert received==key and Path(j['output']).stat().st_size==j['size'];assert not sum(b.get('restored',0) for b in j.get('chunkBins',[]));assert sum(j['sources'].values())==j['chunks']
    if fault:assert state['stop']
    if fault=='E-return':assert state['returned'] and j['completedAt']>=int(state['returnedEpoch']*1000), 'Source must be ready before backend completion'
    perf=j['performance'];values=perf.get('sources',[])
    witness=None
    if fault=='E-return':
     candidates={r['index'] for r in control['trace'] if r['role']=='A' and r['generation']==1 and r['id']==key and r['requestedEpoch']>=state['returnPublishedEpoch']}
     accepted={b['from'] for b in j['chunkBins'] if b['verified']==1 and b['to']==b['from'] and endpoints['A'] in b['requestSources']};indices=sorted(candidates & accepted)
     receipts=[{'message':message,'epoch':stamp} for message,stamp in state['backendReceipts'].items() if any(' '+str(i)+' ' in message for i in indices)]
     assert indices and receipts,'No witnessed backend acceptance from the returned source'
     detected=min(r['epoch'] for r in receipts);assert state['returnPublishedEpoch']<=detected<=j['completedAt']/1000
     witness={'offRequestedEpoch':state['offRequestedEpoch'],'offExitedEpoch':state['offExitedEpoch'],'cutProgress':state['cutProgress'],'readyEpoch':state['returnedEpoch'],'serviceRepublishedEpoch':state['returnPublishedEpoch'],'runningWhenRepublished':state['readyProgress']['running'],'completedChunksWhenReady':state['readyProgress']['completedChunks'],'firstBackendAcceptedEpoch':detected,'postReturnAcceptedIndices':indices,'postReturnChunks':len(indices),'postReturnBytes':sum(min(j['chunkSize'],j['size']-i*j['chunkSize']) for i in indices),'backendReceiptEvents':receipts,'sourceRequests':[r for r in control['trace'] if r['id']==key]}
    return {'returnEvidence':witness,'status':'PASS','seconds':seconds,'throughput':perf['networkBytes']/seconds,'goodput':sum(v['validBytes'] for v in values)/seconds,'retryRequests':j['retryRequests'],'failoverAttempts':j['failoverAttempts'],'sourceChunks':j['sources'],'validBytes':{v['peer']:v['validBytes'] for v in values},'responseMs':{v['peer']:v.get('responseMs') for v in values},'sourceSha256':key,'receivedSha256':received,'cpuSeconds':sum(b-a for a,b in cpu.values()),'peakSampledJvmRss':peak[0],'actions':state['actions'],'observedStartEpoch':begEpoch,'backendStartedAt':j['startedAt'],'backendCompletedAt':j['completedAt'],'returnedEpoch':state.get('returnedEpoch'),'returnedBeforeCompleted':(j['completedAt']>=int(state['returnedEpoch']*1000)) if state.get('returnedEpoch') else None}
   finally:end.set();monitor.join(5)
  for scenario in cases:
   control['rate']={'A':32<<20 if scenario=='B-slow' else 0,'B':8<<20 if scenario=='B-slow' else 0};control['delay']={'A':0,'B':.05 if scenario=='C-latency' else 0};control['next']={'A':0,'B':0}
   if scenario=='F-partial':
    h.down('B');partial=True;h.up('B');h.api('B','peers',{'peers':h.U['A']});h.api('B','settings',{'scheduler':'round-robin','downloadLimitKiB':'8192'})
    for mib in [x for x in SIZES if x!=16]:
     k=ids[mib];h.api('B','queue/add',{'id':k});h.until(lambda:(j:=get(h,k,'B')) and j['completedChunks']>=mib//4,90);h.api('B','queue/action',{'id':k,'action':'pause'});h.until(lambda:not get(h,k,'B')['running']);q.save('partial-'+str(mib)+'.json',get(h,k,'B'))
    # The 16MiB benchmark needs partial availability too; a separate warm-up object keeps setup balanced.
    warm=h.fixture('Warmup-16MiB.bin',16<<20,'A');h.api('B','share',{'path':str(h.W/'A/shared/Warmup-16MiB.bin')});k=ids[16];h.api('B','queue/add',{'id':k});h.until(lambda:get(h,k,'B')['completedChunks']>=4);h.api('B','queue/action',{'id':k,'action':'pause'});h.until(lambda:not get(h,k,'B')['running']);q.save('partial-16.json',get(h,k,'B'))
   else:warm=h.fixture('Warmup-16MiB.bin',16<<20)
   for mib in SIZES:
    reps=1 if SMOKE else (10 if scenario=='A-equal' and not secure else 5)
    for rep in range(reps):
     algorithms=['round-robin','rarest-first','adaptive'];algorithms=algorithms[rep%3:]+algorithms[:rep%3]
     for alg in algorithms:
      token=(name,scenario,mib,alg,rep)
      if token in DONE:continue
      host=q.resources('benchmark-current');h.down('R');h.up('R');h.api('R','peers',{'peers':endpoints['A']+'\n'+endpoints['B']});fresh(h,warm);warmRow=one(warm,'round-robin',0,'warmup-'+str(time.time_ns()));fresh(h,warm);fresh(h,ids[mib]);limit=(8192 if mib==16 else 32768) if scenario in ['D-offline','E-return'] else 0
      if scenario=='E-return':limit=({16:1024,128:8192,256:16384} if os.getenv('CK_QA_VERIFY')=='1' else {16:2048,128:16384,256:32768})[mib]
      try:row=one(ids[mib],alg,limit,scenario+'-'+str(mib)+'-'+alg+'-'+str(rep),scenario if scenario in ['D-offline','E-return'] else None)
      except Exception:row={'status':'FAIL','error':traceback.format_exc()}
      row.update(hostResources=host,profile=name,scenario=scenario,mib=mib,algorithm=alg,rep=rep,warmupExcluded=True,warmupSeconds=warmRow['seconds'],receiverLimitKiB=limit);record(row);fresh(h,ids[mib])
      if h.proc['A'].poll() is not None:h.up('A')
      q.save(LABEL+'-running.json',{'last':token,'measured':len(COLLECTED),'freeD':shutil.disk_usage('D:/').free})
  return h
 finally:
  for server in proxies:server.shutdown();server.server_close()
  h.finish()

def summarize():
 data=[r for r in COLLECTED if r.get('jarSha256')==JAR];groups={}
 for r in data:groups.setdefault((r['profile'],r['scenario'],r['mib'],r['algorithm']),[]).append(r)
 summary=[]
 for (profile,scenario,mib,alg),rows in sorted(groups.items()):
  ok=[r for r in rows if r['status']=='PASS'];x=[r['seconds'] for r in ok];summary.append({'scenario':profile+' / '+scenario+' / '+str(mib)+'MiB','algorithm':alg,'runs':len(x),'attempts':len(rows),'successRate':len(x)/len(rows),'meanSeconds':statistics.mean(x) if x else None,'medianSeconds':statistics.median(x) if x else None,'minSeconds':min(x) if x else None,'maxSeconds':max(x) if x else None,'stddevSeconds':statistics.stdev(x) if len(x)>1 else None,'p95Seconds':None,'p95Note':'Not estimated for fewer than 20 independent samples','meanGoodput':statistics.mean(r['goodput'] for r in ok) if ok else None,'retryRequests':sum(r['retryRequests'] for r in ok),'failoverAttempts':sum(r['failoverAttempts'] for r in ok)})
 q.save(LABEL+'-summary.json',{'scope':'Loopback, actual Java A/B/R. HTTP teaching profile has controlled peer forwarding; HTTPS/mTLS baseline separate. Warm-up excluded; receiver restarted per trial. Not physical LAN; no universal fastest algorithm claim.','jarSha256':JAR,'summary':summary});q.checkpoint(LABEL,'PASS' if all(r['status']=='PASS' for r in data) else 'FAIL',measured=len(data),failures=sum(r['status']!='PASS' for r in data),groups=len(groups))
if __name__=='__main__':
 q.checkpoint(LABEL,'RUNNING')
 for name,secure,base in ([('HTTP-teaching-controlled',False,34700)] if ONLY_E else [('HTTP-teaching-controlled',False,34700),('HTTPS-mTLS-baseline',True,34800)]):profile(name,secure,base);summarize()
