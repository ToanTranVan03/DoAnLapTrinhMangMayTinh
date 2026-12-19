"""Original pages: actual headless Chrome at physical sizes and zoom-equivalent CSS viewport."""
import ck071_final_helpers as t
import subprocess,os,time,json,base64,requests,psutil
from pathlib import Path
from websockets.sync.client import connect
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence/ui';OUT.mkdir(parents=True,exist_ok=True);rows=[];chrome=None
try:
 t.start('R');profile=t.WORK/'chrome'
 chrome=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),t.URL['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 t.until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0]
 tab=t.until(lambda:next((x for x in requests.get('http://127.0.0.1:'+port+'/json').json() if x['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000);seq=0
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
     info=js("({page:document.body.dataset.page,scroll:document.documentElement.scrollWidth,view:innerWidth,title:document.querySelector('h1').textContent})")
     rows.append({'width':width,'height':height,'zoomEquivalent':zoom,'dark':dark,'page':page,'actual':info,'status':'PASS' if info['scroll']<=info['view']+1 and info['page']==str(page) else 'FAIL'})
     if width==1366 and zoom==1 and page in [0,10]:
      (OUT/('Page_'+str(page)+'_'+('dark' if dark else 'light')+'.png')).write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 (OUT/'results.json').write_text(json.dumps({'scope':'headless Chrome; CSS viewport/device scale equivalent of 100/125 percent, not native Chrome zoom GUI; empty isolated Receiver pages','checks':rows,'work':str(t.WORK)},ensure_ascii=False,indent=2));print('UI',len(rows),'FAIL',sum(x['status']=='FAIL' for x in rows),flush=True);ws.close()
finally:
 if chrome and chrome.poll() is None:
  for child in psutil.Process(chrome.pid).children(recursive=True):
   try:child.kill()
   except psutil.NoSuchProcess:pass
  chrome.kill();chrome.wait()
 t.cleanup()
