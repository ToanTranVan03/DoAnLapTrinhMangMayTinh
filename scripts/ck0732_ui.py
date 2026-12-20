"""CK07.3.2 Chrome loopback. Use fresh test directories only. Run functional before matrix."""
from pathlib import Path
import os,subprocess,zipfile,hashlib,json,time,re,socket,threading,base64,traceback,shutil
import requests,psutil,tempfile
from websockets.sync.client import connect
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3_2_UI_OFFICIAL/test-results';W=R/'target/ck732-ui';BASE=33200;U={k:'http://127.0.0.1:'+str(BASE+i) for i,k in enumerate('ABR',1)};PEER={k:'https://127.0.0.1:'+str(BASE+i+10000) for i,k in enumerate('ABR',1)};E.mkdir(parents=True,exist_ok=True);W.mkdir(parents=True,exist_ok=True);(W/'owner.txt').write_text('CK07.3.2 sandbox');TOKENS={};CHECKS=[];JOBS={};BROWSER=None;ws=None;seq=0;EVENTS=[]
def save(n,v):(E/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def check(n,ok=True):
 CHECKS.append({'id':f'P{len(CHECKS)+1:02d}','name':n,'status':'PASS' if ok else 'FAIL'});save('cases-progress.json',CHECKS);print('PASS' if ok else 'FAIL',n,flush=True);assert ok,n

def until(fn,seconds=55):
 deadline=time.monotonic()+seconds
 while time.monotonic()<deadline:
  try:
   v=fn()
   if v:return v
  except requests.ConnectionError:pass
  time.sleep(.16)
 raise TimeoutError('Acceptance condition not reached: '+str(fn))

def ready(role):
 def get():
  q=requests.get(U[role],timeout=3);m=re.search(r'const TOKEN = "([^"]+)"',q.text);return m.group(1) if m else None
 TOKENS[role]=until(get)

def api(role,path,form=None):
 q=requests.request('GET' if form is None else 'POST',U[role]+'/api/'+path,headers={'X-Lan-Token':TOKENS[role],'Origin':U[role]},data=form,timeout=35);assert q.status_code==200,(role,path,q.status_code,q.text[:250]);return q.json()

def job():return next(x for x in api('R','status')['jobs'] if x['id']==fileid)
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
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
def browser():
 global BROWSER,ws
 profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));BROWSER=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),U['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=until(lambda:next((t for t in requests.get('http://127.0.0.1:'+port+'/json').json() if t['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});return port

def nav(n):
 js("document.querySelector('#nav [data-go=\""+str(n)+"\"]').click()")
 until(lambda:js('Number(document.body.dataset.page)')==n)

def snap(n):
 (E.parent/'screenshots'/(n+'.png')).write_bytes(base64.b64decode(cdp('Page.captureScreenshot',{'format':'png'})['data']))
def start(r):
 p=subprocess.Popen(['C:/Program Files/Java/jdk-21/bin/java.exe','-cp','src/main/resources;target/classes;target/lib/*','vn.doan.laptrinhmang.Main','--auto-secure','true','--bind','127.0.0.1','--port',U[r][-5:],'--data',str(W/r)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  ready(r)
  if p.poll() is not None:raise RuntimeError('JVM exited')
  return p
 except Exception:
  if p.poll() is None:p.terminate();p.wait()
  raise
def close():
 try:cdp('Browser.close')
 except Exception:pass
 BROWSER.wait(8)
# UI test entry
import sys
if len(sys.argv)>1:
 W=W/'cases';W.mkdir(exist_ok=True)
 U={r:'http://127.0.0.1:'+str(33300+i) for i,r in enumerate('ABR',1)}
 PEER={r:'https://127.0.0.1:'+str(43300+i) for i,r in enumerate('ABR',1)}
 if sys.argv[1]=='fast':
  W=W.parent/'fast';W.mkdir(exist_ok=True)
  U={r:'http://127.0.0.1:'+str(33400+i) for i,r in enumerate('ABR',1)}
  PEER={r:'https://127.0.0.1:'+str(43400+i) for i,r in enumerate('ABR',1)}
proc={}
def up(r):proc[r]=start(r)
def down(r):
 p=proc[r]
 if p.poll() is None:
  try:p.terminate();p.wait(5)
  except Exception:
   if p.poll() is None:p.terminate();p.wait()
def click(q):js('document.querySelector('+json.dumps(q)+').click()')
def mode(x):js('document.querySelector("#nvMode").value="'+x+'";document.querySelector("#nvMode").dispatchEvent(new Event("change"))')
def fixture(name,n,roles='AB'):
 original=W/'A'/'shared'/name
 original.write_bytes(hashlib.shake_256(name.encode()).digest(n))
 for r in roles:
  path=W/r/'shared'/name
  if r!='A' and not path.exists():os.link(original,path)
  assert api(r,'share',{'path':str(path)})['id']==digest(original)
 return digest(original)
def openui():
 browser();cdp('Runtime.enable');cdp('Performance.enable');until(lambda:js('!!window.LanSidebar&&LanLive.healthy'),12)
def init():
 for r in 'ABR':
  with socket.socket() as probe:probe.bind(('127.0.0.1',int(U[r][-5:])))
 for r in 'ABR':up(r)
 if not api('R','pairing')['trusted']:
  for r in 'AB':
   api(r,'pairing/request',{'endpoint':PEER['R']});request=api(r,'pairing')['requests'][-1];api('R','pairing/decide',{'id':request['id'],'code':request['code'],'accept':'true'})
 check('mTLS pairing',len(api('R','pairing')['trusted'])==2)
 api('R','peers',{'peers':PEER['A']+'\n'+PEER['B']})
def finish():
 if BROWSER and BROWSER.poll() is None:close()
 for r in proc:down(r)
def size(x,y):cdp('Emulation.setDeviceMetricsOverride',{'width':x,'height':y,'deviceScaleFactor':1,'mobile':False})
routes=[0,1,7,8,3,6,2,9,4,10,5]
def restart():
 down('R');up('R');cdp('Page.reload');time.sleep(.7);until(lambda:js('!!window.LanLive&&LanLive.healthy'))
def waitstate(s):
 return until(lambda:next((x for x in api('R','status')['jobs'] if x['id']==fileid and x['state']==s),None),35)
def capture(n,page=None):
 if page is not None:nav(page)
 time.sleep(.55);snap(n)
def functional():
 global fileid
 size(1920,1080)
 api('R','devices/refresh',{'ports':'43301,43302,43303'})
 capture('12',6);capture('13',6)
 print('directory',list(api('R','devices')),flush=True)
 fileid=fixture('Mạng LAN [6] & dữ liệu.bin',16*1048576)
 small=fixture('Một khối #7.txt',537,'A')
 extra=fixture('Thử nghiệm mới dài '+'abc '*25+'.dat',1048577)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'512'})
 nav(1);click('#discover');until(lambda:js('document.querySelectorAll("[data-download]").length')>=3,10)
 check('filter',js('document.querySelector("#fileFilter").value="Mạng";document.querySelector("#fileFilter").dispatchEvent(new Event("input"));document.querySelectorAll("#catalog article:not([hidden])").length')==1)
 click('#selectAllFiles');print(js('[...document.querySelectorAll("[data-enqueue-select]")].map(x=>[x.checked,x.closest("article").hidden])'),[m['params']['exceptionDetails'].get('exception',{}).get('description','')[:240] for m in EVENTS if m['method']=='Runtime.exceptionThrown']);check('only visible',js('document.querySelectorAll("[data-enqueue-select]:checked").length')==1)
 js('document.querySelector("#fileFilter").value="";document.querySelector("#fileFilter").dispatchEvent(new Event("input"))')
 click('#selectAllFiles');capture('06')
 click('[data-download="'+fileid+'"]');until(lambda:any(j['id']==fileid for j in api('R','status')['jobs']))
 api('R','replay/start',{'job':fileid})
 until(lambda:job()['completedChunks']>=2)
 capture('03',0);capture('05',1);capture('07');capture('18',10)
 api('R','pause',{'id':fileid});waitstate('PAUSED');check('pause')
 api('R','resume',{'id':fileid});waitstate('DOWNLOADING')
 down('A');n=job()['completedChunks'];until(lambda:job()['completedChunks']>n+1)
 capture('19',0);down('B');before=waitstate('WAITING')
 capture('20',0);restart()
 print('restart',job()['state'],flush=True);capture('21',0)
 up('B');api('R','resume',{'id':fileid});j=waitstate('COMPLETED')
 save('transfer.json',dict(hash=[digest(W/r/'shared'/j['name']) for r in 'AB']+[digest(j['output'])],sources=j['sources'],state=j['state'],waiting=before['completedChunks'],retry=j.get('retryRequests'),failover=j.get('failoverAttempts')))
 check('hash & two sources',digest(j['output'])==fileid and sum(x>0 for x in j['sources'].values())==2)
 capture('22',0);up('A');more()
def more():
 global fileid
 size(1920,1080)
 small=fixture('Một khối #7.txt',537,'A')
 extra=fixture('Thử nghiệm mới dài '+'abc '*25+'.dat',1048577)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'})
 nav(1);click('#discover');until(lambda:js('document.querySelectorAll("[data-download]").length')>=3)
 for k in [small,extra]:click('[data-enqueue-select="'+k+'"]')
 click('#enqueueSelected')
 for k in [small,extra]:
  fileid=k;j=waitstate('COMPLETED');check('multi-select '+k[:6],digest(j['output'])==k)
 fileid=fixture('Thử lại.bin',2097152)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'256'});api('R','queue/add',{'id':fileid});waitstate('DOWNLOADING')
 api('R','cancel',{'id':fileid});waitstate('CANCELLED');extra()
def matrix():
 extra();nav(0);js('document.activeElement.blur()')
 size(1920,1080);nav(1);click('#discover');until(lambda:js('!!document.querySelector("[data-download]")'))
 for r in 'AB':
  path=W/r/'shared'/'Trùng tên.bin';path.write_bytes(r.encode()*1024);api(r,'share',{'path':str(path)})
 files=api('R','discover',{})['files'];check('same name distinct IDs',len(set(x['id'] for x in files if x['name']=='Trùng tên.bin'))==2)
 check('2 peers',any(len(x['sources'])==2 for x in files))
 nav(0);click('.liveTools [data-go="3"]');check('quick link',js('document.body.dataset.page')=='3')
 api("R","devices/refresh",{"ports":"43301,43302"});
 for p,name in zip(routes,['01','transfer','08','09','share','12','14','15','17','network','27']):capture(name,p)
 nav(9);js('document.querySelector("#benchmarkImport").scrollIntoView({block:"center"})');capture('16')
 nav(0);click('#theme');capture('02');click('#theme');click('#fold');capture('04');click('#fold')
 nav(10);mode('lab')
 check('12 labs',js('LanNetwork.lessons().length')==12)
 for i in range(12):
  js('document.querySelector("#nvLesson").value="'+str(i)+'";document.querySelector("#nvLesson").dispatchEvent(new Event("change"))')
  if i==1:capture('23')
 mode('live');js('LanGuided.show()');check('20 chapters',js('LanGuided.chapters().length')==20)
 js('LanGuided.seek(8500)');capture('25')
 result=cdp('Runtime.evaluate',{'expression':'document.documentElement.requestFullscreen().then(()=>!!document.fullscreenElement)','awaitPromise':True,'userGesture':True,'returnByValue':True})
 print('fullscreen',result['result'].get('value'))
 capture('26');js('document.exitFullscreen();LanGuided.close()')
 nav(0);capture('29')
 rows=[]
 for x,y in [(1280,720),(1366,768),(1536,864),(1920,1080)]:
  for z in [1,1.25]:
   size(round(x/z),round(y/z))
   for dark in [False,True]:
    if js('document.body.classList.contains("dark")')!=dark:click('#theme')
    for compact in [False,True]:
     if js('LanSidebar.state().compact')!=compact:click('#fold')
     time.sleep(.35)
     for p in routes:
      nav(p);time.sleep(.09)
      if (x,z,dark,compact,p)==(1366,1,False,False,0):snap('28')
      info=js('''(()=>{const n=document.querySelector('#nav [aria-current="page"]');n.scrollIntoView({block:'nearest'});const r=n.getBoundingClientRect();return {overflow:document.documentElement.scrollWidth-innerWidth,nav:n.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),tools:[...document.querySelectorAll("main button")].filter(b=>b.offsetWidth&&b.getBoundingClientRect().right>innerWidth+2).map(b=>b.id||b.textContent.slice(0,18)),bad:/\\b(undefined|NaN|Infinity)\\b|\\[object Object\\]/.test(document.body.innerText),content:document.querySelector("main .wrap").innerText.trim().length,theme:document.body.classList.contains("dark"),compact:LanSidebar.state().compact}})()''')
      ok=info['nav'] and info['overflow']<=1 and not info['tools'] and not info['bad'] and info['content']>15 and info['theme']==dark and info['compact']==compact
      rows.append([x,z,dark,compact,p,ok,info])
     save('matrix.json',rows)
 print('matrix',len(rows),sum(r[5] for r in rows))
 save('errors.json',[m['params']['exceptionDetails'].get('exception',{}).get('description','')[:150] for m in EVENTS if m['method']=='Runtime.exceptionThrown'])
 cdp('Page.navigate',{'url':U['A']});time.sleep(.8);until(lambda:js('!!window.LanSidebar&&LanLive.healthy'));size(1920,1080);capture('11',3)
def fast():
 global fileid
 api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'0'})
 rows=[]
 for i in range(20):
  js('window.oldTab=true');cdp('Page.reload');until(lambda:js('!window.oldTab&&window.LanLive?.healthy&&!!window.LanNetwork'))
  nav(10)
  fileid=fixture('Nhanh '+str(i)+'.bin',4194304)
  api('R','queue/add',{'id':fileid})
  try:
   until(lambda:js('LanNetwork.selected()==="'+fileid+'"&&LanNetwork.stats().receivedEvents>0'),20)
   j=waitstate('COMPLETED')
   rows.append([i,fileid,digest(j['output']),js('LanNetwork.selected()')])
  except Exception as exc:rows.append([i,fileid,type(exc).__name__,js('LanNetwork.selected()')])
  save('fast.json',rows)
 print('fast',sum(r[1]==r[2]==r[3] for r in rows))
def extra():
 global fileid
 size(1920,1080)
 fileid=digest(W/'A/shared/Thử lại.bin')
 check('cancel terminal',job()['state']=='CANCELLED')
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'})
 check('history',api('R','database')['integrity']=='ok' and len(api('R','history')['items'])>=3)
 good=[j for j in api('R','status')['jobs'] if j['state']=='COMPLETED']
 save('hashes.json',[dict(id=j['id'],output=digest(j['output']),sources=j['sources'],size=j['size']) for j in good])
 capture('08',7);capture('09',8);click('[data-hact=detail]');capture('10');click('#closeHistoryDetail')
 nav(10);mode('replay');archive=api('R','replay')['sessions'];js('LanReplay.load('+json.dumps(archive[0]['id'])+')');check('Replay',js('LanReplay.stats().frames')>0);js('LanReplay.seek(LanReplay.stats().duration*.5)');capture('24')
 nav(0)
 js('document.querySelector("#nav [data-go]").focus()')
 cdp('Input.dispatchKeyEvent',{'type':'keyDown','key':'ArrowDown','code':'ArrowDown'})
 check('keyboard',js('document.activeElement.dataset.navGroup')=='transfer')
 save('checks.json',CHECKS)
def soak():
 global fileid
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'256'})
 fileid=fixture('Độ bền 128 MiB.bin',128*1048576)
 api('R','queue/add',{'id':fileid,'workers':'4'})
 t=time.monotonic();rows=[];i=0
 while True:
  nav(routes[i%11])
  if i%11==0:
   click('#theme');click('#fold');click('#notificationsOpen');js('document.querySelector("#liveNotifications").close()')
  if i%11==9:mode(['lab','live','replay'][i//11%3])
  if i==110:cdp('Page.reload');time.sleep(1);until(lambda:js('!!window.LanLive&&LanLive.healthy'))
  time.sleep(2.5)
  m={x['name']:x['value'] for x in cdp('Performance.getMetrics')['metrics'] if x['name'] in ['JSHeapUsedSize','Nodes','JSEventListeners','TaskDuration']}
  j=job();m.update(sec=time.monotonic()-t,page=routes[i%11],live=js('[LanLive.healthy,LanLive.frames,LanLive.reconnects,document.querySelectorAll("*").length]'),free=shutil.disk_usage(W).free,rss=psutil.Process(proc['R'].pid).memory_info().rss,cpu=psutil.cpu_percent(),chunks=j['completedChunks'],state=j['state'])
  rows.append(m);save('stability.json',rows);i+=1
  if m['sec']>=600:break
 check('128 MiB independent SHA',j['state']=='COMPLETED' and digest(j['output'])==fileid)
 save('stability-final.json',dict(hash=fileid,sources=j['sources'],errors=sum(e['method']=='Runtime.exceptionThrown' for e in EVENTS)))
def bonus():
 size(1920,1080)
 check('SSE unauthorized',requests.get(U['R']+'/api/events',stream=True,timeout=3).status_code in (401,403))
 nav(9);time.sleep(.8);cdp('DOM.enable')
 node=cdp('DOM.querySelector',{'nodeId':cdp('DOM.getDocument')['root']['nodeId'],'selector':'#benchmarkImport'})['nodeId']
 cdp('DOM.setFileInputFiles',{'nodeId':node,'files':[str(R/'CUOI_KY/CK05/ket-qua/summary.json')]})
 time.sleep(.4);check("benchmark chart",js('document.querySelector("#benchmarkChart").childElementCount')>0)
 until(lambda:js('document.querySelector("#benchmarkContext").textContent.includes("e14e8c70822c")'),6)
 js('document.querySelector("#benchmarkImport").scrollIntoView({block:"start"})');capture('16')
 nav(6);time.sleep(.5);js('document.querySelector("#pairEndpoint").scrollIntoView({block:"center"})');capture('13')
 nav(1);click('#discover');until(lambda:js('!!document.querySelector("[data-download]")'))
 check('unmatched filter',js('document.querySelector("#fileFilter").value="ZZZZZZZ";document.querySelector("#fileFilter").dispatchEvent(new Event("input"));document.querySelectorAll("#catalog article:not([hidden])").length')==0)
 nav(0);click('#show');check('presentation',js('getComputedStyle(document.querySelector("#appSidebar")).display')=='none');click('#show')
 check('SSE healthy',js('LanLive.healthy'))
 save('extra.json',CHECKS)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1] not in ('functional','matrix','extra','fast','bonus'):raise SystemExit('functional | matrix | extra | fast')
 try:
  init();openui();
  if len(sys.argv)==1:snap("after");soak()
  else:globals()[sys.argv[1]]()
 finally:finish()
