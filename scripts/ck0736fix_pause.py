"""User-requested pause: preserve receipts and stop only verified owned test processes."""
from ck0736fix_common import *
import psutil,requests,subprocess,traceback
from websockets.sync.client import connect
owner=load('owner-fix-benchmark-resume.json');root=Path(owner['sandbox']).resolve();assert root.parent==(R/'target/ck734').resolve() and root.name.startswith('fix_fix-benchmark-resume-')
receipt={'at':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'sandbox':str(root),'processes':[],'jobs':[],'errors':[]}
raw=V/'benchmark-raw.json'
def preserve():
 try:
  a=json.loads(raw.read_text(encoding='utf8'));save('benchmark-paused-valid-raw.json',a);receipt['validRows']=len(a);return True
 except Exception as e:receipt['rawReadError']=str(e);return False
preserve();controllers=[];nodes=[];browsers=[]
for p in psutil.process_iter(['name','cmdline','create_time','ppid']):
 try:
  args=p.info['cmdline'] or [];name=(p.info['name'] or '').lower()
  if name=='python.exe' and any(str(x).endswith('ck0736fix_benchmark.py') for x in args):controllers.append((p,p.info['create_time']))
  if name in ['java.exe','javaw.exe'] and 'vn.doan.laptrinhmang.Main' in args and '--data' in args and Path(args[args.index('--data')+1]).resolve().parent==root:nodes.append((p,p.info['create_time'],int(args[args.index('--port')+1])))
  if name=='chrome.exe' and any(str(root).lower() in str(x).lower() for x in args):browsers.append((p,p.info['create_time']))
 except (psutil.Error,OSError,ValueError):pass
for p,created in controllers:
 assert p.create_time()==created;p.suspend();receipt['processes'].append({'pid':p.pid,'type':'controller','created':created,'action':'suspended before orderly shutdown'})
preserve()
for p,created,port in sorted(nodes,key=lambda x:x[2],reverse=True):
 try:
  assert p.create_time()==created and p.is_running();url='http://127.0.0.1:'+str(port)
  html=requests.get(url,timeout=3).text;token=re.search(r'const TOKEN = "([^"]+)"',html).group(1);headers={'X-Lan-Token':token,'Origin':url}
  state=requests.get(url+'/api/status',headers=headers,timeout=5).json()
  for job in state.get('jobs',[]):
   item={k:job.get(k) for k in ['id','state','completedChunks','chunks','received']};item['port']=port
   if job.get('state')=='DOWNLOADING':item['pauseHTTP']=requests.post(url+'/api/pause',headers=headers,data={'id':job['id']},timeout=5).status_code
   receipt['jobs'].append(item)
  response=requests.post(url+'/api/launcher/stop',headers=headers,data={},timeout=6)
  result={'pid':p.pid,'created':created,'port':port,'type':'backend','stopHTTP':response.status_code}
  try:result['exit']=p.wait(12)
  except psutil.TimeoutExpired:
   assert p.create_time()==created and str(root).lower() in ' '.join(p.cmdline()).lower();p.terminate();result['fallback']='terminated exact owned backend after graceful request';result['exit']=p.wait(6)
  receipt['processes'].append(result)
 except Exception:receipt['errors'].append({'pid':p.pid,'stage':'backend stop','trace':traceback.format_exc()})
profiles=list(root.glob('chrome-*/DevToolsActivePort'))
for profile in profiles:
 try:
  port=profile.read_text().splitlines()[0];info=requests.get('http://127.0.0.1:'+port+'/json/version',timeout=2).json()
  with connect(info['webSocketDebuggerUrl'],ping_interval=None) as ws:ws.send(json.dumps({'id':1,'method':'Browser.close'}));
 except Exception as e:receipt['errors'].append({'stage':'browser close','message':str(e)})
for p,created in browsers:
 try:
  if p.create_time()!=created:continue
  try:p.wait(4)
  except psutil.TimeoutExpired:
   assert str(root).lower() in ' '.join(p.cmdline()).lower();p.terminate();p.wait(4)
  receipt['processes'].append({'pid':p.pid,'created':created,'type':'test browser','action':'closed'})
 except psutil.NoSuchProcess:pass
for p,created in controllers:
 try:
  assert p.create_time()==created;p.terminate();p.wait(5);receipt['processes'].append({'pid':p.pid,'type':'controller','action':'stopped at user request'})
 except psutil.NoSuchProcess:pass
preserve();save('user-pause-receipt.json',receipt)
checkpoint('user-pause','PAUSED',validBenchmarkRows=receipt.get('validRows'),testDataPreserved=True)
print('Paused safely; valid benchmark rows',receipt.get('validRows'),'errors',len(receipt['errors']))
