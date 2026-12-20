"""Actual CK06.2 browser / loopback validation, never writes simulated data to backend."""
import ck063_helpers as t
from pathlib import Path
from contextlib import ExitStack
import subprocess,os,time,json,base64,hashlib,requests,threading,shutil,socket
import psutil
from PIL import Image,ImageDraw
from websockets.sync.client import connect
def main():
 checks=[];errors=[];network=[];metrics=[]
 def check(name,value=True):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for role in "CD":
   with socket.socket() as sock:sock.bind(("127.0.0.1",0));t.PORTS[role]=sock.getsockname()[1]
   t.URL[role]="http://127.0.0.1:"+str(t.PORTS[role])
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
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=16000000,ping_interval=None));seq=0
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    m=json.loads(ws.recv(timeout=150))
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

  wait("window.LanLive?.healthy&&!!window.LanNetwork")
  js("go(10);document.querySelector('#nvMode').value='lab';document.querySelector('#nvMode').dispatchEvent(new Event('change'));document.querySelector('#nvLesson').value='1';document.querySelector('#nvLesson').dispatchEvent(new Event('change'));document.querySelector('#nvPresentation').click()")
  for width,height in [(1366,768),(1920,1080)]:
   cmd('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False});time.sleep(.3)
   check('presentation no horizontal overflow '+str(width),js('document.documentElement.scrollWidth<=innerWidth'))
   check('canvas and main controls visible '+str(width),js("document.querySelector('#nvCanvas').getBoundingClientRect().bottom<=innerHeight&&document.querySelector('#nvLabControls').getBoundingClientRect().top>=0"))
   shot('12_Presentation_'+str(width))
  result=cmd('Runtime.evaluate',{'expression':"document.documentElement.requestFullscreen().then(()=>!!document.fullscreenElement)",'awaitPromise':True,'returnByValue':True,'userGesture':True})
  check('browser Fullscreen API actually entered',result.get('result',{}).get('value') is True)
  js('document.exitFullscreen()');js("document.querySelector('#nvPlay').click()");time.sleep(.25);js('go(1)');time.sleep(.2)
  check('both animation engines stop away',js('!LanNetwork.stats().rafActive&&!LanNetwork.stats().clockTimerActive&&!LanReplay.stats().rafActive&&!LanReplay.stats().clockTimerActive'))
  (t.OUT/'presentation.json').write_text(json.dumps({'checks':checks,'scope':'actual Chrome headless Fullscreen API, not physical projector or F6 GUI','jarSha256':t.digest(t.JAR)},indent=2),encoding='utf-8')
  print('PRESENTATION PASS',len(checks),flush=True)
if __name__=='__main__':main()
