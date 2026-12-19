"""Real foreground/background Chrome-tab lifecycle and motion-off player clock."""
import ck062_helpers as t
from pathlib import Path
from contextlib import ExitStack
import subprocess,os,time,json,base64,requests,shutil,psutil
from websockets.sync.client import connect
def main():
 checks=[];errors=[];network=[]
 def check(name,ok=True):
  if not ok:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup);t.start("R")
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
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=16000000));seq=0
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    m=json.loads(ws.recv(timeout=30))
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


  wait("window.LanLive?.healthy&&!!window.LanNetwork");js("go(10);document.querySelector('#nvMode').value='lab';document.querySelector('#nvMode').dispatchEvent(new Event('change'));document.querySelector('#nvLesson').value='1';document.querySelector('#nvLesson').dispatchEvent(new Event('change'))")
  js("document.querySelector('#nvMotion').value='off';document.querySelector('#nvMotion').dispatchEvent(new Event('change'));document.querySelector('#nvPlay').click()")
  time.sleep(3);check("off mode still advances lesson on time",js("LanNetwork.stats().step>=1"))
  js("document.querySelector('#nvPause').click()");time.sleep(.1);check("paused player has neither RAF nor timer",js("!LanNetwork.stats().rafActive&&!LanNetwork.stats().clockTimerActive"))
  js("document.querySelector('#nvMotion').value='normal';document.querySelector('#nvMotion').dispatchEvent(new Event('change'));document.querySelector('#nvReset').click();document.querySelector('#nvPlay').click()")
  time.sleep(.2);before=js("LanNetwork.stats().frames")
  extra=cmd("Target.createTarget",{"url":"about:blank","background":False})["targetId"];cmd("Target.activateTarget",{"targetId":extra});time.sleep(.3)
  hidden=js("document.hidden");frozen=js("LanNetwork.stats()")
  if hidden:
   check("real background tab pauses player",not frozen["playing"])
   check("real background tab releases RAF/timer",not frozen["rafActive"] and not frozen["clockTimerActive"])
  else:
   # Some headless builds keep all pages visible; never claim this branch verified hidden behavior.
   print("LIMIT: headless tab did not become hidden",flush=True)
  cmd("Target.closeTarget",{"targetId":extra});cmd("Target.activateTarget",{"targetId":tab["id"]});time.sleep(.3)
  check("returning tab keeps latest snapshot",js("LanDashboard.state()!=null"))
  check("no runtime exceptions",not [e for e in errors if not e.get("resource")])
  (t.OUT/"tab-lifecycle.json").write_text(json.dumps({"scope":"actual Chrome target activation on isolated browser","checks":checks,"documentHiddenObserved":hidden,"backgroundStats":frozen},indent=2),encoding="utf8")
 work=t.WORK.resolve();assert work.parent==(t.ROOT/"target").resolve() and work.name.startswith("ck062-live-");shutil.rmtree(work)
if __name__=="__main__":main()
