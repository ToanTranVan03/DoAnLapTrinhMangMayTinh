"""Actual CK06.2 browser / loopback validation, never writes simulated data to backend."""
import ck064_helpers as t
from pathlib import Path
from contextlib import ExitStack
import subprocess,os,time,json,base64,hashlib,requests,threading,shutil,socket
import psutil
from PIL import Image,ImageDraw
from websockets.sync.client import connect
def main():
 import zipfile
 with zipfile.ZipFile(t.JAR) as jar:
  assert jar.read('web/assets/animation/engine.js')==(t.ROOT/'src/main/resources/web/assets/animation/engine.js').read_bytes(),'Package current source before Guided capture'
 checks=[];errors=[];network=[];metrics=[]
 def check(name,value=True):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for role in "CD":
   with socket.socket() as sock:sock.bind(("127.0.0.1",0));t.PORTS[role]=sock.getsockname()[1]
   t.URL[role]="http://127.0.0.1:"+str(t.PORTS[role])
  # Reuse only the actual recording DB from the just-completed CK06.4 trial.
  receipt=json.loads((t.OUT/'acceptance.json').read_text(encoding='utf-8'));recording=receipt['recordingId']
  import sqlite3
  source=None
  for db in (t.ROOT/'target').glob('ck064-live-*/R/session-replay.db'):
   if db.is_relative_to(t.WORK):continue
   with sqlite3.connect(db) as conn:
    if conn.execute('SELECT 1 FROM sessions WHERE id=?',(recording,)).fetchone():source=db;break
  assert source is not None,'Actual recording DB must exist before cleanup'
  root=t.WORK/'R';root.mkdir(exist_ok=True);shutil.copy2(source,root/'session-replay.db')
  for role in "R":t.start(role)
  profile=t.WORK/"chrome"
  chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),t.URL["R"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  def close():
   if chrome.poll() is None:
    for child in psutil.Process(chrome.pid).children(recursive=True):
     try:child.kill()
     except psutil.NoSuchProcess:pass
    chrome.kill();chrome.wait(timeout=15)
  stack.callback(close);t.until(lambda:(profile/"DevToolsActivePort").exists())
  debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
  tab=t.until(lambda:next((x for x in requests.get("http://127.0.0.1:"+debug+"/json").json() if x["type"]=="page"),None))
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=100000000,ping_interval=None));seq=0
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    m=json.loads(ws.recv(timeout=240))
    if m.get("method")=="Runtime.exceptionThrown":errors.append(m["params"]["exceptionDetails"])
    if m.get("method")=="Network.requestWillBeSent":network.append({"t":time.time(),"url":m["params"]["request"]["url"],"method":m["params"]["request"]["method"]})
    if m.get("method")=="Network.responseReceived" and m["params"]["response"]["status"]>=400:errors.append({"resource":m["params"]["response"]["url"],"status":m["params"]["response"]["status"]})
    if m.get("id")==seq:
     if "error" in m:raise RuntimeError(m["error"])
     return m.get("result",{})
  def js(code):
   x=cmd("Runtime.evaluate",{"expression":code,"returnByValue":True,"awaitPromise":True})
   if x.get("exceptionDetails"):raise RuntimeError(x["exceptionDetails"])
   return x.get("result",{}).get("value")
  def wait(code,timeout=35):return t.until(lambda:js(code),timeout)
  def shot(name): (t.OUT/(name+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png","captureBeyondViewport":False})["data"]))
  cmd("Runtime.enable");cmd("Network.enable");cmd("Page.enable")
  cmd("Emulation.setDeviceMetricsOverride",{"width":1920,"height":1080,"deviceScaleFactor":1,"mobile":False})

  wait("window.LanLive?.healthy&&!!window.LanGuided")
  js("go(10)");mark=len(network);js('LanGuided.show()');wait("document.querySelector('#gdDialog').open")
  js("LanGuided.load("+json.dumps(recording)+")");wait('LanGuided.stats().archiveFrames>0')
  check('actual archive loaded in Guided Demo',js('LanGuided.stats().archiveFrames')==receipt['frameCount'])
  check('twenty guided chapters',js('LanGuided.chapters().length')==20)
  for index in range(20):
   js('LanGuided.seek('+str(index*7500+2200)+')');time.sleep(.05)
   check('chapter '+str(index+1)+' reachable',js('LanGuided.stats().chapter')==index)
   if index in [0,2,3,5,6,12,13,14,15,17,18,19]:shot('Guide_'+str(index+1).zfill(2))
  js('LanGuided.seek(15000);LanGuided.play()');time.sleep(.3);js('LanGuided.pause()');st=js('LanGuided.stats().time');time.sleep(.25);check('guide pause freezes time',js('LanGuided.stats().time')==st)
  js("document.querySelector('#gdNext').click()");check('guide next',js('LanGuided.stats().chapter')==3)
  js("document.querySelector('#gdPrev').click()");check('guide previous',js('LanGuided.stats().chapter')==2)
  js("document.querySelector('#gdReset').click()");check('guide restart',js('LanGuided.stats().time')==0)
  for dark in [False,True]:
   js("document.body.classList."+('add' if dark else 'remove')+"('dark')")
   for width,height in [(1366,768),(1920,1080)]:
    cmd('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False});time.sleep(.15)
    check('guided fits '+str(width)+str(dark),js("(()=>{const r=document.querySelector('#gdCanvas').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight})()"))
    shot('Presentation_'+str(width)+('_Dark' if dark else '_Light'))
  result=cmd('Runtime.evaluate',{'expression':"new Promise(resolve=>{document.querySelector('#gdFullscreen').click();setTimeout(()=>resolve(!!document.fullscreenElement),150)})",'awaitPromise':True,'returnByValue':True,'userGesture':True});check('guided Fullscreen API entered',result.get('result',{}).get('value') is True)
  js('document.exitFullscreen()');cmd('Emulation.setDeviceMetricsOverride',{'width':1920,'height':1080,'deviceScaleFactor':1,'mobile':False})
  js("document.body.classList.add('dark')")
  chapters=js('LanGuided.chapters()');(t.OUT/'guided-chapters.json').write_text(json.dumps(chapters,ensure_ascii=False,indent=2),encoding='utf-8')
  supported=js("['video/mp4;codecs=avc1.42001E','video/mp4;codecs=avc1.42E01E','video/mp4','video/webm;codecs=vp9'].filter(s=>MediaRecorder.isTypeSupported(s))")
  check('native offline video encoder available',bool(supported));mime=supported[0]
  browser=psutil.Process(chrome.pid)
  def tree():
   cpu=rss=0
   for p in [browser]+browser.children(recursive=True):
    try:cpu+=sum(p.cpu_times()[:2]);rss+=p.memory_info().rss
    except psutil.NoSuchProcess:pass
   return cpu,rss
  cpu0,rss0=tree();start=time.monotonic()
  video=js("""new Promise((resolve,reject)=>{try{
   const canvas=document.querySelector('#gdCanvas'),stream=canvas.captureStream(30),parts=[],recorder=new MediaRecorder(stream,{mimeType:"""+json.dumps(mime)+""",videoBitsPerSecond:1800000});
   recorder.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};recorder.onerror=reject;
   recorder.onstop=async()=>{stream.getTracks().forEach(t=>t.stop());let value='',bytes=new Uint8Array(await new Blob(parts).arrayBuffer());for(let i=0;i<bytes.length;i+=8192)value+=String.fromCharCode(...bytes.subarray(i,i+8192));resolve(btoa(value))};
   LanGuided.seek(0);recorder.start(250);LanGuided.play();setTimeout(()=>recorder.stop(),151000);
  }catch(e){reject(e)}})""")
  suffix='.mp4' if 'mp4' in mime else '.webm';path=t.OUT/('Preview_CK06_4'+suffix);path.write_bytes(base64.b64decode(video));cpu1,rss1=tree();stats=js('LanGuided.stats()')
  check('guided plays all the way to conclusion',stats['chapter']==19 and not stats['playing'])
  check('guidance sends no POST controls',not [x for x in network[mark:] if x['method']=='POST' and '/api/' in x['url']])
  js('LanGuided.close()');check('guided closes and stops renderer',not js('LanGuided.stats().open') and not js('LanGuided.stats().raf'))
  expected=[x for x in errors if x.get('status')==403 and any(x.get('resource','').endswith(y) for y in ['/api/events','/api/dashboard'])];unexpected=[x for x in errors if x not in expected];check('no guided console or resource errors',not unexpected)
  (t.OUT/'guided.json').write_text(json.dumps({'checks':checks,'jarSha256':t.digest(t.JAR),'scope':'Chrome real Canvas with actual SQLite archive; one laptop loopback, not physical LAN','recordingId':recording,'videoFile':path.name,'mime':mime,'supportedMimes':supported,'seconds':time.monotonic()-start,'render':stats,'browserTreeRSSBytes':rss1,'browserTreeCPUSeconds':cpu1-cpu0,'unexpectedErrors':unexpected},ensure_ascii=False,indent=2),encoding='utf-8')
  print('GUIDED PASS',len(checks),mime,flush=True)
if __name__=='__main__':main()
