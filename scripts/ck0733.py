"""CK07.3.3 Chrome loopback. Use fresh test directories only. Run functional before matrix."""
from pathlib import Path
import os,subprocess,zipfile,hashlib,json,time,re,socket,threading,base64,traceback,shutil
import requests,psutil,tempfile
from websockets.sync.client import connect
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3_3_UI_STABILIZATION/test-results'
import sys
case=sys.argv[1]
run=case+'-'+str(time.time_ns())
BASE=int(sys.argv[2])
W=R/'target'/'ck733'/run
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
 profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));BROWSER=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),U['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=until(lambda:next((t for t in requests.get('http://127.0.0.1:'+port+'/json').json() if t['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);cdp('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});return port

def nav(n):
 js("document.querySelector('#nav [data-go=\""+str(n)+"\"]').click()")
 until(lambda:js('Number(document.body.dataset.page)')==n)

def snap(n):
 (OUT/'screenshots'/(n+'.png')).write_bytes(base64.b64decode(cdp('Page.captureScreenshot',{'format':'png'})['data']))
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
 if case=='pairing_ui':return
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
 capture('19',0);down('B');before=waitstate('WAITING')
 capture('20',0);restart()
 print('restart',job()['state'],flush=True);capture('21',0)
 up('B');api('R','resume',{'id':fileid});j=waitstate('COMPLETED')
 save('transfer.json',dict(hash=[digest(W/r/'shared'/j['name']) for r in 'AB']+[digest(j['output'])],sources=j['sources'],state=j['state'],waiting=before['completedChunks'],retry=j.get('retryRequests'),failover=j.get('failoverAttempts')))
 check('hash & two sources',digest(j['output'])==fileid and sum(x>0 for x in j['sources'].values())==2)
 capture('22',0);up('A')
 if case=='functional':more();matrix();bonus()
def proof():functional()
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
 files=api('R','discover',{})['files'];check('same name distinct IDs',len(set(x['id'] for x in files if x['name']=='Trùng tên.bin'))==2)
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

def media():
 global fileid
 from PIL import Image
 from docx import Document
 from openpyxl import Workbook
 from pptx import Presentation
 root=W/'A'/'shared'
 doc=Document();doc.add_paragraph('CK07.3.3');doc.save(root/'Mẫu.docx')
 book=Workbook();book.active['A1']='CK07.3.3';book.save(root/'Mẫu.xlsx')
 slides=Presentation();slides.save(root/'Mẫu.pptx')
 for ext in ['jpg','png','pdf']:Image.new('RGB',(320,180),'navy').save(root/('Mẫu.'+ext))
 shutil.copyfile(R/'DEMO_VIDEO_NHOM_6/Demo_LAN_Nhom_6.mp4',root/'Mẫu.mp4')
 if subprocess.call([sys.executable,'-m','pip','install','--disable-pip-version-check','--only-binary=:all:','--target',str(W/'encoder'),'lameenc==1.9.0','--retries','1'])==0:
  sys.path.insert(0,str(W/'encoder'))
  import numpy as np,lameenc
  e=lameenc.Encoder();e.set_sample_rate(44100) if hasattr(e,'set_sample_rate') else e.set_in_sample_rate(44100);e.set_channels(1)
  (root/'Mẫu.mp3').write_bytes(e.encode((np.sin(2*np.pi*440*np.arange(441000)/44100)*8000).astype('<i2').tobytes())+e.flush())
 (root/'Mẫu.txt').write_text('tệp nhỏ',encoding='utf8')
 (root/'Mẫu.bin').write_bytes(os.urandom(1048577))
 hashes=[]
 for p in list(root.glob('Mẫu.*')):
  fileid=api('A','share',{'path':str(p)})['id']
  other=W/'B/shared'/p.name;os.link(p,other)
  assert api('B','share',{'path':str(other)})['id']==fileid
  api('R','queue/add',{'id':fileid});j=waitstate('COMPLETED')
  hashes.append([p.name,digest(p),digest(other),digest(j['output'])]);save('media.json',hashes)
  assert len(set(hashes[-1][1:]))==1
 print('types',len(hashes))
 for i in range(50-len(hashes)):fixture('Tệp phụ '+str(i)+'.txt',87,'A')
 nav(1);size(1920,1080);click('#discover');until(lambda:js('document.querySelectorAll("[data-download]").length')==50,12)
 capture('many');value('#fileFilter','Mẫu');click('#selectAllFiles')
 click('#discover');until(lambda:js('!document.querySelector("#discover").disabled'))
 check('selection retained',js('document.querySelectorAll("[data-enqueue-select]:checked").length')==len(hashes))
 click('#unmark');check('unmark',js('!document.querySelector("[data-enqueue-select]:checked")'))
 cdp('Browser.setDownloadBehavior',{'behavior':'allow','downloadPath':str(W)})
 nav(8);time.sleep(.6)
 for ext in ['Csv','Json']:
  click('#exportHistory'+ext)
  p=W/('LAN-Transfer-history.'+ext.lower());until(p.exists,8)
  text=p.read_text(encoding='utf-8-sig')
  print(ext,text[:95])
  check('export '+ext,any(r[0] in text for r in hashes))
 value('#historyName','Mẫu');click('#historyFilter button');time.sleep(.4)
 click('#historyFilter [type=reset]');check('reset history',js('!document.querySelector("#historyName").value'))
 cdp('Page.navigate',{'url':U['A']});time.sleep(.9);until(lambda:js('!!window.LanSidebar&&LanLive.healthy'))
 nav(3);value('#shareQuery','Mẫu');capture('shares')
 check('shared search',js('document.querySelectorAll("#shared .file:not([hidden])").length')==len(hashes))
 cdp('Page.navigate',{'url':U['R']});time.sleep(.9);until(lambda:js('!!window.LanSidebar&&LanLive.healthy'));bonus()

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
   if i//11%3==0:click('#nvPlay')
   if i//11%3==1:
    click('#gdOpen');time.sleep(.4);click('#gdClose')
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
  free=shutil.disk_usage(W).free;assert free>8*2**30
  m.update(sec=time.monotonic()-begin,page=page,browser=stats,free=free,cpu=psutil.cpu_percent(),rss=psutil.Process(proc['R'].pid).memory_info().rss,streams=len(active),requests=req,errors=exceptions,db=sum(f.stat().st_size for f in (W/'R').glob('*.db')),jobs=[[j['state'],j['completedChunks']] for j in jobs])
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

def buttons():
 global fileid
 nav(5)
 for v in ('','abc','-1','1048577'):
  value('#downloadLimit',v);check('invalid limit '+v,js('!document.querySelector("#settingsForm").checkValidity()'))
 for i,k in enumerate(['adaptive','rarest-first','round-robin']):
  value('#scheduler',k);value('#downloadLimit',i*128);click('#settingsForm button')
  until(lambda:api('R','status')['settings']['scheduler']==k and api('R','status')['settings']['downloadLimitKiB']==i*128,5)
  check('settings '+k)
  time.sleep(.3)
 for q,expr in [('#localTheme','document.body.classList.contains("dark")'),('#localNav','LanSidebar.state().compact')]:
  startval=js(expr);click(q);check(q,js(expr)!=startval);click(q)
 nav(0)
 for page in [6,3,1]:
  click('.liveTools [data-go="'+str(page)+'"]');check('quick '+str(page),js('Number(document.body.dataset.page)')==page);nav(0)
 click('#notificationsOpen');check('notifications',js('document.querySelector("#liveNotifications").open'));click('#notificationsClose')
 nav(6);value('#devicePorts',','.join(str(BASE+i+10000) for i in (1,2)))
 click('#scanDevices');until(lambda:len(api('R','devices')['devices'])>=2,8);check('scan')
 nav(7);value('#queueConcurrency',2);until(lambda:api('R','queue')['maxConcurrent']==2,4)
 ids=[fixture('Song song '+str(i)+'.bin',2097152) for i in (1,2)]
 for fileid in ids:api('R','queue/add',{'id':fileid})
 until(lambda:sum(j['running'] for j in api('R','status')['jobs'])==2,6)
 check('concurrent');click('[data-queue-bulk=pause]');until(lambda:all(j['state']=='PAUSED' for j in api('R','queue')['items']),6)
 check('bulk pause');click('[data-queue-bulk=resume]');waitstate('DOWNLOADING')
 nav(10);until(lambda:js('!!LanNetwork.selected()'));click('#nrStart');until(lambda:api('R','replay')['active'],6)
 time.sleep(2);click('#nrStop');until(lambda:not api('R','replay')['active'],6);check('record start/stop')
 mode('replay');click('#nrRefresh');time.sleep(.6)
 archive=api('R','replay')['sessions'][0]['id'];value('#nrSession',archive)
 until(lambda:js('LanReplay.stats().frames')>0,6)
 value('#nrSpeed','2');click('#nrPlay');time.sleep(.15);click('#nrPause')
 check('playback',js('LanReplay.stats().time>0&&!LanReplay.stats().playing'))
 click('#nrReset');check('reset',js('LanReplay.stats().time===0'))
 mode('live');nav(0);value('#liveJob',ids[0]);time.sleep(.6)
 check('selected',js('document.querySelector("#liveJob").value')==ids[0])
 nav(4);click('#freeze');before=js('document.querySelector("#activityLog").textContent');time.sleep(.6);check('freeze',before==js('document.querySelector("#activityLog").textContent'));click('#freeze');value('#eventFilter','Khối')
 api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'0'})
 for fileid in ids:check('concurrent hash',digest(waitstate('COMPLETED')['output'])==fileid)
 restart();save('restart-settings.json',api('R','status')['settings'])
 nav(0);check('selection survives navigation',js('!!document.querySelector("#liveJob").value'))
 nav(9);bad=W/'bad.json';bad.write_text('{}')
 node=cdp('DOM.querySelector',{'nodeId':cdp('DOM.getDocument')['root']['nodeId'],'selector':'#benchmarkImport'})['nodeId']
 cdp('DOM.setFileInputFiles',{'nodeId':node,'files':[str(bad)]});time.sleep(.5)
 check('invalid benchmark',js('document.querySelector("#notice").classList.contains("error")'))

def edges():
 global fileid
 def route(role):
  cdp('Page.navigate',{'url':U[role]})
  until(lambda:js('location.origin')==U[role] and js('!!window.LanLive?.healthy'))
 def dialog(q,accept=True,text=''):
  cdp('Page.enable')
  global seq
  seq+=1
  ws.send(json.dumps({'id':seq,'method':'Runtime.evaluate','params':{'expression':'document.querySelector('+json.dumps(q)+').click()'}}))
  while True:
   e=json.loads(ws.recv(timeout=6))
   if e.get('method')=='Page.javascriptDialogOpening':break
   if e.get('id')==seq:raise RuntimeError(q+' did not open dialog')
  cdp('Page.handleJavaScriptDialog',dict(accept=accept,promptText=text))
 def denied(path,data):
  q=requests.post(U['R']+'/api/'+path,headers={'X-Lan-Token':TOKENS['R'],'Origin':U['R']},data=data,timeout=5)
  return q.status_code
 for bad in ['https://127.0.0.1','http://127.0.0.1:8071','abc']:
  result=denied('peers',{'peers':bad});print('invalid endpoint',bad,result)
  save('validation-'+str(len(bad))+'.json',dict(status=result))
 api('R','peers',{'peers':PEER['A']+'\n'+PEER['A']})
 check('deduplicate',len(api('R','status')['peers'])==1)
 api('R','peers',{'peers':PEER['A']+'\n'+PEER['B']})
 route('A');nav(3)
 original=W/'A'/'shared'/'Kiểm thử (A & B).bin'
 fixturezip=Path(sys.prefix)/'Lib/test/archivetestdata/zipdir.zip'
 with zipfile.ZipFile(fixturezip) as z:assert not z.testzip()
 os.link(fixturezip,original) if fixturezip.drive==original.drive else shutil.copyfile(fixturezip,original)
 fileid=digest(original)
 value('#path',str(original));click('#publishFile')
 until(lambda:any(x['id']==fileid for x in api('A','status')['shared']),8)
 check('manual publication',digest(original)==digest(fixturezip))
 until(lambda:js('!!document.querySelector("#shared [data-sharing]")'))
 click('#shared [data-sharing]');until(lambda:not api('A','status')['shared'][0]['sharingEnabled'],5)
 check('unshare preserves bytes',digest(original)==fileid)
 until(lambda:js('!!document.querySelector("#shared [data-enabled=true]")'))
 click('#shared [data-sharing]');until(lambda:api('A','status')['shared'][0]['sharingEnabled'],5)
 check('republish',digest(original)==fileid)
 p=fixturezip
 assert api('B','share',{'path':str(p)})['id']==fileid
 route('R');nav(1);click('#discover')
 until(lambda:js('!!document.querySelector("[data-saveas]")'),6)
 check('two names one hash',js('document.querySelectorAll("[data-download]").length')==1)
 click('#catalog summary');check('file detail',js('document.querySelector("#catalog details").open'))
 dialog('[data-saveas]',True,'Bản nhận.bin')
 j=waitstate('COMPLETED')
 check('save as ZIP',Path(j['output']).name=='Bản nhận.bin' and digest(j['output'])==fileid)
 save('zip-hash.json',dict(A=digest(original),B=digest(p),R=digest(j['output'])))
 nav(8);time.sleep(.6);click('[data-hact=detail]');until(lambda:js('document.querySelector("#historyDialog").open'))
 click('#closeHistoryDetail');check('close detail',not js('document.querySelector("#historyDialog").open'))
 nav(7);time.sleep(.6);click('[data-queue-bulk=clear]');until(lambda:not api('R','queue')['items'],6)
 check('clear keeps output',digest(j['output'])==fileid)
 nav(8);time.sleep(.6);dialog('[data-hact=delete]')
 until(lambda:api('R','history')['total']==0,6)
 check('hide keeps output',digest(j['output'])==fileid)
 nav(6);time.sleep(.8);click('#trustedList button');click('#cancelRevoke')
 check('cancel revoke',len(api('R','pairing')['trusted'])==2)
 click('#trustedList button');click('#confirmRevoke')
 until(lambda:len(api('R','pairing')['trusted'])==1,6);check('revoke')
def follow():
 global fileid
 before=js('LanLive.epoch')
 down('R');until(lambda:not js('LanLive.healthy'),10)
 up('R')
 until(lambda:js('LanLive.healthy&&LanLive.epoch!=='+json.dumps(before)),25)
 save('reconnect.json',js('({reconnects:LanLive.reconnects,healthy:LanLive.healthy})'))
 check('receiver restart without reload')
 for port in (BASE+4,BASE+10004,BASE+20004):
  for kind in [socket.SOCK_STREAM,socket.SOCK_DGRAM]:
   with socket.socket(type=kind) as test:test.bind(('127.0.0.1',port))
 U['C']='http://127.0.0.1:'+str(BASE+4);PEER['C']='https://127.0.0.1:'+str(BASE+10004)
 up('C');api('C','pairing/request',{'endpoint':PEER['R']});q=api('C','pairing')['requests'][-1];api('R','pairing/decide',{'id':q['id'],'code':q['code'],'accept':'true'})
 api('R','peers',{'peers':'\n'.join(PEER[k] for k in 'ABC')})
 fileid=fixture('Ba nguồn.bin',12582912,'ABC')
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'})
 api('R','queue/add',{'id':fileid});until(lambda:job()['completedChunks']>=3)
 until(lambda:js('document.querySelectorAll(".networkPeer").length')==3,6)
 snap('three');j=waitstate('COMPLETED');check('three source hash',digest(j['output'])==fileid and len(j['sources'])==3)
 save('three.json',dict(sources=j['sources'],hash=digest(j['output'])))
 api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'0'})
 for i in range(11):
  fileid=fixture('Tìm kiếm '+str(i)+'.txt',78,'A')
  api('R','queue/add',{'id':fileid});assert digest(waitstate('COMPLETED')['output'])==fileid
 nav(8);time.sleep(.6);click('#historyNext');until(lambda:js('document.querySelector("#historyCount").textContent.includes("Trang 2")'),5)
 click('#historyPrev');until(lambda:js('document.querySelector("#historyCount").textContent.includes("Trang 1")'),5)
 check('history pagination')
 value('#historyName','Tìm kiếm 5');value('#historyState','COMPLETED');click('#historyFilter button')
 until(lambda:js('document.querySelectorAll("#historyItems article").length')==1,5)
 check('combined Unicode history',js('document.querySelector("#historyItems").innerText.includes("Tìm kiếm 5")'))
 nav(1);click('#discover');until(lambda:js('!!document.querySelector("[data-download]")'))
 nav(0);click('#liveQueueOpen');check('queue link',js('document.body.dataset.page')=='7')
 nav(10);click('#nvPresentation');check('enlarge',js('document.body.classList.contains("networkShow")'));click('#nvPresentation')
 check('restore',not js('document.body.classList.contains("networkShow")'))
def cleanup_case():
 global fileid,seq
 def accept(q):
  global seq
  cdp('Page.enable');seq+=1
  ws.send(json.dumps({'id':seq,'method':'Runtime.evaluate','params':{'expression':'document.querySelector('+json.dumps(q)+').click()'}}))
  while True:
   e=json.loads(ws.recv(timeout=6))
   if e.get('method')=='Page.javascriptDialogOpening':break
   if e.get('id')==seq:raise RuntimeError(q)
  cdp('Page.handleJavaScriptDialog',{'accept':True})
 fileid=fixture('Bản sao rỗng.txt',0,'A')
 api('R','queue/add',{'id':fileid})
 j=waitstate('COMPLETED');check('empty hash',digest(j['output'])==fileid)
 api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'1024'})
 fileid=fixture('Dọn tạm.bin',4194304)
 api('R','queue/add',{'id':fileid});api('R','replay/start',{'job':fileid})
 j=waitstate('COMPLETED')
 nav(1);time.sleep(.8);value('#pick',fileid)
 until(lambda:js('document.querySelector("#jobs [data-action=cleanup]")?.dataset.job')==fileid,6)
 accept('#jobs [data-action=cleanup]')
 root=W/'R'/'transfers'/fileid
 until(lambda:not list(root.glob('*.chunk')),6)
 check('cleanup keeps file',digest(j['output'])==fileid)
 time.sleep(.7)
 accept('#jobs [data-action=remove]')
 until(lambda:not any(x['id']==fileid for x in api('R','status')['jobs']),6)
 check('remove keeps file',digest(j['output'])==fileid)
 nav(10);mode('replay');archive=api('R','replay')['sessions'][0]['id'];js('LanReplay.load('+json.dumps(archive)+')')
 value('#nrSpeed','2')
 js('LanReplay.seek(LanReplay.stats().duration*.6)')
 check('seek',js('LanReplay.stats().time>0'))
 click('#nrReset');check('replay reset',js('LanReplay.stats().time===0'))
 for k in range(3):
  click('#gdOpen');time.sleep(.2);click('#gdClose')
  check('guided close '+str(k),js('!LanGuided.stats().open&&!LanGuided.stats().raf'))
def controls():
 global fileid
 def full(q):
  cdp('Runtime.evaluate',{'expression':'document.querySelector("'+q+'").click()','userGesture':True})
  until(lambda:js('!!document.fullscreenElement'),4);js('document.exitFullscreen()');check(q)
 nav(0);click('#show');full('#full');click('#show')
 nav(6);time.sleep(.8);value('#deviceName','Máy nhận Nhóm 6');click('#renameDevice')
 until(lambda:'Máy nhận Nhóm 6' in str(api('R','device-info')),5);check('rename')
 ports=','.join(str(BASE+10000+i) for i in (1,2))
 value('#devicePorts',ports);click('#scanDevices');until(lambda:len(api('R','devices')['devices'])>=2,8)
 value('#deviceQuery','no-matching-device');time.sleep(.6);check('filter none',js('!document.querySelector("#deviceList button")'))
 value('#deviceQuery','');value('#deviceFilter','ONLINE');until(lambda:js('!!document.querySelector("#deviceList button")'),5);check('filter online')
 click('#autoDevices');until(lambda:api('R','devices')['auto'],4);until(lambda:js('!document.querySelector("#autoDevices").disabled'),4);click('#autoDevices');until(lambda:not api('R','devices')['auto'],4);check('auto discovery')
 nav(2);value('#peers',PEER['A']);click('#peersForm button')
 until(lambda:api('R','status')['peers']==[PEER['A']],5);check('manual peers')
 value('#discoveryPorts',ports);click('#findPeers');until(lambda:PEER['B'] in js('document.querySelector("#peers").value'),6);check('find peers')
 api('R','peers',{'peers':PEER['A']+'\n'+PEER['B']})
 fileid=fixture('Điều khiển.bin',5242880)
 api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'})
 api('R','queue/add',{'id':fileid});api('R','replay/start',{'job':fileid})
 nav(0);value('#liveMetric','retry');value('#liveRange','30');time.sleep(.8);check('metric',js('document.querySelector("#liveRate").innerText.includes("Retry")||document.querySelector("#liveRate").innerHTML.includes("Retry")'))
 nav(10);mode('lab');value('#nvStepSeek',1);check('step seek',js('LanNetwork.stats().step')==1)
 click('#nvExplainToggle');until(lambda:js('document.querySelector("#nvExplanation").hidden!==document.querySelector("#nvExplainToggle").checked'),2);check('explanation',js('document.querySelector("#nvExplanation").hidden!==document.querySelector("#nvExplainToggle").checked'))
 click('#nvExplainToggle');value('#nvSpeed','2');click('#nvReset');click('#nvPlay');time.sleep(1.65);check('speed 2x',js('LanNetwork.stats().step')>=1);click('#nvPause')
 mode('live');waitstate('COMPLETED')
 nav(0);until(lambda:js('!document.querySelector("#finishedHistory").hidden'),6);click('#finishedHistory');check('history shortcut',js('document.body.dataset.page')=='8')
 today=time.strftime('%Y-%m-%d')
 value('#historyFrom',today);value('#historyTo',today);value('#historyDevice','127.0.0.1');value('#historySort','size');click('#historyFilter button');time.sleep(.8)
 print('filters',js('document.querySelector("#historyItems").innerText.slice(0,70)'))
 nav(10);mode('replay');click('#nrRefresh');time.sleep(.7)
 archive=api('R','replay')['sessions'][0]['id'];value('#nrSession',archive);until(lambda:js('LanReplay.stats().duration')>0,5)
 value('#nrSeek',int(js('LanReplay.stats().duration')/2));check('nrSeek',js('LanReplay.stats().time')>0)
 full('#nrFullscreen');click('#nvPresentation');mode('live')
 click('#gdOpen');time.sleep(.5);value('#gdSeek',17000);check('gdSeek',js('LanGuided.stats().chapter')==2)
 click('#gdReset');check('gdReset',js('LanGuided.stats().chapter')==0)
 old=js('LanGuided.stats().playing');click('#gdPlay');check('gdPlay',js('LanGuided.stats().playing')!=old)
 full('#gdFullscreen');click('#gdClose')

def pairing_ui():
 global fileid
 cdp('Page.navigate',{'url':U['A']});time.sleep(.9);until(lambda:js('!!window.LanLive?.healthy'))
 nav(6);value('#pairEndpoint',PEER['R']);click('#sendPair')
 until(lambda:len(api('R','pairing')['requests'])>0,7)
 check('UI pairing request')
 code=api('A','pairing')['requests'][-1]['code']
 cdp('Page.navigate',{'url':U['R']});time.sleep(.9);until(lambda:js('!!window.LanLive?.healthy'))
 nav(6);until(lambda:js('!!document.querySelector("#pairRequests button")'),7)
 click('#pairRequests button');check('pair dialog',js('document.querySelector("#pairDialog").open'))
 click('#closePair');check('close pairing',not js('document.querySelector("#pairDialog").open'))
 click('#pairRequests button')
 js('document.querySelector("#confirmCode").value='+json.dumps(code))
 click('#acceptPair');until(lambda:len(api('R','pairing')['trusted'])==1,8);check('approve UI')
 api('R','peers',{'peers':PEER['A']})
 fileid=fixture('Sự kiện.txt',2097152,'A')
 api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'512'})
 api('R','queue/add',{'id':fileid});api('R','replay/start',{'job':fileid})
 check('paired SHA',digest(waitstate('COMPLETED')['output'])==fileid)
 nav(4);click('#reload');time.sleep(.8)
 value('#eventFilter','COMPLETED')
 print('filtered',js('document.querySelector("#activityLog").innerText.slice(0,55)'))
 value('#eventFilter','');value('#kind','HTTP')
 print('HTTP',js('document.querySelector("#activityLog").innerText.slice(0,55)'))
 nav(0);click('#notificationsOpen');click('#notificationsRead');check('read',js('document.querySelector("#notificationCount").textContent')=='0')
 click('#notificationsClear');click('#notificationsClose')
 nav(10);mode('replay');archive=api('R','replay')['sessions'][0]['id']
 js('LanReplay.load('+json.dumps(archive)+')');value('#nrSpeed','2');click('#nrReset');click('#nrPlay');time.sleep(.45);click('#nrPause')
 print('time',js('LanReplay.stats().time'))
 mark=js('document.querySelector("#nrMarker").options[1]?.value')
 if mark:
  value('#nrMarker',mark);check('jump marker',abs(js('LanReplay.stats().time')-float(mark))<1)
 click('#gdOpen');time.sleep(.4);value('#gdArchive',archive);time.sleep(.6)
 print('archive',js('LanGuided.stats().archiveFrames'));click('#gdClose')

def remaining():
 global fileid,seq
 cdp('Network.enable');cdp('Page.enable')
 nav(10);value('#nvPorts',','.join(str(BASE+10000+i) for i in (1,2)));click('#nvScan')
 until(lambda:len(api('R','devices')['devices'])==2,8);check('nvScan ports')
 nav(6);until(lambda:js('document.querySelector("#trustedOnly").disabled'),4);check('trusted lock')
 ids=[]
 for i in [1,2]:
  fileid=fixture('Bộ lọc '+str(i)+'.txt',1048576*i)
  ids.append(fileid)
  api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'})
  api('R','queue/add',{'id':fileid})
  if i==2:api('R','replay/start',{'job':fileid})
  assert digest(waitstate('COMPLETED')['output'])==fileid
 nav(10);time.sleep(.8);value('#nvSession',ids[0]);check('nvSession',js('LanNetwork.selected()')==ids[0])
 value('#nvMotion','off');time.sleep(.3);print('motion',js('LanNetwork.stats().motion'))
 nav(0);EVENTS.clear();click('#reload');time.sleep(.6);js('1')
 check('refresh status',any(e['method']=='Network.responseReceived' and e['params']['response']['url'].endswith('/api/status') and e['params']['response']['status']==200 for e in EVENTS))
 click('#notificationsOpen');click('#notificationsClear');check('clear notices',js('!document.querySelector("#notificationsList article")'));click('#notificationsClose')
 cdp('Browser.setDownloadBehavior',{'behavior':'allow','downloadPath':str(W)});click('#exportReport')
 p=until(lambda:next(W.glob('lan-evidence-*.json'),None),6)
 check('report',fileid in json.dumps(json.loads(p.read_text(encoding='utf8'))))
 nav(8);time.sleep(.5)
 def count():return js('document.querySelectorAll("#historyItems article").length')
 for q,bad,good in [('#historyDevice','no-such-peer','127.0.0.1'),('#historyFrom','2099-01-01','2000-01-01'),('#historyTo','2001-01-01','2099-01-01')]:
  value(q,bad);click('#historyFilter button');until(lambda:count()==0,4)
  value(q,good);click('#historyFilter button');until(lambda:count()==2,4);check(q)
 value('#historySort','size');click('#historyFilter button');time.sleep(.6)
 print('size',js('document.querySelector("#historyItems h3").textContent'))
 nav(4);time.sleep(.6);value('#eventFilter','SHA-256')
 check('log query',js('document.querySelector("#activityLog").innerText.includes("SHA-256")'))
 value('#eventFilter','');k=js('document.querySelector("#kind").options[1]?.value')
 if k:
  value('#kind',k);check('kind',js('document.querySelector("#activityLog").innerText.includes('+json.dumps(k)+')'))
 click('#auto');js('document.querySelector("#activityLog").scrollTop=30');time.sleep(.5)
 print('auto',js('[document.querySelector("#auto").checked,document.querySelector("#activityLog").scrollTop]'))
 nav(10);mode('replay');time.sleep(.5);EVENTS.clear();click('#nrRefresh');time.sleep(.6);js('1')
 check('refresh replay',any(e['method']=='Network.responseReceived' and e['params']['response']['url'].endswith('/api/replay') for e in EVENTS))
 api('R','replay/stop',{});a=api('R','replay')['sessions'][0]['id'];js('LanReplay.load('+json.dumps(a)+')')
 seq+=1;ws.send(json.dumps({'id':seq,'method':'Runtime.evaluate','params':{'expression':'document.querySelector("#nrDelete").click()'}}))
 while True:
  e=json.loads(ws.recv(timeout=5))
  if e.get('method')=='Page.javascriptDialogOpening':break
  if e.get('id')==seq:raise ValueError('no dialog')
 cdp('Page.handleJavaScriptDialog',{'accept':True});until(lambda:all(r['id']!=a for r in api('R','replay')['sessions']),5);check('sandbox archive removed')
if __name__=='__main__':
 try:
  if case not in ("remaining","pairing_ui","controls","cleanup_case","follow","edges","buttons","functional","proof","stable","deep","fast","media"):raise ValueError("Unknown run")
  init();openui();globals()[case]()
 finally:
  save('errors-final.json',[m['params']['exceptionDetails'].get('exception',{}).get('description','')[:180] for m in EVENTS if m['method']=='Runtime.exceptionThrown'])
  save('checks-final.json',CHECKS)
  finish()
