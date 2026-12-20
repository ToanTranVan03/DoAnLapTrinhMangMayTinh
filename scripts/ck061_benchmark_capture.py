"""Capture the actual imported historical benchmark, no fixture or invented measurements."""
import ck061_helpers as t
from contextlib import ExitStack
from pathlib import Path
import os,subprocess,json,base64,time,requests,shutil
from websockets.sync.client import connect
import psutil
from PIL import Image,ImageDraw
def main():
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
  t.until(lambda:js("window.LanLive?.healthy"));js("go(9);document.body.classList.add('dark')")
  cmd("DOM.enable");doc=cmd("DOM.getDocument");node=cmd("DOM.querySelector",{"nodeId":doc["root"]["nodeId"],"selector":"#benchmarkImport"})
  cmd("DOM.setFileInputFiles",{"nodeId":node["nodeId"],"files":[str(t.ROOT/"CUOI_KY/CK05/ket-qua/summary.json")]})
  t.until(lambda:js("document.querySelectorAll('#benchmarkChart rect').length===30"));js("document.querySelector('#benchmarkImport').closest('label').previousElementSibling.scrollIntoView({block:'start'});scrollBy(0,-20)")
  (t.OUT/"11_Benchmark.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  print("Actual historical benchmark screenshot: 30 bars / 10 scenarios",flush=True)
 root=t.WORK.resolve();assert root.parent==(t.ROOT/"target").resolve() and root.name.startswith("ck061-live-");shutil.rmtree(root)
 pics=sorted(t.OUT.glob("[0-9]*.png"));canvas=Image.new("RGB",(1200,270*((len(pics)+2)//3)),"#eaf0f6");draw=ImageDraw.Draw(canvas)
 for i,p in enumerate(pics):
  im=Image.open(p);im.thumbnail((392,238));x=i%3*400;y=i//3*270;canvas.paste(im,(x,y+25));draw.text((x+4,y+4),p.stem,fill="#172940")
 canvas.save(t.OUT/"Tong_hop.png")
if __name__=="__main__":main()
