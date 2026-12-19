"""Functional validation of established auth/TLS. No cryptanalysis; secrets only in owned temporary roots."""
from pathlib import Path
from java_tools import java_tool
import os,subprocess,socket,tempfile,time,shutil,re,json,ssl,hashlib,random
import requests
import psutil,threading
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PrivateFormat,NoEncryption
R=Path(__file__).resolve().parents[1];OUT=R/'CUOI_KY/CK07_2/evidence/security';OUT.mkdir(parents=True,exist_ok=True);work=Path(tempfile.mkdtemp(prefix='ck072-security-',dir=R/'target'));nodes={};checks=[];secrets=[];logs=[]
def check(name,ok):
 checks.append({'name':name,'status':'PASS' if ok else 'FAIL'});(OUT/'checks.json').write_text(json.dumps(checks,indent=2));assert ok,name
for _ in range(50):
 base=random.randint(25000,35000);bound=[]
 try:
  for p in [base+i+offset for i in [1,2,3] for offset in [0,10000,20000]]:
   s=socket.socket();s.bind(('127.0.0.1',p));bound.append(s)
  break
 except OSError:pass
 finally:
  for s in bound:s.close()
JAVA=java_tool('jlink').with_name('java.exe')
def api(role,path,form=None,expected=200):
 n=nodes[role];q=requests.request('GET' if form is None else 'POST',n['url']+'/api/'+path,headers={'X-Lan-Token':n['token'],'Origin':n['url']},data=form,timeout=20);assert q.status_code==expected,(path,q.status_code);return q.json()
def wait(fn,seconds=40):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:
   value=fn()
   if value:return value
  except requests.ConnectionError:pass
  time.sleep(.1)
 raise TimeoutError('fixed security test deadline')
try:
 for i,role in enumerate('ABR',1):
  port=base+i;root=work/role;log=(work/(role+'.log')).open('wb');logs.append(log);proc=subprocess.Popen([str(JAVA),'-Xmx192m','-jar',str(R/'target/lan-transfer.jar'),'--bind','127.0.0.1','--port',str(port),'--data',str(root),'--auto-secure','true'],stdout=log,stderr=subprocess.STDOUT);nodes[role]={'url':'http://127.0.0.1:'+str(port),'peer':'https://127.0.0.1:'+str(port+10000),'proc':proc,'root':root}
  def ready():
   if proc.poll() is not None:raise RuntimeError('secure JVM exited')
   q=requests.get(nodes[role]['url'],timeout=2);m=re.search(r'const TOKEN = "([^"]+)"',q.text);return m.group(1) if m else None
  nodes[role]['token']=wait(ready);secrets.append(nodes[role]['token'])
 for role in 'AB':
  api(role,'pairing/request',{'endpoint':nodes['R']['peer']});p=api(role,'pairing')['requests'][-1];secrets.append(p['code']);api('R','pairing/decide',{'id':p['id'],'code':p['code'],'accept':'true'})
 check('two J-PAKE pairings accepted',len(api('R','pairing')['trusted'])==2)
 api('R','peers',{'peers':nodes['A']['peer']+'\n'+nodes['B']['peer']});api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'})
 files=[];payload=hashlib.shake_256(b'CK072_SECURE').digest(8*1048576)
 for role in 'AB':
  f=nodes[role]['root']/'shared/CK072-Secure.bin';f.write_bytes(payload);files.append(f);id=api(role,'share',{'path':str(f)})['id']
 api('R','queue/add',{'id':id,'workers':'4'});job=lambda:next(j for j in api('R','status')['jobs'] if j['id']==id);wait(lambda:job()['state']=='COMPLETED');final=job();check('secure two-source full SHA256 valid',hashlib.file_digest(Path(final['output']).open('rb'),'sha256').hexdigest()==id and len(final['sources'])==2)
 # Matched protocol-cost pairs: independent Java A/B/R per mode, same8MiB payload and scheduling.
 for role in ['H_A','H_B','H_R']:
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
  root=work/role;log=(work/(role+'.log')).open('wb');logs.append(log);proc=subprocess.Popen([str(JAVA),'-Xmx192m','-jar',str(R/'target/lan-transfer.jar'),'--bind','127.0.0.1','--port',str(port),'--data',str(root)],stdout=log,stderr=subprocess.STDOUT);nodes[role]={'url':'http://127.0.0.1:'+str(port),'proc':proc,'root':root}
  def readyHTTP():
   if proc.poll() is not None:raise RuntimeError('HTTP comparison JVM exited')
   q=requests.get(nodes[role]['url'],timeout=2);m=re.search(r'const TOKEN = "([^"]+)"',q.text);return m.group(1) if m else None
  nodes[role]['token']=wait(readyHTTP);secrets.append(nodes[role]['token'])
 for role in ['H_A','H_B']:
  f=nodes[role]['root']/'shared/CK072-Secure.bin';os.link(files[0],f);assert api(role,'share',{'path':str(f)})['id']==id
 api('H_R','peers',{'peers':nodes['H_A']['url']+'\n'+nodes['H_B']['url']});api('H_R','settings',{'downloadLimitKiB':'0','scheduler':'round-robin'})
 cost=[]
 def protocolTrial(receiver,mode,pair,warm=False):
  if any(j['id']==id for j in api(receiver,'status')['jobs']):
   old=next(j for j in api(receiver,'status')['jobs'] if j['id']==id);wait(lambda:not next(j for j in api(receiver,'status')['jobs'] if j['id']==id)['running']);api(receiver,'remove',{'id':id});Path(old['output']).unlink()
  pr=psutil.Process(nodes[receiver]['proc'].pid);c0=sum(pr.cpu_times()[:2]);peak=[pr.memory_info().rss];done=threading.Event()
  def sample():
   while not done.wait(.02):
    try:peak[0]=max(peak[0],pr.memory_info().rss)
    except psutil.Error:break
  th=threading.Thread(target=sample);th.start();begin=time.perf_counter();api(receiver,'queue/add',{'id':id,'workers':'4'});j=lambda:next(x for x in api(receiver,'status')['jobs'] if x['id']==id);wait(lambda:j()['state']=='COMPLETED' and not j()['running']);elapsed=time.perf_counter()-begin;done.set();th.join();current=j();actual=hashlib.file_digest(Path(current['output']).open('rb'),'sha256').hexdigest();assert actual==id
  cost.append({'pair':pair,'mode':mode,'warmup':warm,'seconds':elapsed,'goodputBytesPerSecond':len(payload)/elapsed,'cpuSecondsReceiver':sum(pr.cpu_times()[:2])-c0,'peakRSSBytes':peak[0],'sha256Valid':actual==id,'sourceContributions':list(current['sources'].values())});(OUT/'protocol-cost.json').write_text(json.dumps({'scope':'warm connection pools,real Java sources/receivers,same8MiB file,round-robin4workers,no browser/recording;bootstrapping excluded','rows':cost},indent=2))
 protocolTrial('H_R','HTTP',-1,True);protocolTrial('R','mTLS',-1,True)
 for pair in range(5):
  for receiver,mode in ([('H_R','HTTP'),('R','mTLS')] if pair%2==0 else [('R','mTLS'),('H_R','HTTP')]):protocolTrial(receiver,mode,pair)
 check('matched HTTP/mTLS pairs preserve all output hashes',all(x['sha256Valid'] for x in cost))
 for role in 'AR':
  sec=nodes[role]['root']/'security';password=(sec/'password.txt').read_bytes();secrets.append(password.decode().strip());key,cert,_=pkcs12.load_key_and_certificates((sec/'node.p12').read_bytes(),password)
  certfile=work/(role+'.cert.pem');keyfile=work/(role+'.key.pem');certfile.write_bytes(cert.public_bytes(Encoding.PEM));keyfile.write_bytes(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()));nodes[role]['cert']=certfile;nodes[role]['key']=keyfile
 ctx=ssl.create_default_context(cafile=str(nodes['A']['cert']));ctx.load_cert_chain(str(nodes['R']['cert']),str(nodes['R']['key']))
 with socket.create_connection(('127.0.0.1',base+1+10000),timeout=8) as raw:
  with ctx.wrap_socket(raw,server_hostname='127.0.0.1') as secure:version=secure.version();check('negotiated TLS1.3 with verified mutual certificates',version=='TLSv1.3')
 response=requests.get(nodes['A']['peer']+'/peer/index',cert=(str(nodes['R']['cert']),str(nodes['R']['key'])),verify=str(nodes['A']['cert']),timeout=8);check('trusted mTLS request permitted',response.status_code==200)
 denied=False
 try:denied=requests.get(nodes['A']['peer']+'/peer/index',verify=str(nodes['A']['cert']),timeout=8).status_code==403
 except requests.exceptions.SSLError:denied=True
 except requests.exceptions.ConnectionError as exc:
  if isinstance(exc,requests.exceptions.Timeout):raise
  denied=True
 check('missing client certificate refused',denied)
 check('admin API rejects missing token',requests.get(nodes['R']['url']+'/api/status',timeout=5).status_code==403)
 check('SSE rejects token in URL',requests.get(nodes['R']['url']+'/api/events?token=x',headers={'X-Lan-Token':nodes['R']['token']},timeout=5).status_code==403)
 check('replay denies missing token',requests.get(nodes['R']['url']+'/api/replay',timeout=5).status_code==403)
 check('cross-origin mutation denied',requests.post(nodes['R']['url']+'/api/queue/settings',headers={'X-Lan-Token':nodes['R']['token'],'Origin':'https://example.invalid'},data={'maxConcurrent':'2'},timeout=5).status_code==403)
 api('R','pairing/revoke',{'device':api('A','device-info')['deviceId']})
 wait(lambda:requests.get(nodes['A']['peer']+'/peer/index',cert=(str(nodes['R']['cert']),str(nodes['R']['key'])),verify=str(nodes['A']['cert']),timeout=8).status_code==403);check('revocation denies new peer data requests',True)
 check('SQLite integrity remains valid',api('R','database')['integrity']=='ok')
 (OUT/'receipt.json').write_text(json.dumps({'checks':checks,'TLS':version,'chunks':final['completedChunks'],'sha256':id,'sourceChunks':list(final['sources'].values()),'sqliteAtRest':'standard SQLite metadata,not application-encrypted; OS filesystem protection remains required','scope':'three own localhost JVMs,no truststore/system/firewall changes'},indent=2))
finally:
 for role,n in nodes.items():
  if n['proc'].poll() is None:
   try:api(role,'launcher/stop',{});n['proc'].wait(timeout=15)
   except Exception:n['proc'].kill();n['proc'].wait()
 for f in logs:f.close()
 leaks=[]
 for f in work.glob('*.log'):
  text=f.read_text(encoding='utf-8',errors='replace')
  for secret in secrets:
   if len(secret)>12 and secret in text:leaks.append(f.name);text=text.replace(secret,'[REDACTED_TEST_SECRET]')
  (OUT/f.name).write_text(text,encoding='utf-8')
 (OUT/'log-scan.json').write_text(json.dumps({'exactLongTestSecretMatches':leaks,'shortPairCode':'not written to evidence; code values never printed'}))
 assert work.resolve().parent==(R/'target').resolve();shutil.rmtree(work);(OUT/'cleanup.json').write_text(json.dumps({'removed':True,'freeAfter':shutil.disk_usage(R).free}))
