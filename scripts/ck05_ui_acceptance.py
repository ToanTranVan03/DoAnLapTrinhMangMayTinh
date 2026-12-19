"""Actual browser multi-select, active queue and FAILED retry, using isolated JVMs."""
import ck04_acceptance as t
import tempfile
t.OUT=t.ROOT/"CUOI_KY/CK05/evidence/ui";t.OUT.mkdir(parents=True,exist_ok=True)
t.WORK=__import__("pathlib").Path(tempfile.mkdtemp(prefix="ck05-ui-",dir=t.ROOT/"target"))
from contextlib import ExitStack
from pathlib import Path
import subprocess,os,json,time,base64
from websockets.sync.client import connect
from PIL import Image,ImageOps,ImageDraw
def main():
 checks=[]
 def check(name,value=True):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for r in "ABR":t.start(r)
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"256","scheduler":"adaptive"})
  ids=[t.addfile("Minh chứng hàng đợi %02d.bin"%i,2*1048576,"ui"+str(i)) for i in range(10)]
  profile=t.WORK/"browser"
  chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),t.URL["R"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  def close():
   if chrome.poll() is None:chrome.terminate();chrome.wait(timeout=10)
  stack.callback(close);t.until(lambda:(profile/"DevToolsActivePort").exists())
  debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
  tab=next(x for x in __import__("requests").get("http://127.0.0.1:"+debug+"/json").json() if x["type"]=="page")
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=12000000));seq=0;errors=[]
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    m=json.loads(ws.recv(timeout=25))
    if m.get("method")=="Runtime.exceptionThrown":errors.append(m["params"]["exceptionDetails"])
    if m.get("id")==seq:
     if "error" in m:raise RuntimeError(m["error"])
     return m["result"]
  def js(e):
   v=cmd("Runtime.evaluate",{"expression":e,"returnByValue":True,"awaitPromise":True})
   if "exceptionDetails" in v:raise RuntimeError(v["exceptionDetails"])
   return v["result"].get("value")
  cmd("Runtime.enable")
  t.until(lambda:js("typeof go==='function'"))
  cmd("Emulation.setDeviceMetricsOverride",{"width":1366,"height":768,"deviceScaleFactor":1,"mobile":False})
  js("go(1);document.querySelector('#discover').click()")
  t.until(lambda:js("document.querySelectorAll('[data-enqueue-select]').length===10"))
  check("real catalog offers ten file checkboxes")
  (t.OUT/"11_Multi_Select.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  js("document.querySelector('#selectAllFiles').click();document.querySelector('#enqueueSelected').click()")
  t.until(lambda:t.queue()["total"]==10);t.until(lambda:len(t.running())==2)
  check("browser multi-selection queued ten real transfers")
  t.until(lambda:sum(t.job(i)["completedChunks"] for i in ids)>0)
  js("go(7);loadQueue()");time.sleep(.3)
  check("active queue fits 1366 width",js("document.documentElement.scrollWidth<=innerWidth"))
  (t.OUT/"12_Queue_Active.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  check("SVG file icons are rendered",js("document.querySelectorAll('.fileGlyph svg').length===10"))
  js("go(9);loadPerformance()");time.sleep(3.4)
  check("actual performance page receives source metrics",js("document.querySelector('#performancePage').textContent.includes('Goodput')"))
  t.until(lambda:js("document.querySelector('#perfSpeedChart polyline').getAttribute('points').trim().split(' ').length>=2"))
  check("throughput graph has real time samples and readable size",js("document.querySelector('#perfSpeedChart svg').getBoundingClientRect().width>350&&document.querySelector('#perfSpeedChart svg').getBoundingClientRect().height>=100"))
  for width,height in [(1366,768),(1920,1080)]:
   cmd("Emulation.setDeviceMetricsOverride",{"width":width,"height":height,"deviceScaleFactor":1,"mobile":False})
   for dark in [False,True]:
    js("document.body.classList.toggle('dark',"+str(dark).lower()+")")
    check("performance fits "+str(width)+" "+str(dark),js("document.documentElement.scrollWidth<=innerWidth"))
    (t.OUT/("Performance_"+str(width)+("_Dark" if dark else "_Light")+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  summary=t.ROOT/"CUOI_KY/CK05/evidence/benchmark/summary.json"
  if summary.exists():
   document=cmd("DOM.getDocument")
   node=cmd("DOM.querySelector",{"nodeId":document["root"]["nodeId"],"selector":"#benchmarkImport"})["nodeId"]
   cmd("DOM.setFileInputFiles",{"nodeId":node,"files":[str(summary)]})
   t.until(lambda:js("document.querySelectorAll('#benchmarkChart .perfBar').length===30"))
   check("benchmark graph imports 30 real summary rows")
   js("document.querySelector('#benchmarkChart').scrollIntoView()")
   (t.OUT/"15_Benchmark_Imported.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
   js("document.querySelector('#perfDecisions').scrollIntoView()")
   (t.OUT/"16_Scheduling_Decisions.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  js("go(7);loadQueue()");time.sleep(.3)
  # Mutate only a generated test destination, after enqueue, to exercise the failed-assembly path.
  id=t.running()[0]["id"];personal=Path(t.job(id)["output"]);personal.write_bytes(b"late generated collision")
  t.api("R","settings",{"downloadLimitKiB":"0","scheduler":"adaptive"})
  t.until(lambda:t.job(id)["state"]=="FAILED",timeout=45)
  check("late destination collision becomes FAILED without overwrite",personal.read_bytes()==b"late generated collision")
  js("loadQueue()");time.sleep(.3)
  (t.OUT/"13_FAILED.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  check("FAILED main label is not fake 100 percent",js("Array.from(document.querySelectorAll('.queueCard[data-state=FAILED] .fileProgressLabel')).some(x=>x.textContent==='Thất bại')"))
  t.enqueue(id,name="Đổi tên sau thất bại.bin");t.qaction(id,"retry")
  t.until(lambda:t.job(id)["state"]=="COMPLETED")
  check("safe rename and retry completes with independent SHA",t.digest(t.job(id)["output"])==id and personal.read_bytes()==b"late generated collision")
  t.until(lambda:t.completed(ids),timeout=45)
  check("all ten browser-selected files SHA256",all(t.digest(t.job(i)["output"])==i for i in ids))
  r=__import__("requests").post(t.URL["R"]+"/api/queue/settings",headers={"X-Lan-Token":t.TOKENS["R"]},data={"maxConcurrent":"1"},timeout=8)
  check("queue mutation rejects absent Origin",r.status_code==403)
  r=__import__("requests").get(t.URL["R"]+"/api/history",timeout=8);check("history rejects absent admin token",r.status_code==403)
  check("performance rejects absent admin token",__import__("requests").get(t.URL["R"]+"/api/performance",timeout=8).status_code==403)
  js("go(8);loadHistory()");time.sleep(.6);js("document.querySelector('[data-hact=detail]').click()")
  t.until(lambda:js("document.querySelector('#historyDialog').open"))
  check("browser session detail dialog opens")
  check("structured history contains real metadata",js("document.querySelector('#historyStructured').textContent.length>200"))
  check("technical JSON separately collapsed",js("!document.querySelector('#historyDetail').parentElement.open"))
  (t.OUT/"14_History_Detail.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  check("no uncaught browser exceptions on CK05 pages",not errors)
  (t.OUT/"ui-extra-results.json").write_text(json.dumps({"scope":"three JVMs/browser, isolated HTTP loopback","checks":checks},ensure_ascii=False,indent=2),encoding="utf8")
  pics=sorted(t.OUT.glob("[0-9]*.png"));canvas=Image.new("RGB",(960,300*((len(pics)+1)//2)),"white")
  for i,p in enumerate(pics):
   with Image.open(p) as im:canvas.paste(ImageOps.contain(im,(478,270)),(i%2*480,i//2*300))
   ImageDraw.Draw(canvas).text((i%2*480+5,i//2*300+275),p.stem,fill="black")
  canvas.save(t.OUT/"Tong_hop.png");print("CK05 UI PASS",len(checks),flush=True)
if __name__=="__main__":main()
