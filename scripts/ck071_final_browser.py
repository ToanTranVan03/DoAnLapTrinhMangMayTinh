"""Original pages: actual headless Chrome at physical sizes and zoom-equivalent CSS viewport."""
import ck071_final_helpers as t
import subprocess,os,time,json,base64,requests,psutil
from pathlib import Path
from websockets.sync.client import connect
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence/final/browser';OUT.mkdir(parents=True,exist_ok=True);rows=[];chrome=None
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']});t.api('R','devices/refresh',{'ports':','.join(str(x) for x in t.PORTS.values())})
 original=Path(os.environ['CK07_MP4_FILE']).expanduser().resolve()
 assert original.is_file(),'Set CK07_MP4_FILE to an authorized MP4 fixture'
 import shutil
 for role in 'AB':shutil.copyfile(original,t.WORK/role/'shared'/original.name)
 vid=t.api('A','share',{'path':str(t.WORK/'A/shared'/original.name)})['id'];assert t.api('B','share',{'path':str(t.WORK/'B/shared'/original.name)})['id']==vid
 t.api('R','settings',{'downloadLimitKiB':'2048','scheduler':'round-robin'});t.enqueue(vid);t.until(lambda:t.completed([vid]),30);videojob=t.job(vid)
 assert len([v for v in videojob['sources'].values() if v>0])==2
 media={'originalSHA256':t.digest(original),'A':t.digest(t.WORK/'A/shared'/original.name),'B':t.digest(t.WORK/'B/shared'/original.name),'R':t.digest(videojob['output']),'sources':videojob['sources']};assert len(set(media[k] for k in ['originalSHA256','A','B','R']))==1
 shared=t.WORK/'R/shared/Tệp chia sẻ kiểm thử.txt';shared.write_text('LAN Transfer Pro Nhóm6',encoding='utf-8');t.api('R','share',{'path':str(shared)})
 flow=t.addfile('Browser soak8MiB.bin',8*1048576,'CK071_FINAL_BROWSER');t.api('R','settings',{'downloadLimitKiB':'512','scheduler':'round-robin'});t.enqueue(flow);t.qaction(flow,'pause');t.until(lambda:not t.job(flow)['running'])
 profile=t.WORK/'chrome'
 chrome=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--autoplay-policy=no-user-gesture-required','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),t.URL['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 t.until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0]
 tab=t.until(lambda:next((x for x in requests.get('http://127.0.0.1:'+port+'/json').json() if x['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);seq=0
 def cmd(method,params=None):
  global seq
  seq+=1;ws.send(json.dumps({'id':seq,'method':method,'params':params or {}}))
  while True:
   m=json.loads(ws.recv(timeout=30))
   if m.get('id')==seq:return m.get('result',{})
 def js(code):return cmd('Runtime.evaluate',{'expression':code,'returnByValue':True,'awaitPromise':True}).get('result',{}).get('value')
 t.until(lambda:js('!!window.LanLive&&!!window.LanNetwork'))
 for width,height in [(1366,768),(1920,1080)]:
  for zoom in [1,1.25]:
   cmd('Emulation.setDeviceMetricsOverride',{'width':int(width/zoom),'height':int(height/zoom),'deviceScaleFactor':zoom,'mobile':False})
   for dark in [False,True]:
    js("document.body.classList.toggle('dark',"+str(dark).lower()+")")
    for page in range(11):
     js('go('+str(page)+')');time.sleep(.15)
     info=js("({page:document.body.dataset.page,scroll:document.documentElement.scrollWidth,view:innerWidth,title:document.querySelector('h1').textContent,clippedButtons:[...document.querySelectorAll('button')].filter(b=>b.getClientRects().length&&b.clientWidth>0&&b.scrollWidth>b.clientWidth+2).map(b=>({text:b.textContent.trim(),id:b.id,scroll:b.scrollWidth,width:b.clientWidth,title:b.title})),queueRows:document.querySelectorAll('tbody tr').length})")
     rows.append({'width':width,'height':height,'zoomEquivalent':zoom,'dark':dark,'page':page,'actual':info,'status':'PASS' if info['scroll']<=info['view']+1 and info['page']==str(page) else 'FAIL'})
     if width==1366 and zoom==1 and page in [0,10]:
      (OUT/('Page_'+str(page)+'_'+('dark' if dark else 'light')+'.png')).write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 # Actual decode/playback in an isolated test origin; production CSP remains unchanged.
 import http.server,threading,functools,urllib.parse
 class MediaHandler(http.server.SimpleHTTPRequestHandler):
  def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(t.WORK/'R/downloads'),**kwargs)
  def log_message(self,fmt,*args):
   with (OUT/'media-server.log').open('a',encoding='utf-8') as log:log.write((fmt%args)+'\n')
  def do_GET(self):
   if self.path=='/favicon.ico':self.send_response(204);self.end_headers();return
   super().do_GET()
 handler=MediaHandler
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start()
 mediaURL='http://127.0.0.1:'+str(server.server_port)+'/'
 target=cmd('Target.createTarget',{'url':mediaURL})['targetId'];entry=t.until(lambda:next((x for x in requests.get('http://127.0.0.1:'+port+'/json').json() if x['id']==target),None));appWS=ws
 ws=connect(entry['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None)
 fileURL=mediaURL+urllib.parse.quote(Path(videojob['output']).name)
 expression="(async()=>{const v=document.createElement('video');v.muted=true;v.src="+json.dumps(fileURL)+";document.body.append(v);await v.play();await new Promise(r=>setTimeout(r,1200));const result={time:v.currentTime,duration:v.duration,ready:v.readyState,width:v.videoWidth,height:v.videoHeight,error:v.error?.message};v.pause();return result})()"
 media['decodePlayback']=js(expression);assert media['decodePlayback']['time']>0 and media['decodePlayback']['width']>0,media
 ws.close();ws=appWS;cmd('Target.closeTarget',{'targetId':target});server.shutdown();server.server_close();(OUT/'media-mp4.json').write_text(json.dumps(media,indent=2))
 # Specialized 180-second browser + JVM test; preserve the earlier valid general soak.
 js('go(0)');t.qaction(flow,'resume');samples=[];transfers=0;begin=time.monotonic();deadline=begin+180
 from java_tools import java_tool
 def listeners():
  obj=cmd('Runtime.evaluate',{'expression':'document','returnByValue':False})['result']['objectId'];found=cmd('DOMDebugger.getEventListeners',{'objectId':obj});cmd('Runtime.releaseObject',{'objectId':obj});return len(found.get('listeners',[]))
 firstListeners=listeners()
 while time.monotonic()<deadline:
  j=t.job(flow)
  if j['state']=='COMPLETED' and not j['running']:
   assert t.digest(j['output'])==flow;transfers+=1;output=Path(j['output']);t.api('R','remove',{'id':flow});output.unlink();t.enqueue(flow)
  procs=[]
  for role,process in t.PROCS.items():
   pr=psutil.Process(process.pid);gc=subprocess.run([str(java_tool('jstat')),'-gc',str(process.pid)],capture_output=True,text=True,timeout=10)
   procs.append({'role':role,'rss':pr.memory_info().rss,'threads':pr.num_threads(),'handles':pr.num_handles(),'gc':gc.stdout.strip(),'gcExit':gc.returncode})
  samples.append({'elapsed':time.monotonic()-begin,'heap':cmd('Runtime.getHeapUsage'),'listeners':listeners(),'SSE':js('({healthy:LanLive.healthy,frames:LanLive.frames,reconnects:LanLive.reconnects})'),'jvms':procs,'freeBytes':shutil.disk_usage(t.ROOT).free,'workBytes':sum(f.stat().st_size for f in t.WORK.rglob('*') if f.is_file())})
  assert samples[-1]['freeBytes']>8*2**30 and samples[-1]['workBytes']<3*2**30
  (OUT/'browser-soak-progress.json').write_text(json.dumps(samples,indent=2));time.sleep(min(10,max(0,deadline-time.monotonic())))
 assert samples[-1]['SSE']['frames']>samples[0]['SSE']['frames'] and samples[-1]['SSE']['healthy'];assert listeners()==firstListeners
 (OUT/'browser-soak.json').write_text(json.dumps({'elapsedSeconds':time.monotonic()-begin,'transfersSHA256Valid':transfers,'documentListenersBefore':firstListeners,'after':listeners(),'samples':samples,'scope':'specialized browser180seconds while real8MiB transfers run; jstat heap/GC, no claim of long-term leak freedom'},indent=2))
 (OUT/'results.json').write_text(json.dumps({'scope':'headless Chrome; CSS viewport/device scale equivalent of 100/125 percent, not native Chrome zoom GUI; populated isolated A/B/R pages with peers, UDP directory, shares, completed history and paused queue','checks':rows,'work':str(t.WORK)},ensure_ascii=False,indent=2));print('UI',len(rows),'FAIL',sum(x['status']=='FAIL' for x in rows),flush=True);ws.close()
finally:
 if chrome and chrome.poll() is None:
  for child in psutil.Process(chrome.pid).children(recursive=True):
   try:child.kill()
   except psutil.NoSuchProcess:pass
  chrome.kill();chrome.wait()
 t.cleanup()
 import shutil
 for log in t.WORK.glob('*.log'):shutil.copyfile(log,OUT/(log.name+'.txt'))
 assert t.WORK.resolve().parent==(t.ROOT/'target').resolve() and t.WORK.name.startswith('ck071-final-live-')
 shutil.rmtree(t.WORK);(OUT/'sandbox-cleanup.json').write_text(json.dumps({'removed':True,'path':str(t.WORK)}))
