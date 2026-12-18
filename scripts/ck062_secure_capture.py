"""Actual secure Network page screenshot, with no pairing codes in the visualization."""
from pathlib import Path
from contextlib import ExitStack
import os,subprocess,time,json,base64,requests,psutil,tempfile,shutil
from websockets.sync.client import connect
def capture(url,out,ports):
 import ck062_helpers as t
 work=Path(tempfile.mkdtemp(prefix="ck062-capture-",dir=t.ROOT/"target"))
 with ExitStack() as stack:
  profile=work/"chrome"
  chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  def close():
   if chrome.poll() is None:
    for child in psutil.Process(chrome.pid).children(recursive=True):
     try:child.kill()
     except psutil.NoSuchProcess:pass
    chrome.kill();chrome.wait(timeout=15)
  stack.callback(close);t.until(lambda:(profile/"DevToolsActivePort").exists());debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
  tab=t.until(lambda:next((x for x in requests.get("http://127.0.0.1:"+debug+"/json").json() if x["type"]=="page"),None))
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=12000000));seq=0
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    m=json.loads(ws.recv(timeout=20))
    if m.get("id")==seq:
     if "error" in m:raise RuntimeError(m["error"])
     return m["result"]
  def js(code):return cmd("Runtime.evaluate",{"expression":code,"returnByValue":True}).get("result",{}).get("value")

  cmd("Emulation.setDeviceMetricsOverride",{"width":1366,"height":768,"deviceScaleFactor":1,"mobile":False})
  t.until(lambda:js("window.LanLive?.healthy&&!!window.LanNetwork"))
  js("go(10);document.body.classList.add('dark')")
  js("document.querySelector('#nvPorts').value="+json.dumps(ports)+";document.querySelector('#nvScan').click()")
  t.until(lambda:js("document.querySelector('#nvTimeline').textContent.includes('DISCOVERY_FINISHED')"))
  time.sleep(.2)
  assert js("document.querySelector('#nvAccessible').textContent.includes('chờ đối chiếu')")
  Path(out).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
 assert work.resolve().parent==(t.ROOT/"target").resolve()
 shutil.rmtree(work)
 # Import of the reused read-only helper allocates an unused empty fixture root.
 if t.WORK.exists() and not any(t.WORK.iterdir()):t.WORK.rmdir()
