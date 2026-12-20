"""Acceptance of the exact final ZIP; only its own isolated copies/nodes are controlled."""
from pathlib import Path
import os,subprocess,zipfile,hashlib,json,time,re,socket,threading,base64,traceback,shutil
import requests,psutil,tempfile
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PublicFormat
from websockets.sync.client import connect
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3_1/evidence';W=R/'target/ck0731-acceptance';Z=R/'target/ck0731-candidate/LAN_TRANSFER_PRO_NHOM_6_FINAL_PORTABLE.zip';labels={'A':'Máy A sạch','B':'May B clean space','R':'Máy nhận R sạch'};P={k:W/v/'LAN_TRANSFER_PRO_NHOM_6' for k,v in labels.items()};BASE=32000;U={k:'http://127.0.0.1:'+str(BASE+i) for i,k in enumerate('ABR',1)};PEER={k:'https://127.0.0.1:'+str(BASE+i+10000) for i,k in enumerate('ABR',1)};E.mkdir(parents=True,exist_ok=True);W.mkdir(parents=True,exist_ok=True);(W/'owner.txt').write_text('CK07.3 acceptance sandbox');TOKENS={};CHECKS=[];JOBS={};BROWSER=None;ws=None;seq=0;EVENTS=[]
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
  if 'method' in m:EVENTS.append(m)
  if m.get('id')==seq:
   if 'error' in m:raise RuntimeError(m['error'])
   return m.get('result',{})
def js(expr):
 result=cdp('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
 if 'exceptionDetails' in result:raise RuntimeError(result['exceptionDetails'].get('text')+' '+str(result.get('result')))
 return result.get('result',{}).get('value')
def shot(name):
 if ws:js("Promise.all([...document.querySelector('#appSidebar').getAnimations(),...document.querySelector('main').getAnimations()].map(a=>a.finished.catch(()=>{})))")
 if ws:(E/(name+'.png')).write_bytes(base64.b64decode(cdp('Page.captureScreenshot',{'format':'png'})['data']))
def browser():
 global BROWSER,ws
 profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));BROWSER=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),U['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=until(lambda:next((t for t in requests.get('http://127.0.0.1:'+port+'/json').json() if t['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});until(lambda:js('!!window.LanLive&&!!window.LanNetwork'));return port

def nav(n):
 js("document.querySelector('#nav [data-go=\""+str(n)+"\"]').click()")
 until(lambda:js('Number(document.body.dataset.page)')==n)

def geometry():return js("""(()=>{const n=document.querySelector('#nav'),f=document.querySelector('#node'),b=document.querySelector('.brand');return {overflow:document.documentElement.scrollWidth>innerWidth+1,menuHeight:n.clientHeight,menuScroll:n.scrollHeight,footer:f.getBoundingClientRect().toJSON(),brand:b.getBoundingClientRect().toJSON(),width:innerWidth,height:innerHeight,items:[...n.querySelectorAll('[data-go]')].map(x=>({id:+x.dataset.go,title:x.title,aria:x.getAttribute('aria-label'),r:x.getBoundingClientRect().toJSON()}))}})()""")

try:
 check('Candidate ZIP CRC',zipfile.ZipFile(Z).testzip() is None)
 with zipfile.ZipFile(Z) as archive:
  for r in 'ABR':archive.extractall(P[r].parent)
  check('Version CK07.3.1',json.loads(archive.read('LAN_TRANSFER_PRO_NHOM_6/VERSION.txt'))['release']=='CK07.3.1')
  import io
  jar=zipfile.ZipFile(io.BytesIO(archive.read('LAN_TRANSFER_PRO_NHOM_6/app/lan-transfer.jar')))
  check('Every packaged web resource equals current source',all(jar.read('web/'+str(p.relative_to(R/'src/main/resources/web')).replace('\\','/'))==p.read_bytes() for p in (R/'src/main/resources/web').rglob('*') if p.is_file()))
 for r in 'ABR':action(r,'check');action(r,'start',r);ready(r)
 check('Three packaged JVM roles start',len([p for p,cmd,exe in nodes() if 'app/lan-transfer.jar' in cmd])==3)
 for r in 'AB':
  api(r,'pairing/request',{'endpoint':PEER['R']});request=api(r,'pairing')['requests'][-1];api('R','pairing/decide',{'id':request['id'],'code':request['code'],'accept':'true'})
 check('Extracted portable secure pairing A-R/B-R',len(api('R','pairing')['trusted'])==2)
 api('R','peers',{'peers':PEER['A']+'\n'+PEER['B']})
 original=P['A']/'data/A/shared/Sidebar CK0731 test.bin';original.write_bytes(hashlib.shake_256(b'CK0731 navigation transfer fixture').digest(32*1048576));second=P['B']/'data/B/shared'/original.name;os.link(original,second)
 fileid=api('A','share',{'path':str(original)})['id'];check('Both sources publish identical fixture',api('B','share',{'path':str(second)})['id']==fileid)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'2048'});api('R','queue/add',{'id':fileid,'workers':'4'});api('R','replay/start',{'job':fileid})
 browser();cdp('Runtime.enable');cdp('Network.enable');until(lambda:js('!!window.LanSidebar&&!!document.querySelector("#nav [data-go]")'));time.sleep(1)
 js("window.__sidebarUiErrors=[];const n=document.querySelector('#notice');const check=()=>{if(n.classList.contains('error')&&n.textContent)__sidebarUiErrors.push(n.textContent)};new MutationObserver(check).observe(n,{subtree:true,childList:true,attributes:true,characterData:true});check()")
 check('All eleven routes exact requested order',js('[...document.querySelectorAll("#nav [data-go]")].map(x=>+x.dataset.go)')==[0,1,7,8,3,6,2,9,4,10,5])
 check('Five semantic groups',js('document.querySelectorAll("#nav .nav-group").length')==5)
 nav(1);until(lambda:job()['completedChunks']>0);shot('07_Active_Transfer')
 for n in [0,1,7,8,3,6,2,9,4,10,5]:nav(n)
 js('loadPairing()');check('Device page retains pairing navigation reference',js('!document.querySelector("#notice").classList.contains("error")'))
 check('Navigation preserves active transfer',job()['completedChunks']>0)
 until(lambda:job()['state']=='COMPLETED' and not job()['running'],70)
 final=job();check('Both sources contribute blocks',len([v for v in final['sources'].values() if v>0])==2)
 check('Independent SHA256 A B R',digest(original)==digest(second)==digest(final['output'])==fileid)
 save('transfer-receipt.json',{'bytes':original.stat().st_size,'sha256A':digest(original),'sha256B':digest(second),'sha256R':digest(final['output']),'completedChunks':final['completedChunks'],'sources':final['sources'],'state':final['state'],'scope':'3 JVMs loopback, not physical LAN'})
 check('Queue history SQLite intact',api('R','database')['integrity']=='ok' and any(x.get('state')=='COMPLETED' for x in api('R','history').get('items',[])))
 until(lambda:js('LanDashboard.state()?.jobs?.find(j=>j.id=='+json.dumps(fileid)+')?.state')=='COMPLETED')
 nav(0);cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False})
 if js('LanSidebar.state().compact'):js('document.querySelector("#fold").click()')
 shot('01_Sidebar_Light');shot('05_Sidebar_1366x768');js('document.body.classList.add("dark")');shot('02_Sidebar_Dark');js('document.body.classList.remove("dark")')
 js('document.querySelector("#fold").click()');shot('03_Sidebar_Collapsed');check('Compact exposes eleven icons and tooltips',len([i for i in geometry()['items'] if i['r']['height']>0 and i['title'] and i['aria']])==11)
 cdp('Page.reload',{'ignoreCache':True});until(lambda:js('!!window.LanSidebar'));check('Compact preference survives reload',js('LanSidebar.state().compact') is True)
 js('document.querySelector("#fold").click();document.querySelector("[data-nav-group=transfer]").click()');shot('04_Sidebar_Group_Collapsed');check('Independent group collapse',js('!LanSidebar.state().groups.transfer&&LanSidebar.state().groups.monitor'))
 cdp('Page.reload',{'ignoreCache':True});until(lambda:js('!!window.LanSidebar'));check('Group preference survives reload',js('!LanSidebar.state().groups.transfer'))
 nav(7);check('Navigation opens active group',js('LanSidebar.state().groups.transfer'))
 # Isolate matrix SSE/listener observations from the two deliberate reloads above.
 sseBefore=sum(e['method']=='Network.requestWillBeSent' and '/api/events' in e['params']['request']['url'] for e in EVENTS)
 listenerExpr="JSON.stringify(Object.fromEntries(['click','keydown'].map(k=>[k,(getEventListeners(document.querySelector('#nav'))[k]||[]).length])))"
 listenersBefore=cdp('Runtime.evaluate',{'expression':listenerExpr,'includeCommandLineAPI':True,'returnByValue':True})['result']['value']
 matrix=[]
 for width,height in [(1280,720),(1366,768),(1536,864),(1920,1080)]:
  for zoom in [1,1.25,1.5]:
   cdp('Emulation.setDeviceMetricsOverride',{'width':int(width/zoom),'height':int(height/zoom),'deviceScaleFactor':zoom,'mobile':False})
   for dark in [False,True]:
    js('document.body.classList.toggle("dark",'+str(dark).lower()+')')
    for compact in [False,True]:
     if js('LanSidebar.state().compact')!=compact:js('document.querySelector("#fold").click()')
     for n in [0,1,7,8,3,6,2,9,4,10,5]:
      nav(n);g=geometry();matrix.append({'physical':[width,height],'zoomEquivalent':zoom,'dark':dark,'compact':compact,'route':n,'overflow':g['overflow']})
      assert not g['overflow'],matrix[-1]
      js("Promise.all(document.querySelector('#appSidebar').getAnimations().map(a=>a.finished.catch(()=>{})))");hit=js("""(()=>{const x=document.querySelector('#nav [aria-current="page"]');x.scrollIntoView({block:'nearest'});const r=x.getBoundingClientRect(),e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!e&&x.contains(e)})()""");assert hit,('inaccessible navigation',matrix[-1])
 sseAfter=sum(e['method']=='Network.requestWillBeSent' and '/api/events' in e['params']['request']['url'] for e in EVENTS)
 listenersAfter=cdp('Runtime.evaluate',{'expression':listenerExpr,'includeCommandLineAPI':True,'returnByValue':True})['result']['value']
 check('Navigation adds no SSE connection or nav listeners',sseBefore==sseAfter and listenersBefore==listenersAfter)
 save('navigation-lifecycle.json',{'sseBefore':sseBefore,'sseAfter':sseAfter,'navListenersBefore':json.loads(listenersBefore),'navListenersAfter':json.loads(listenersAfter)})
 check('528 route/layout checks across 4 sizes 3 zoom equivalents 2 themes 2 sidebar modes',len(matrix)==528)
 save('layout-matrix.json',{'mode':'CSS viewport and device scale emulate zoom; native Chrome zoom UI not verified','cases':matrix})
 cdp('Emulation.setDeviceMetricsOverride',{'width':1920,'height':1080,'deviceScaleFactor':1,'mobile':False});js('document.body.classList.remove("dark")')
 if js('LanSidebar.state().compact'):js('document.querySelector("#fold").click()')
 nav(0);shot('06_Sidebar_1920x1080');shot('08_Portable_New_UI');check('Full HD all menu items without scroll',geometry()['menuScroll']<=geometry()['menuHeight']+1)
 js('document.querySelector(\'#nav [data-go="0"]\').focus()')
 cdp('Input.dispatchKeyEvent',{'type':'keyDown','key':'ArrowDown','code':'ArrowDown'})
 check('Arrow keyboard navigation',js('document.activeElement.dataset.navGroup')=='transfer')
 cdp('Input.dispatchKeyEvent',{'type':'keyDown','key':'ArrowLeft','code':'ArrowLeft'})
 check('Keyboard collapses group with ARIA',js('document.activeElement.getAttribute("aria-expanded")')=='false')
 cdp('Input.dispatchKeyEvent',{'type':'keyDown','key':'ArrowRight','code':'ArrowRight'})
 check('Keyboard expands group with ARIA',js('document.activeElement.getAttribute("aria-expanded")')=='true')
 nav(0);js('document.querySelector("#show").click()');check('Presentation hides sidebar',js('getComputedStyle(document.querySelector("#appSidebar")).display')=='none');js('document.querySelector("#show").click()')
 result=cdp('Runtime.evaluate',{'expression':'document.documentElement.requestFullscreen().then(()=>!!document.fullscreenElement).catch(()=>false)','returnByValue':True,'awaitPromise':True,'userGesture':True})
 check('Headless browser fullscreen API',result.get('result',{}).get('value') is True);js('document.exitFullscreen()')
 nav(10);check('Twelve Protocol Lab lessons retained',js('LanNetwork.lessons().length')==12)
 archive=api('R','replay')['sessions'];check('Recorded session retained',bool(archive))
 js('document.querySelector("#nvMode").value="replay";document.querySelector("#nvMode").dispatchEvent(new Event("change"))')
 js('LanReplay.load('+json.dumps(archive[0]['id'])+')');check('Replay loads real archived frames',js('LanReplay.stats().frames')>0)
 js('document.querySelector("#nvMode").value="live";document.querySelector("#nvMode").dispatchEvent(new Event("change"))')
 js('LanGuided.show()');check('Guided demo twenty chapters retained',js('LanGuided.chapters().length')==20);js('LanGuided.close()')
 check('No caught UI error banner',js('!document.querySelector("#notice").classList.contains("error")') and not js('window.__sidebarUiErrors||[]'))
 check('No JavaScript exceptions',not [e for e in EVENTS if e['method']=='Runtime.exceptionThrown'])
 save('browser-events.json',{'exceptions':[e['params'].get('exceptionDetails',{}).get('text') for e in EVENTS if e['method']=='Runtime.exceptionThrown'],'sseRequests':len([e for e in EVENTS if e['method']=='Network.requestWillBeSent' and '/api/events' in e['params']['request']['url']]),'consoleErrors':[e['params'].get('type') for e in EVENTS if e['method']=='Runtime.consoleAPICalled' and e['params'].get('type')=='error']})
 save('results.json',{'checks':CHECKS,'allPassed':True,'zipSHA256':digest(Z),'scope':'Exact staging ZIP, embedded Java21, three loopback JVMs; headless Chrome; native browser zoom equivalent only'})
except Exception as e:
 shot('failure-layout');save('failure-geometry.json',geometry() if ws else {});save('failure.json',{'error':str(e),'traceback':traceback.format_exc(),'checks':CHECKS});print(traceback.format_exc(),flush=True);raise
finally:
 if ws:
  try:cdp('Browser.close');ws.close()
  except Exception:pass
 if BROWSER:
  try:BROWSER.wait(timeout=10)
  except subprocess.TimeoutExpired:BROWSER.terminate();BROWSER.wait(timeout=10)
 for r in 'ABR':
  try:action(r,'stop',r)
  except Exception as e:print('STOP issue',r,str(e),flush=True)
 save('shutdown.json',{'remainingOwnedJVMs':len(nodes())})
