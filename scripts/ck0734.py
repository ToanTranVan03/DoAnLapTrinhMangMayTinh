"""CK07.3.4 Chrome loopback. Use fresh test directories only. Run functional before matrix."""
from pathlib import Path
import os,subprocess,zipfile,hashlib,json,time,re,socket,threading,base64,traceback,shutil
import requests,psutil,tempfile
from websockets.sync.client import connect
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3_4_NETWORK_ANIMATION/test-results'
import sys
case=sys.argv[1]
run=('fix_' if os.getenv('CK734_FIX') else '')+case+'-'+str(time.time_ns())
BASE=int(sys.argv[2])
W=R/'target'/'ck734'/run
W.mkdir(parents=True)
OUT=E.parent
E=E/run
E.mkdir()
U={r:'http://127.0.0.1:'+str(BASE+i) for i,r in enumerate('ABR',1)}
PEER={r:'https://127.0.0.1:'+str(BASE+10000+i) for i,r in enumerate('ABR',1)}
TOKENS={};CHECKS=[];JOBS={};BROWSER=None;ws=None;seq=0;EVENTS=[]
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
 profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));BROWSER=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),U['R']],stdout=subprocess.DEVNULL,stderr=(W/'chrome.err').open('ab') if os.getenv('CK734_FIX') else subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=until(lambda:next((t for t in requests.get('http://127.0.0.1:'+port+'/json').json() if t['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});return port

def nav(n):
 js("document.querySelector('#nav [data-go=\""+str(n)+"\"]').click()")
 until(lambda:js('Number(document.body.dataset.page)')==n)

def snap(n):
 (OUT/'screenshots'/(('fix_' if os.getenv('CK734_FIX') else '')+n+'.png')).write_bytes(base64.b64decode(cdp('Page.captureScreenshot',{'format':'png'})['data']))
def start(r):
 p=subprocess.Popen(['C:/Program Files/Java/jdk-21/bin/java.exe','-cp','src/main/resources;target/classes;target/lib/*','vn.doan.laptrinhmang.Main','--auto-secure','true','--bind','127.0.0.1','--port',U[r][-5:],'--data',str(W/r)],stdout=subprocess.DEVNULL,stderr=(W/(r+'.err')).open('ab') if os.getenv('CK734_FIX') else subprocess.DEVNULL)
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
proc={}
def up(r):proc[r]=start(r)
def down(r):
 p=proc[r]
 if p.poll() is None:
  try:api(r,'launcher/stop',{});p.wait(5)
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
 print(run,flush=True)
 for port in [BASE+i+d for i in (1,2,3) for d in (0,10000,20000)]:
  for kind in (socket.SOCK_STREAM,socket.SOCK_DGRAM):
   with socket.socket(type=kind) as test:test.bind(('127.0.0.1',port))
 save('start.json',dict(ports=U,free=shutil.disk_usage(W).free,hash={str(p):digest(p) for p in (R/'src').rglob('*') if p.is_file()}))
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
 if n in ['20','21','22']:
  expected={'20':'WAITING','21':'RECOVERY','22':'COMPLETED'}[n]
  until(lambda:js('document.querySelector("#liveJob").value')==fileid and js('document.querySelector("#liveSession .sessionState")?.textContent.startsWith("'+expected+'")'),8)
  save('visible-'+n+'.json',dict(id=fileid,visible=js('document.querySelector("#liveSession").innerText'),backend=job()['state']))
 time.sleep(.55);snap(n)
def functional():
 global fileid
 size(1920,1080);capture('empty',0)
 api('R','devices/refresh',{'ports':','.join(str(BASE+10000+i) for i in (1,2,3))})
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
 click('#selectAllFiles');capture('06');click('#unmark')
 click('[data-download="'+fileid+'"]');until(lambda:any(j['id']==fileid for j in api('R','status')['jobs']))
 api('R','replay/start',{'job':fileid})
 until(lambda:job()['completedChunks']>=2)
 capture('03',0);capture('05',1);capture('07');capture('18',10)
 api('R','pause',{'id':fileid});waitstate('PAUSED');check('pause')
 api('R','resume',{'id':fileid});waitstate('DOWNLOADING')
 down('A');n=job()['completedChunks'];until(lambda:job()['completedChunks']>n+1)
 capture('failLive',10);capture('19',0);down('B');before=waitstate('WAITING')
 capture('waitLive',10);capture('20',0);restart()
 print('restart',job()['state'],flush=True);capture('21',0);capture('diskLive',10)
 up('B');api('R','resume',{'id':fileid});j=waitstate('COMPLETED')
 save('transfer.json',dict(hash=[digest(W/r/'shared'/j['name']) for r in 'AB']+[digest(j['output'])],sources=j['sources'],state=j['state'],waiting=before['completedChunks'],retry=j.get('retryRequests'),failover=j.get('failoverAttempts')))
 check('hash & two sources',digest(j['output'])==fileid and sum(x>0 for x in j['sources'].values())==2)
 capture('22',0);capture('completeLive',10);up('A')
 if case=='functional':more();matrix();bonus()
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
 api('R','cancel',{'id':fileid});waitstate('CANCELLED');globals()['extra']()
def matrix():
 nav(0);js('document.activeElement.blur()')
 size(1920,1080);nav(1);click('#discover');until(lambda:js('!!document.querySelector("[data-download]")'))
 for r in 'AB':
  path=W/r/'shared'/'Trùng tên.bin';path.write_bytes(r.encode()*1024);api(r,'share',{'path':str(path)})
 observations=[]
 def healthyCatalog():
  data=api('R','discover',{});observations.append(data);save('same-name-catalog-observations.json',observations)
  online={x['peer'] for x in data['health'] if x['online']}
  return data if {PEER['A'],PEER['B']}<=online else None
 # Discovery is best-effort; after deliberate restart require observed peer readiness,
 # then assert both distinct IDs immediately. A healthy-but-wrong catalog still fails.
 files=until(healthyCatalog,8)['files'];check('same name distinct IDs',len(set(x['id'] for x in files if x['name']=='Tr\u00f9ng t\u00ean.bin'))==2)
 check('2 peers',any(len(x['sources'])==2 for x in files))
 nav(0);click('.liveTools [data-go="3"]');check('quick link',js('document.body.dataset.page')=='3')
 api("R","devices/refresh",{"ports":','.join(str(BASE+10000+i) for i in (1,2))});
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
 cdp('Page.navigate',{'url':U['A']});time.sleep(.8);until(lambda:js('!!window.LanSidebar&&LanLive.healthy'));size(1920,1080);capture('11',3);cdp('Page.navigate',{'url':U['R']});time.sleep(1);until(lambda:js('!!window.LanSidebar&&LanLive.healthy'))
def fast():
 global fileid
 api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'0'})
 rows=[]
 for i in range(20):
  js('window.oldTab=true');cdp('Page.reload');until(lambda:js('!window.oldTab&&window.LanLive?.healthy&&!!window.LanNetwork'))
  nav(10)
  fileid=fixture('Nhanh '+str(i)+'.bin',[1,1048576,1048577,4194304][i%4])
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
def value(q,v):
 js('(()=>{const x=document.querySelector('+json.dumps(q)+');x.value='+json.dumps(str(v))+';for(const type of ["input","change"])x.dispatchEvent(new Event(type,{bubbles:true}))})()')
def deep():
 global fileid
 fileid=fixture('Lỗi ghi & thử lại.bin',3145729)
 api('R','settings',{'scheduler':'rarest-first','downloadLimitKiB':'512'})
 api('R','queue/add',{'id':fileid})
 temp=W/'R'/'transfers'/fileid/'assembled.tmp'
 temp.mkdir()
 until(lambda:api('R','queue')['items'][0]['state']=='FAILED',20)
 q=api('R','queue')['items'];print([(x['state'],x.get('completedChunks')) for x in q])
 check('queue FAILED',q[0]['state']=='FAILED')
 nav(7);time.sleep(.6);snap('FAILED')
 blocks={p.name:digest(p) for p in temp.parent.glob('*.chunk')}
 temp.rmdir()
 click('[data-qact=resume]')
 final=waitstate('COMPLETED')
 check('manual retry',digest(final['output'])==fileid and len(api('R','status')['jobs'])==1 and len(blocks)==4)
 save('retry.json',dict(blocks=blocks,hash=fileid,state=final['state']))
 nav(10);mode('lab');labs=[]
 for i,l in enumerate(js('LanNetwork.lessons()')):
  value('#nvLesson',i);value('#nvSpeed','2');click('#nvPlay');time.sleep(.1)
  assert js('LanNetwork.stats().playing')
  click('#nvPause');assert not js('LanNetwork.stats().playing')
  click('#nvNext');click('#nvPrev');assert js('LanNetwork.stats().step')==0
  steps=[]
  for k in range(l['steps']):
   if k:click('#nvNext')
   time.sleep(.07)
   step=js('[LanNetwork.stats().lesson,LanNetwork.stats().step,document.querySelector("#nvStepText").textContent]')
   assert step[:2]==[l['id'],k] and step[2],step
   steps.append(step)
  labs.append(steps);save('lab.json',labs)
  click('#nvReset');assert js('LanNetwork.stats().step')==0
 check('lab controls',len(labs)==12)
 mode('live');chapters=js('LanGuided.chapters()')
 for i,ch in enumerate(chapters):
  click('#gdOpen');js('LanGuided.seek('+str(int(ch['start']*1000+300))+');LanGuided.play()');time.sleep(.18)
  assert js('LanGuided.stats().playing')
  js('LanGuided.pause()')
  assert js('LanGuided.stats().chapter')==i and ch['title'] and ch['purpose']
  if i<19:
   click('#gdNext');assert js('LanGuided.stats().chapter')==i+1
   click('#gdPrev');assert js('LanGuided.stats().chapter')==i
   js('LanGuided.seek('+str(int(ch['end']*1000-80))+');LanGuided.play()')
   until(lambda:js('LanGuided.stats().chapter')==i+1,3)
  click('#gdClose');assert not js('LanGuided.stats().open')
  save('chapters.json',chapters[:i+1])
 check('20 chapters',len(chapters)==20)

def stable():
 global fileid
 # Track live timers and RAF in the test browser only. SSE is a streaming fetch.
 cdp('Page.enable');cdp('Page.addScriptToEvaluateOnNewDocument',{'source':'''(()=>{
 const intervals=new Set(),timeouts=new Set(),raf=new Set();
 const original={setInterval,clearInterval,setTimeout,clearTimeout,requestAnimationFrame,cancelAnimationFrame};
 window.setInterval=(...args)=>{let id=original.setInterval.apply(window,args);intervals.add(id);return id};
 window.setTimeout=(cb,ms,...args)=>{let id=original.setTimeout.call(window,(...v)=>{timeouts.delete(id);cb(...v)},ms,...args);timeouts.add(id);return id};
 for(const key of ['clearTimeout','clearInterval'])window[key]=id=>{intervals.delete(id);timeouts.delete(id);original[key].call(window,id)};
 window.requestAnimationFrame=cb=>{const id=original.requestAnimationFrame.call(window,t=>{raf.delete(id);cb(t)});raf.add(id);return id};
 window.cancelAnimationFrame=id=>{raf.delete(id);original.cancelAnimationFrame.call(window,id)};
 window.timerStats=()=>[intervals.size,timeouts.size,raf.size,document.querySelectorAll('*').length];
 })()'''})
 cdp('Network.enable');cdp('Page.reload')
 time.sleep(.8);print(js('[typeof timerStats,window.LanLive?.healthy]'));until(lambda:js('!!window.timerStats&&window.LanLive?.healthy'),8)
 begin=time.monotonic()
 hashes={};samples=[];actions=set();i=0;active=set();streams=0;peak=0;req=0;exceptions=0
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'512'})
 fileid=fixture('Ổn định 128 MiB.bin',128*1048576)
 api('R','queue/add',{'id':fileid,'workers':'4'});api('R','replay/start',{'job':fileid})
 first=fileid
 while True:
  sec=time.monotonic()-begin
  page=routes[i%11];nav(page)
  if page==0:
   click('#theme');click('#fold');click('#notificationsOpen');click('#notificationsClose')
  if page==10:
   mode(['lab','replay','live'][i//11%3])
   if i//11%3==0:
    value('#nvLesson',(i//11//3)%12);value('#nvSpeed','2');click('#nvPlay');time.sleep(.35);click('#nvPause');click('#nvNext');click('#nvPlay');click('#nvPresentation');click('#nvPresentation')
   if i//11%3==1:
    rows=api('R','replay')['sessions']
    if rows:
     js('LanReplay.load('+json.dumps(rows[0]['id'])+')');js('LanReplay.seek(LanReplay.stats().duration/2)');click('#nrPlay')
     if os.getenv('CK734_FIX'):
      value('#nrSpeed',1.5);time.sleep(.35)
      with (E/'playback.jsonl').open('a') as out:out.write(json.dumps([sec,rows[0].get('bytes'),js('LanReplay.stats()')])+'\n')
      if rows[0]['frames']:assert js('LanReplay.stats().frames')>0
    click('#gdOpen');value('#gdChapter',(i//11)%20);value('#gdRate','2');click('#gdPlay');time.sleep(.45);click('#gdClose')
  if i==6:api('R','pause',{'id':fileid});waitstate('PAUSED');actions.add('pause')
  if i==7:api('R','resume',{'id':fileid});actions.add('resume')
  if i==13:down('A');actions.add('A offline')
  if i==17:down('B');waitstate('WAITING');actions.add('WAITING')
  if i==19:up('B');actions.add('B back')
  if i==21:up('A');actions.add('A back')
  if i==26:
   cdp('Network.emulateNetworkConditions',dict(offline=True,latency=0,downloadThroughput=-1,uploadThroughput=-1));time.sleep(2)
   cdp('Network.emulateNetworkConditions',dict(offline=False,latency=0,downloadThroughput=-1,uploadThroughput=-1))
   until(lambda:js('LanLive.healthy'),15);actions.add('network toggle')
  if i in (70,147):
   js('window.reloading=true');cdp('Page.reload');until(lambda:js('!window.reloading&&window.LanLive?.healthy&&!!window.timerStats'));active.clear();EVENTS[:]=[e for e in EVENTS if e['method']!='Network.responseReceived' or e['params']['response']['mimeType']=='text/event-stream'];actions.add('reload')
  if sec>380 and 'second' not in actions:
   api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'1024'})
   fileid=fixture('Ổn định 256 MiB.bin',256*1048576)
   api('R','queue/add',{'id':fileid,'workers':'4'});actions.add('second')
  if sec>760 and 'third' not in actions:
   fileid=fixture('Ổn định 16 MiB.bin',16*1048576)
   api('R','queue/add',{'id':fileid});actions.add('third')
  time.sleep(3)
  stats=js('[timerStats(),LanLive.healthy,LanLive.frames,LanLive.reconnects]')
  m={x['name']:x['value'] for x in cdp('Performance.getMetrics')['metrics'] if x['name'] in ['JSHeapUsedSize','Nodes','JSEventListeners','TaskDuration']}
  for e in EVENTS:
   method=e['method'];p=e['params']
   if method=='Network.requestWillBeSent':req+=1
   if method=='Network.responseReceived' and p['response']['status']>=500:actions.add('HTTP '+str(p['response']['status']))
   if method=='Network.responseReceived' and p['response']['mimeType']=='text/event-stream':
    active.add(p['requestId']);streams+=1;peak=max(peak,len(active))
   if method in ('Network.loadingFinished','Network.loadingFailed'):active.discard(p['requestId'])
   if method=='Runtime.exceptionThrown' or method=='Runtime.consoleAPICalled' and p.get('type')=='error':exceptions+=1
  EVENTS.clear()
  jobs=api('R','status')['jobs']
  for j in jobs:
   if j['state']=='COMPLETED' and j['id'] not in hashes:
    hashes[j['id']]=dict(output=digest(j['output']),sources=j['sources'],size=j['size'])
    save('hashes.json',hashes)
  # End recording only, not the transfer or the UI soak. Avoid recording unrelated later jobs.
  if not os.getenv('CK734_FIX') and first in hashes and 'stop recording' not in actions:
   current=api('R','replay')
   if current['active']:
    api('R','replay/stop',{})
    save('record-stop.json',dict(epoch=time.time(),frames=current['sessions'][0]['frames']))
   actions.add('stop recording')
  free=shutil.disk_usage(W).free;assert free>8*2**30
  m['anim']=js('[LanNetwork.stats().fps,LanGuided.stats().fps]');m.update(sec=time.monotonic()-begin,page=page,browser=stats,free=free,cpu=psutil.cpu_percent(),rss=psutil.Process(proc['R'].pid).memory_info().rss,streams=len(active),requests=req,errors=exceptions,db=sum(f.stat().st_size for f in (W/'R').glob('*.db')),jobs=[[j['state'],j['completedChunks']] for j in jobs])
  if i%15==0:
   a=subprocess.run(['C:/Program Files/Java/jdk-21/bin/jstat.exe','-gc',str(proc['R'].pid)],capture_output=True,timeout=10)
   m['gc']=a.stdout.decode(errors='replace')
   print(round(m['sec']),stats,m['jobs'],len(active),exceptions,flush=True)
  samples.append(m)
  with (E/'samples.jsonl').open('a') as out:out.write(json.dumps(m)+'\n')
  if m['sec']>=900:break
  i+=1
 save('receipt.json',dict(seconds=m['sec'],samples=len(samples),events=sorted(actions),streams=streams,peak=peak,errors=exceptions,hashes=hashes,free=free))
 check('complete',len(hashes)==3 and all(k==v['output'] for k,v in hashes.items()))

def tour():
 global fileid
 fileid=fixture('Ghi phiên 32 MiB.bin',32*1048576)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'})
 api('R','queue/add',{'id':fileid,'workers':'4'});api('R','replay/start',{'job':fileid})
 nav(0)
 for n in [30,300,60]:
  value('#liveRange',n);time.sleep(.35);check('range '+str(n),js('Number(liveRange.value)==='+str(n)+'&&liveRate.childElementCount>0'))
 nav(10)
 for motion in ['slow','reduced','off','normal']:
  value('#nvMotion',motion);check(motion,js('nvMotion.value')==motion)
 until(lambda:job()['completedChunks']>=4)
 nav(0);snap('flow');click('#finishedHistory + .actions [data-go="10"]')
 check('dashboard to live',js("LanNetwork.selected()")==fileid);time.sleep(.4);snap('two')
 down('A');n=job()['completedChunks'];until(lambda:job()['completedChunks']>n+1);down('B')
 waitstate('WAITING');time.sleep(1);restart();check('restart recovery',job()['state']=='RECOVERY')
 up('B');api('R','resume',{'id':fileid});j=waitstate('COMPLETED');check('32MiB',digest(j['output'])==fileid)
 save('hash.json',dict(sha=fileid,sources=j['sources']))
 if api('R','replay')['active']:api('R','replay/stop',{})
 rows=api('R','replay')['sessions'];print('rows',len(rows),flush=True)
 nav(10);mode('replay');time.sleep(.6)
 for row in reversed(rows):
  a=row['id'];frames=api('R','replay/frames?id='+a)['frames']
  js('LanReplay.load('+json.dumps(a)+')')
  snapshots=[f for f in frames if f.get('event',{}).get('type')=='SNAPSHOT' and f['event']['payload']['jobs']]
  results=[];seen=set()
  for f in snapshots:
   j=f['event']['payload']['jobs'][0];state=j['state']
   if state in seen or any(g['time']==f['time'] and g['seq']>f['seq'] for g in snapshots):continue
   seen.add(state);js('LanReplay.seek('+str(f['time'])+')')
   ui=js('nvProgress.textContent');results.append([f['time'],state,j['completedChunks'],ui]);assert ui.startswith(str(j['completedChunks'])+'/')
   snap('replay'+state)
  save('archive-'+a[:8]+'.json',dict(states=results,events=sorted(set(x['event']['type'] for x in frames if x.get('event')))))
  click('#nrReset');click('#nrPlay');time.sleep(.7);click('#nrPause');q=js('LanReplay.stats().time');time.sleep(.2);check('pause replay',q>0 and q==js('LanReplay.stats().time'))
  value('#nrSpeed',2);js('LanReplay.seek(LanReplay.stats().duration*.5)');snap('seek');click('#nrPlay');time.sleep(.35);click('#nrPause')
  if js('nrMarker.options.length>1'):js('nrMarker.selectedIndex=1;nrMarker.dispatchEvent(new Event("change"))')
  js('LanReplay.seek(LanReplay.stats().duration)');snap('replayEnd')
  if any(x.get('event',{}).get('type')=='COMPLETED' for x in frames):
   check('terminal frame and hash',js('nvProgress.textContent.startsWith("32/32")&&nvAccessible.textContent.includes("COMPLETED")&&nvAccessible.textContent.includes("SHA-256 hợp lệ")'))
  cdp('Runtime.evaluate',dict(expression='nrFullscreen.click()',userGesture=True));until(lambda:js('!!document.fullscreenElement'));snap('replayFull');js('document.exitFullscreen()')
  check('read only',api('R','replay/frames?id='+a)['frames']==frames)
 click('#gdOpen');js('LanGuided.load('+json.dumps(a)+')');check('real archive',js('LanGuided.stats().archiveFrames')>0)
 chapters=js('LanGuided.chapters()');save('chapters.json',chapters)
 click('#gdReset');click('#gdPlay');begin=time.monotonic();auto=[];drawn=set()
 while time.monotonic()-begin<205:
  q=js('LanGuided.stats()');i=q['chapter']
  if not auto or i!=auto[-1][0]:auto.append([i,time.monotonic()-begin,q['time']]);save('auto-progress.json',auto)
  if 3150<q['time']%7500<3850 and i not in drawn:snap('gd%02d'%(i+1));drawn.add(i)
  if not q['playing']:break
  time.sleep(.18)
 save('auto.json',dict(seconds=time.monotonic()-begin,steps=auto,final=q))
 check('automatic 20',[x[0] for x in auto]==list(range(20)) and not q['playing'])
 click('#gdClose')
def audit():
 nav(10);mode('lab')
 def full(q):
  cdp('Runtime.evaluate',dict(expression=q+'.click()',userGesture=True));until(lambda:js('!!document.fullscreenElement'),4);time.sleep(.16)
 def leave():
  js('document.exitFullscreen()');until(lambda:js('!document.fullscreenElement'),4);time.sleep(.12)
 def pixel(id):return js('(()=>{let v='+id+'.getContext("2d").getImageData(0,0,'+id+'.width,'+id+'.height).data,h=0;for(let i=0;i<v.length;i+=68)h=(Math.imul(h,31)+v[i])|0;return h})()')
 labs=js('LanLessons');results=[]
 for i,l in enumerate(labs):
  size(*[(1280,720),(1366,768),(1536,864),(1920,1080)][i%4]);click('#theme')
  value('#nvLesson',i);click('#nvReset');click('#nvPlay');time.sleep(.27);click('#nvPause');p=js('LanNetwork.stats().elapsed');time.sleep(.18);assert p==js('LanNetwork.stats().elapsed') and p>0
  value('#nvSpeed',1.5);click('#nvPlay');time.sleep(.18);click('#nvPause');assert js('LanNetwork.stats().elapsed')>p
  click('#nvNext');click('#nvPrev');assert js('LanNetwork.stats().step')==0
  value('#nvStepSeek',len(l['steps'])-1);assert js('LanNetwork.stats().step')==len(l['steps'])-1
  click('#nvReset');value('#nvSpeed','.5')
  click('#nvExplainToggle');time.sleep(.15);assert js('nvExplanation.hidden');click('#nvExplainToggle')
  full('labFull')
  if i in (0,1):
   snap('fullscreen'+str(i))
  for j,step in enumerate(l['steps']):
   dur=4250 if i==11 else 2600
   value('#labTime',dur*j+350);h=pixel('nvCanvas')
   value('#labTime',dur*j+(3100 if i==11 and j==7 else 1500))
   obs=js('[LanNetwork.stats().lesson,LanNetwork.stats().step,nvExplainTitle.textContent,nvExplanation.textContent,nvCanvas.getBoundingClientRect().bottom,innerHeight]')
   assert obs[4]<=obs[5]+1,obs
   assert obs[:2]==[l['id'],j] and step['label'] in obs[2] and obs[3]==step['detail'] and pixel('nvCanvas')!=h,(i,j,obs)
   results.append([l['id'],j,step,obs]);save('step-probe.json',results)
   if j==min(2,len(l['steps'])-1) or i==11 or i==1:snap('lab%02d-%02d'%(i+1,j))
  value('#nvSpeed',2);value('#labTime',len(l['steps'])*dur-400);click('#nvPlay')
  until(lambda:not js('LanNetwork.stats().playing'),3)
  assert js('LanNetwork.stats().step')==len(l['steps'])-1
  click('#nvReset');assert js('LanNetwork.stats().elapsed')==0
  leave();click('#nvPlay')
 check('all steps',len(results)==67)
 click('#nvPause');click('#gdOpen');chapters=js('LanGuided.chapters()')
 for i in range(20):
  value('#gdChapter',i);value('#gdRate',1.5);click('#gdAgain');time.sleep(.27);click('#gdPlay');a=js('LanGuided.stats()');assert not a['playing'] and a['chapter']==i
  full('gdFullscreen');
  if i in (1,3,12):snap('guidedFull'+str(i))
  leave()
  click('#gdNext');click('#gdPrev');click('#gdClose');click('#gdOpen')
 for i in range(50):value('#gdChapter',i%20)
 click('#gdClose');check('guided controls',not js('LanGuided.stats().raf'))
 nav(4)
 js('Object.defineProperty(navigator,"clipboard",{configurable:true,value:{writeText:async s=>window.copied=s}})')
 click('#auto');assert not js('auto.checked');click('#auto');time.sleep(.4);click('#copyLog');check('isolated clipboard sink',js('!!window.copied&&window.copied===activityLog.textContent'))
 nav(10);mode('live')
 for i,r in enumerate('CDE',4):
  U[r]='http://127.0.0.1:'+str(BASE+i);PEER[r]='https://127.0.0.1:'+str(BASE+10000+i)
  up(r)
 api('R','peers',{'peers':'\n'.join(PEER[r] for r in 'ABCDE')})
 until(lambda:js('!nvSourcesNext.disabled'),8);click('#nvSourcesNext');time.sleep(.4);snap('five');check('page 2',js('nvSourcesPage.textContent.includes("2/2")'))
 click('#nvSourcesPrev');time.sleep(.4);check('page 1',js('nvSourcesPage.textContent.includes("1/2")'))
def multiarchive():
 global fileid
 api('R','peers',{'peers':PEER['A']})
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'})
 ids=[]
 nav(10)
 for i in range(2):
  fileid=fixture('Chỉ nguồn A '+str(i)+'.bin',9*1048576,'A')
  api('R','queue/add',{'id':fileid});api('R','replay/start',{'job':fileid});until(lambda:job()['completedChunks']>=2)
  if i==0:
   until(lambda:js('LanNetwork.stats().particles>0'));snap('one')
   nav(0);until(lambda:js('document.querySelector(".networkPeer[data-flow=true]")!==null'));snap('oneDash')
   nav(10);mode('live')
  j=waitstate('COMPLETED');check('single source',len([n for n in j['sources'].values() if n])==1 and digest(j['output'])==fileid)
  if api('R','replay')['active']:api('R','replay/stop',{})
  ids.append(api('R','replay')['sessions'][0]['id'])
 restart();nav(10);mode('replay');time.sleep(.6);snap('records');cdp('Network.enable');EVENTS.clear()
 for a in ids:
  value('#nrSession',a);until(lambda:js('LanReplay.stats().id')==a and js('LanReplay.stats().frames')>0)
  click('#nrPlay');time.sleep(1.3);snap('playing');click('#nrPause');snap('paused')
  click('#nrPlay');time.sleep(.45);click('#nrReset');check('reset',js('LanReplay.stats().time')==0)
  for n in (0,.25,.5,.75,1):value('#nrSeek',int(n*js('LanReplay.stats().duration')))
  check('end '+a[:6],js('nvAccessible.textContent.includes("COMPLETED")'))
 urls=[m['params']['request']['url'].split('?')[0].split('/api/')[-1] for m in EVENTS if m['method']=='Network.requestWillBeSent']
 save('endpoints.json',sorted(set(urls)));check('no download',not any(s in u for u in urls for s in ['queue/add','download','resume','peer/chunk']))
def geometry():
 nav(10);mode('lab')
 js("""(()=>{
  const p=CanvasRenderingContext2D.prototype;
  window.trace=[];
  for(const name of ["fillText","bezierCurveTo","moveTo","lineTo","roundRect","clearRect"]){
   const base=p[name];
   p[name]=function(...a){
    if(this.canvas.id==="nvCanvas"){
     if(name==="clearRect")trace.length=0;
     else if(trace.length<256)trace.push([name,...a.slice(0,5)]);
    }
    return base.apply(this,a)
   }
  }
 })()""")
 docs=js('LanLessons')
 spec={'tcp':'RFRL','http':'RFRFRFRF','tls':'LRFFRD','mtls':'RFFFLRLD','jpake':'LDDDL','udp':'RLFL'}
 paths=[]
 for i,l in enumerate(docs):
  value('#nvLesson',i)
  for j,step in enumerate(l['steps']):
   dur=4250 if i==11 else 2600
   pair=[]
   for pct in (.2,.8):
    value('#labTime',int(dur*(j+pct)))
    trace=js('window.trace')
    labels=[v for v in trace if v[0]=='fillText']
    arrows=[v for v in labels if v[1] in ['←','→']]
    lines=[v for v in trace if v[0]=='bezierCurveTo']
    if lines:assert all(x[1]==650 and x[3]==760 and x[5]==1070 for x in lines)
    pair.append(dict(arrows=arrows,links=len(lines),text=[v[1] for v in labels],boxes=[v[1:5] for v in trace if v[0]=='roundRect' and v[3:5]==[24,18]]))
   code=spec.get(l['id'])
   if code:
    a,b=pair
    direction=code[j]
    if l['id']=='udp':
     if direction!='L':assert len(a['boxes'])==2 and all((v[0]>u[0])==(direction=='R') for u,v in zip(a['boxes'],b['boxes']))
     else:assert not a['boxes']
    elif direction=='L':assert not a['arrows']
    else:
     dx=b['arrows'][0][2]-a['arrows'][0][2]
     assert (dx>0)==(step['direction']=='reverse') and abs(dx)>300
     if direction=='D':assert step['duplex']
     else:assert (dx>0)==(direction=='R')
   paths.append([l['id'],j,pair]);save('drawing.json',paths)
 check('drawing',len(paths)==67)
 value('#nvLesson',11);value('#nvSpeed',1);click('#nvReset');click('#nvPlay');start=time.monotonic();states=[]
 while time.monotonic()-start<47:
  q=js('[LanNetwork.stats(),nvProgress.textContent,window.trace.filter(x=>x[0]==="fillText").map(x=>x[1])]')
  if not states or q[0]['step']!=states[-1][1] or not q[0]['playing']:states.append([time.monotonic()-start,q[0]['step'],q[1],q[2]])
  if not q[0]['playing']:break
  time.sleep(.16)
 save('continuous.json',states);check('continuous recovery',[x[1] for x in states]==[0,1,2,3,4,5,6,7,7] and '20/32' in states[3][2] and '32/32' in states[-1][2])
 for rate in ['.5','1','1.5','2']:
  value('#nvSpeed',rate);click('#nvReset');click('#nvPlay');a=time.monotonic();time.sleep(.95);click('#nvPause')
  ratio=js('LanNetwork.stats().elapsed')/1000/(time.monotonic()-a);check('rate '+rate+' measured '+str(round(ratio,3)),abs(ratio-float(rate))<.2)
  q=js('LanNetwork.stats().elapsed');time.sleep(.25);assert js('LanNetwork.stats().elapsed')==q
 click('#nvPlay');nav(0);time.sleep(.25);check('RAF stopped',not js('LanNetwork.stats().rafActive'))
if __name__=='__main__':
 try:
  if case not in ('geometry','multiarchive','audit','tour','functional','stable','deep','fast'):raise ValueError('unknown test')
  init();openui();globals()[case]()
  if os.getenv('CK734_FIX') and case=='stable':
   api('R','replay/stop',{})
   row=api('R','replay')['sessions'][0]
   nav(10);mode('replay');js('LanReplay.load('+json.dumps(row['id'])+')')
   stats=js('LanReplay.stats()');save('final-recording.json',dict(row=row,stats=stats))
   check('complete large recording',stats['frames']==row['frames'])
 finally:
  save('errors-final.json',[m['params']['exceptionDetails'].get('exception',{}).get('description','')[:180] for m in EVENTS if m['method']=='Runtime.exceptionThrown'])
  save('checks-final.json',CHECKS)
  finish()
