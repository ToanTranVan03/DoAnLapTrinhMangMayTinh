"""Original pages: actual headless Chrome at physical sizes and zoom-equivalent CSS viewport."""
import ck071_final_helpers as t
import subprocess,os,time,json,base64,requests,psutil
from pathlib import Path
from websockets.sync.client import connect
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence/final/live-replay';OUT.mkdir(parents=True,exist_ok=True);rows=[];chrome=None
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']});t.api('R','devices/refresh',{'ports':','.join(str(x) for x in t.PORTS.values())})
 original=t.ROOT/'DEMO_VIDEO_NHOM_6/Demo_LAN_Nhom_6.mp4'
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
     if page==7:js("document.querySelectorAll('#queuePage details').forEach(d=>d.open=true);document.querySelector('#queuePage summary')?.focus()")
     info=js("({page:document.body.dataset.page,scroll:document.documentElement.scrollWidth,view:innerWidth,title:document.querySelector('h1').textContent,clippedButtons:[...document.querySelectorAll('button')].filter(b=>b.getClientRects().length&&b.clientWidth>0&&b.scrollWidth>b.clientWidth+2).map(b=>({text:b.textContent.trim(),id:b.id,scroll:b.scrollWidth,width:b.clientWidth,title:b.title})),queueRows:document.querySelectorAll('tbody tr').length,hitTest:[...document.querySelectorAll('button')].filter(b=>b.getClientRects().length&&!b.disabled&&b.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})).map(b=>{b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect(),x=Math.max(0,Math.min(innerWidth-1,r.x+r.width/2)),y=Math.max(0,Math.min(innerHeight-1,r.y+r.height/2)),top=document.elementFromPoint(x,y);return {id:b.id,text:b.textContent.trim(),closedDetails:!!b.closest('details:not([open])'),covered:!!top&&top!==b&&!b.contains(top)}}).filter(x=>x.covered)})")
     rows.append({'width':width,'height':height,'zoomEquivalent':zoom,'dark':dark,'page':page,'actual':info,'status':'PASS' if info['scroll']<=info['view']+1 and info['page']==str(page) else 'FAIL'})
     if width==1366 and zoom==1 and page in [0,7,10]:
      (OUT/('Page_'+str(page)+'_'+('dark' if dark else 'light')+'.png')).write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))

 js("go(10);window.__posts=[];window.__oldFetch=window.fetch;window.fetch=(u,o)=>{if(o?.method==='POST')window.__posts.push(String(u));return window.__oldFetch(u,o)}")
 rec=t.api('R','replay/start',{'job':flow})['id'];t.qaction(flow,'resume');t.until(lambda:t.job(flow)['completedChunks']>=1,30);t.api('R','replay/stop',{})
 assert t.job(flow)['running'],'Live must be active when Replay opens'
 js("document.querySelector('#nvMode').value='replay';document.querySelector('#nvMode').dispatchEvent(new Event('change'))")
 js('LanReplay.load('+json.dumps(rec)+')');t.until(lambda:js('LanReplay.stats().id')==rec,10);js('LanReplay.seek(0);LanReplay.toggle()');time.sleep(.5)
 active=t.job(flow)['running'];posts=js('window.__posts');assert active and not posts,{'liveRunning':active,'unexpectedPOSTs':posts}
 (OUT/'Live_Replay.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 t.until(lambda:t.completed([flow]),30);assert t.digest(t.job(flow)['output'])==flow
 archive=t.api('R','replay/frames?id='+rec);types=sorted({f['event']['type'] for f in archive['frames'] if 'event' in f})
 assert 'CHUNK_RECEIVED' in types and 'CHUNK_VERIFIED' in types,types
 (OUT/'live-replay.json').write_text(json.dumps({'FAULT-22':{'status':'PASS','actual':'recording while two-source transfer runs; actual received/verified events','types':types},'FAULT-23':{'status':'PASS','liveRunningWhileReplay':active,'controlPOSTs':posts,'sha256Valid':True}},indent=2))
 (OUT/'results.json').write_text(json.dumps({'scope':'populated pages and button hit testing in real headless Chrome; 100/125 percent viewport equivalent, not native browser zoom GUI','checks':rows},ensure_ascii=False,indent=2))
 ws.close()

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
