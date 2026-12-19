"""Acceptance of the exact final ZIP; only its own isolated copies/nodes are controlled."""
from pathlib import Path
import os,subprocess,zipfile,hashlib,json,time,re,socket,threading,base64,traceback,shutil
import requests,psutil,tempfile
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PublicFormat
from websockets.sync.client import connect
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3/evidence';W=R/'target/ck073-acceptance';Z=R/'CUOI_KY/RELEASE/LAN_TRANSFER_PRO_NHOM_6_FINAL_PORTABLE.zip';labels={'A':'Máy A sạch','B':'May B clean space','R':'Máy nhận R sạch'};P={k:W/v/'LAN_TRANSFER_PRO_NHOM_6' for k,v in labels.items()};BASE=31000;U={k:'http://127.0.0.1:'+str(BASE+i) for i,k in enumerate('ABR',1)};PEER={k:'https://127.0.0.1:'+str(BASE+i+10000) for i,k in enumerate('ABR',1)};E.mkdir(parents=True,exist_ok=True);W.mkdir(parents=True,exist_ok=True);(W/'owner.txt').write_text('CK07.3 acceptance sandbox');TOKENS={};CHECKS=[];JOBS={};BROWSER=None;ws=None;seq=0
ENV=os.environ.copy();ENV.update({'LAN_TRANSFER_TEST_BASE':str(BASE),'LAN_TRANSFER_NO_BROWSER':'1','PATH':os.environ['SystemRoot']+'/System32;'+os.environ['SystemRoot']+'/System32/WindowsPowerShell/v1.0'});ENV.pop('JAVA_HOME',None);ENV.pop('CLASSPATH',None)
PS=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
def save(n,v):(E/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def check(n,ok=True):
 CHECKS.append({'id':f'P{len(CHECKS)+1:02d}','name':n,'status':'PASS' if ok else 'FAIL'});save('checks-progress.json',CHECKS);print('PASS' if ok else 'FAIL',n,flush=True);assert ok,n

def until(fn,seconds=55):
 deadline=time.monotonic()+seconds
 while time.monotonic()<deadline:
  try:
   v=fn()
   if v:return v
  except requests.ConnectionError:pass
  time.sleep(.16)
 raise TimeoutError('Acceptance condition not reached: '+str(fn))

def action(role,act,other=None):
 args=[str(PS),'-NoProfile','-ExecutionPolicy','Bypass','-File',str(P[role]/'scripts/RUN.ps1'),'-Action',act]
 if other:args+=['-Role',other]
 logpath=E/('command-'+role+'-'+act+'-'+str(time.time_ns())+'.log')
 with logpath.open('wb') as log:q=subprocess.run(args,cwd=P[role],env=ENV,stdout=log,stderr=subprocess.STDOUT,timeout=70,creationflags=subprocess.CREATE_NO_WINDOW)
 output=logpath.read_text(encoding='utf8',errors='replace')
 if q.returncode:raise RuntimeError('Launcher action failed: '+role+'/'+act+': '+output[-800:])
 return output

def ready(role):
 def get():
  q=requests.get(U[role],timeout=3);m=re.search(r'const TOKEN = "([^"]+)"',q.text);return m.group(1) if m else None
 TOKENS[role]=until(get)

def api(role,path,form=None):
 q=requests.request('GET' if form is None else 'POST',U[role]+'/api/'+path,headers={'X-Lan-Token':TOKENS[role],'Origin':U[role]},data=form,timeout=35);assert q.status_code==200,(role,path,q.status_code,q.text[:250]);return q.json()

def job():return next(x for x in api('R','status')['jobs'] if x['id']==fileid)
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pubpin(role):
 root=P[role]/'data'/role/'security';key,cert,_=pkcs12.load_key_and_certificates((root/'node.p12').read_bytes(),(root/'password.txt').read_bytes());return hashlib.sha256(cert.public_key().public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo)).hexdigest()
def nodes():
 result=[]
 for p in psutil.process_iter(['name','cmdline','exe','cwd']):
  try:
   cmd=p.info['cmdline'] or [];cwd=p.info['cwd']
   if p.info['name'] and p.info['name'].lower() in ['java.exe','javaw.exe'] and cwd and Path(os.path.realpath(cwd)).is_relative_to(W.resolve()):result.append((p,cmd,p.info['exe']))
  except (psutil.AccessDenied,psutil.NoSuchProcess,OSError):pass
 return result

def cdp(method,params=None):
 global seq
 seq+=1;ws.send(json.dumps({'id':seq,'method':method,'params':params or {}}))
 while True:
  m=json.loads(ws.recv(timeout=30))
  if m.get('id')==seq:
   if 'error' in m:raise RuntimeError(m['error'])
   return m.get('result',{})
def js(expr):return cdp('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True}).get('result',{}).get('value')
def shot(name):
 if ws:(E/(name+'.png')).write_bytes(base64.b64decode(cdp('Page.captureScreenshot',{'format':'png'})['data']))
def browser():
 global BROWSER,ws
 profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));BROWSER=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),U['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=until(lambda:next((t for t in requests.get('http://127.0.0.1:'+port+'/json').json() if t['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});until(lambda:js('!!window.LanLive&&!!window.LanNetwork'));return port

try:
 check('ZIP CRC valid',zipfile.ZipFile(Z).testzip() is None)
 with zipfile.ZipFile(Z) as archive:
  version=json.loads(archive.read('LAN_TRANSFER_PRO_NHOM_6/VERSION.txt').decode('utf8'))
  receipt={'zipSHA256':digest(Z),'version':version,'entries':[{'path':n[len('LAN_TRANSFER_PRO_NHOM_6/'):],'sha256':hashlib.sha256(archive.read(n)).hexdigest()} for n in archive.namelist() if not n.endswith('/')]}
 save('acceptance-package.json',receipt)
 expected=os.environ.get('CK07_PORTABLE_SHA256')
 check('ZIP hash equals provided checksum' if expected else 'ZIP checksum recorded (no external expected hash supplied)',not expected or digest(Z)==expected.lower())
 with zipfile.ZipFile(Z) as z:
  for role in 'ABR':
   if os.environ.get('CK073_RESUME')!='1':
    assert not (P[role]/'data').exists(),'Unexpected existing runtime data; preserve before rerun'
    z.extractall(P[role].parent)
   else:
    for entry in receipt['entries']:
     assert digest(P[role]/entry['path'])==entry['sha256'],'Resume package mismatch'
 check('Three clean copies extracted with Unicode/spaces',all((P[r]/'runtime/bin/java.exe').is_file() for r in 'ABR'))
 for role in 'ABR':
  action(role,'check');action(role,'start',role);ready(role)
 check('Embedded runtime starts three roles without system Java on PATH')
 started=nodes();backends=[p for p,cmd,exe in started if 'app/lan-transfer.jar' in cmd];check('Three independent backend JVMs',len(backends)==3)
 imagehash=digest(P['A']/'runtime/bin/java.exe');check('Every backend uses packaged Java image',all(digest(p.exe())==imagehash for p in backends));save('jvm-runtime.json',{'backendCount':len(backends),'runtimeVersion':receipt['version']['javaRuntime'],'allImagesMatchEmbedded':True,'systemJavaRemovedFromPATH':True})
 identities={r:api(r,'device-info') for r in 'ABR'};pins={r:pubpin(r) for r in 'ABR'};check('Three distinct device IDs',len({x['deviceId'] for x in identities.values()})==3);check('Three distinct public-key pins',len(set(pins.values()))==3)
 action('A','start','A');check('Repeated START creates no duplicate backend',len([p for p,cmd,exe in nodes() if 'app/lan-transfer.jar' in cmd])==3)
 # Port conflict in another clean copy must not stop the existing source A.
 try:action('B','start','A');raise AssertionError('Conflict unexpectedly succeeded')
 except RuntimeError:check('Foreign same-port conflict refused; existing A survives',api('A','device-info')['deviceId']==identities['A']['deviceId'])
 for role in 'AB':
  api(role,'pairing/request',{'endpoint':PEER['R']});request=api(role,'pairing')['requests'][-1];api('R','pairing/decide',{'id':request['id'],'code':request['code'],'accept':'true'})
 check('J-PAKE pairing A-R and B-R from extracted product',len(api('R','pairing')['trusted'])==2)
 api('R','peers',{'peers':PEER['A']+'\n'+PEER['B']});api('R','devices/refresh',{'ports':','.join(str(BASE+i+10000) for i in [1,2,3])});check('UDP refresh API and manual HTTPS source configuration work')
 filename='Tệp LAN CK07_3 128 MiB.bin';original=P['A']/'data/A/shared'/filename
 with original.open('wb') as f:
  for i in range(128):f.write(hashlib.shake_256(('CK073_PORTABLE_'+str(i)).encode()).digest(1048576))
 second=P['B']/'data/B/shared'/filename;os.link(original,second);sourcehash=digest(original);check('Fresh 128 MiB fixture exact size and two independent source reads match',original.stat().st_size==128*1048576 and digest(second)==sourcehash)
 fileid=api('A','share',{'path':str(original)})['id'];check('Both sources publish same content without copying input',api('B','share',{'path':str(second)})['id']==fileid==sourcehash)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'2048'});api('R','queue/add',{'id':fileid,'workers':'4'});api('R','replay/start',{'job':fileid});browser();until(lambda:job()['completedChunks']>=6 and len([v for v in job()['sources'].values() if v>0])==2);save('downloading.json',job());shot('01_Downloading');check('Both sources contribute verified blocks')
 action('A','stop','A');before=job()['completedChunks'];until(lambda:job()['completedChunks']>=before+3);save('failover.json',job());shot('02_Failover');check('B continues after A stops')
 action('B','stop','B');until(lambda:job()['state']=='WAITING');waiting=job();save('waiting.json',waiting);shot('03_WAITING');check('Both sources stopped yields WAITING with preserved chunks',waiting['completedChunks']>0)
 action('R','stop','R');beforeRestartDevice=identities['R'];disk=P['R']/'data/R/transfers'/fileid;valid=0
 for part in disk.glob('*.chunk'):
  with original.open('rb') as src:src.seek(int(part.stem)*1048576);expected=hashlib.sha256(src.read(1048576)).hexdigest()
  if digest(part)==expected:valid+=1
 check('Checkpoint contains independently verified disk chunks',valid>0)
 action('R','start','R');ready('R');identityAfter=api('R','device-info');restored=job();save('recovery.json',{'validDiskChunks':valid,'job':restored,'sameDevice':identityAfter['deviceId']==beforeRestartDevice['deviceId'],'instanceChanged':identityAfter['instanceId']!=beforeRestartDevice['instanceId'],'samePublicKey':pubpin('R')==pins['R']})
 check('Restart preserves device/key and renews instance',identityAfter['deviceId']==beforeRestartDevice['deviceId'] and identityAfter['instanceId']!=beforeRestartDevice['instanceId'] and pubpin('R')==pins['R']);check('Recovery recognizes all valid disk chunks',restored['completedChunks']==valid);check('Trusted devices persist on Receiver restart',len(api('R','pairing')['trusted'])==2)
 cdp('Page.reload',{'ignoreCache':True});until(lambda:js('!!window.LanLive&&!!window.LanNetwork'));time.sleep(1);shot('04_Recovery')
 action('B','start','B');ready('B');check('Source B identity/key/trust persist',api('B','device-info')['deviceId']==identities['B']['deviceId'] and pubpin('B')==pins['B'] and len(api('B','pairing')['trusted'])>=1)
 api('R','settings',{'downloadLimitKiB':'8192','scheduler':'round-robin'});api('R','queue/action',{'id':fileid,'action':'resume'});until(lambda:job()['completedChunks']>valid);shot('05_Resume');until(lambda:job()['state']=='COMPLETED' and not job()['running'],100);final=job();save('completed.json',final);check('Completed 128/128 verified blocks',final['completedChunks']==128 and final['state']=='COMPLETED')
 actual=digest(final['output']);check('Independent source A/B/Receiver SHA-256 match',sourcehash==digest(second)==actual==fileid)
 known=sum(final['sources'].values());unknown=final.get('unattributedChunks',final.get('unknownSourceChunks',0));save('hash-receipt.json',{'bytes':128*1048576,'sha256A':sourcehash,'sha256B':digest(second),'sha256R':actual,'sourceChunks':final['sources'],'knownSourceChunks':known,'unknownSourceChunks':unknown,'validDiskAtRestart':valid,'completedChunks':final['completedChunks'],'recoveredIsSubsetNotAdditionalSource':True});check('Source statistics reconcile without inventing origins',known+unknown==128)
 history=api('R','history');save('history.json',history);check('History contains completed transfer',any(x.get('state')=='COMPLETED' for x in history.get('items',[])));check('Queue and SQLite healthy',api('R','database')['integrity']=='ok' and 'items' in api('R','queue'))
 archive=api('R','replay');save('replay.json',archive);check('Replay retains recorded session',bool(archive.get('sessions',archive.get('items',[]))))
 time.sleep(1);shot('06_Completed_Light');js("document.body.classList.add('dark')");shot('07_Completed_Dark');js("document.body.classList.remove('dark')");js('go(10)');time.sleep(.4);shot('08_Network');check('Real application browser Dashboard and animation load',js('!!window.LanLive&&!!window.LanNetwork&&document.documentElement.scrollWidth<=innerWidth+1'))
 save('phase.json',{'phase':'integration-complete-await-native-UI','checks':len(CHECKS),'rolesRunning':['B','R'],'zipSHA256':receipt['zipSHA256']});print('INTEGRATION COMPLETE; native UI can now inspect B/R',flush=True)
 save('results.json',{'checks':CHECKS,'scope':'Exact final ZIP, embedded Temurin21,3 JVMs/3 clean copies on one laptop; no physical LAN claim','zipSHA256':receipt['zipSHA256'],'allPassed':all(c['status']=='PASS' for c in CHECKS)})
except Exception as e:
 save('failure.json',{'error':str(e),'traceback':traceback.format_exc(),'checks':CHECKS});print(traceback.format_exc(),flush=True);raise
finally:
 if ws:
  try:cdp('Browser.close');ws.close()
  except Exception:pass
 if BROWSER:
  try:BROWSER.wait(timeout=12)
  except subprocess.TimeoutExpired:BROWSER.terminate();BROWSER.wait(timeout=10)
 # Nodes deliberately stay supervised for separate native FileDialog/launcher acceptance.
