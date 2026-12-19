"""Actual CK06.1 isolated HTTP loopback/SSE/browser acceptance; never uses user demo nodes."""
import ck062_helpers as t
t.OUT=t.OUT/"ck061-regression";t.OUT.mkdir(parents=True,exist_ok=True)
from pathlib import Path
from contextlib import ExitStack
import subprocess,os,time,json,base64,hashlib,requests,threading,shutil
import psutil
from PIL import Image,ImageDraw
from websockets.sync.client import connect
def main():
 checks=[];errors=[];network=[];metrics=[];started=time.time()
 def check(name,value=True):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for r in "ABR":t.start(r)
  check("three isolated JVMs",len({p.pid for p in t.PROCS.values()})==3)
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"4096","scheduler":"round-robin"})
  # Native random fixture, single physical source copy plus hard link.
  fixture=t.WORK/"A/shared/CK061-128MiB.bin"
  with fixture.open("wb") as out:
   for _ in range(128):out.write(os.urandom(1048576))
  other=t.WORK/"B/shared"/fixture.name;os.link(fixture,other)
  id=t.api("A","share",{"path":str(fixture)})["id"];check("two sources identical",t.api("B","share",{"path":str(other)})["id"]==id)
  check("no token SSE denied",requests.get(t.URL["R"]+"/api/events",timeout=3).status_code==403)
  check("foreign origin SSE denied",requests.get(t.URL["R"]+"/api/events",headers={"X-Lan-Token":t.TOKENS["R"],"Origin":"https://untrusted.invalid"},timeout=3).status_code==403)
  check("token URL forbidden",requests.get(t.URL["R"]+"/api/events?token=x",headers={"X-Lan-Token":t.TOKENS["R"]},timeout=3).status_code==403)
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
    if m.get("method")=="Network.requestWillBeSent":network.append({"t":time.time(),"url":m["params"]["request"]["url"]})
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
  wait("window.LanLive?.healthy && !!window.LanDashboard?.state()")
  js("go(0);document.body.classList.remove('dark')");shot("01_Dashboard_Light")
  js("document.body.classList.add('dark')");shot("02_Dashboard_Dark")
  check("no inline executable scripts",js("document.querySelectorAll('script:not([src])').length===0"))
  check("healthy SSE",js("LanLive.healthy"))
  extra=[cmd("Target.createTarget",{"url":t.URL["R"],"background":True})["targetId"] for _ in range(2)]
  t.until(lambda:t.api("R","dashboard")["events"]["clients"]>=3,25)
  check("three actual Chrome tabs have independent SSE")
  for target in extra:cmd("Target.closeTarget",{"targetId":target})
  t.until(lambda:t.api("R","dashboard")["events"]["clients"]==1,15)
  check("closing extra tabs releases SSE clients")
  # Idle request/CPU/RSS measurement in the same browser and JVMs.
  begin=time.time();before=len(network);proc=psutil.Process(t.PROCS["R"].pid);cpu0=sum(proc.cpu_times()[:2])
  for _ in range(10):time.sleep(1);js("LanLive.healthy")
  idle=[x for x in network[before:] if "/api/status" in x["url"] or "/api/pairing" in x["url"] or "/api/performance" in x["url"]]
  metrics.append({"scope":"10s idle SSE dashboard","seconds":time.time()-begin,"periodicStatusPairingPerformanceRequests":len(idle),"receiverRSS":proc.memory_info().rss,"receiverCPUSeconds":sum(proc.cpu_times()[:2])-cpu0,"live":js("LanDashboard.stats()")})
  check("no legacy polling while SSE healthy",len(idle)==0)
  t.enqueue(id)
  wait("LanDashboard.state()?.jobs.some(j=>j.state==='DOWNLOADING'&&j.completedChunks>2)",45)
  shot("03_Active_Transfer");shot("04_Multi_Source")
  js("document.querySelector('#liveChunks button').click()")
  check("actual chunk detail dialog",js("document.querySelector('#liveChunkDialog').open"))
  shot("09_Chunk_Map");js("document.querySelector('#liveChunkDialog button').click()")
  # Layout checks use actual data at four desktop widths, both themes.
  for width,height in [(1366,768),(1536,864),(1920,1080),(2560,1440)]:
   cmd("Emulation.setDeviceMetricsOverride",{"width":width,"height":height,"deviceScaleFactor":1,"mobile":False})
   for dark in [False,True]:
    js("document.body.classList.toggle('dark',"+str(dark).lower()+")")
    check("no horizontal overflow "+str(width)+" "+str(dark),js("document.documentElement.scrollWidth<=innerWidth"))
   if width in (1366,1920):shot("16_Responsive_1366" if width==1366 else "17_Responsive_1920")
  cmd("Emulation.setDeviceMetricsOverride",{"width":1366,"height":768,"deviceScaleFactor":1,"mobile":False})
  previous_b=t.job(id)["sources"].get(t.URL["B"],0)
  t.stop("A",True)
  t.until(lambda:t.job(id)["sources"].get(t.URL["B"],0)>previous_b,45);time.sleep(1);shot("05_Failover")
  t.stop("B",True)
  wait("LanDashboard.state()?.jobs.some(j=>j.state==='WAITING')",60);shot("06_WAITING")
  before_restart=t.job(id);t.stop("R",True);t.start("R")
  wait("LanLive.healthy && LanDashboard.state()?.jobs.some(j=>j.id==='"+id+"'&&j.state==='RECOVERY')",60)
  shot("07_RECOVERY");restored=t.job(id)
  check("actual disk recovery",restored["completedChunks"]>0)
  t.start("B");t.api("B","share",{"path":str(other)})
  t.qaction(id,"resume")
  wait("LanDashboard.state()?.jobs.some(j=>j.state==='DOWNLOADING')",40)
  t.until(lambda:t.job(id)["state"]=="COMPLETED",120)
  wait("LanDashboard.state()?.jobs.some(j=>j.state==='COMPLETED')",20)
  shot("08_COMPLETED")
  job=t.job(id);output=Path(job["output"]);check("independent SHA-256",t.digest(output)==t.digest(fixture)==id)
  check("128 verified blocks",job["completedChunks"]==128)
  check("source accounting exact",sum(job["sources"].values())==128)
  check("chunk DOM <=256",js("document.querySelectorAll('#liveChunks button').length<=256"))
  for metric in ["payload","retry","cps","tasks","response","error"]:
   js("document.querySelector('#liveMetric').value="+json.dumps(metric)+";document.querySelector('#liveMetric').dispatchEvent(new Event('change'))")
   check("real chart metric "+metric,js("document.querySelectorAll('#liveRate svg').length===1"))
  js("document.querySelector('#liveMetric').value='payload';document.querySelector('#liveMetric').dispatchEvent(new Event('change'));go(9)");time.sleep(1);shot("10_Performance")
  # Only import actual pre-existing CK05 artifact; no new benchmark claim.
  bench=t.ROOT/"CUOI_KY/CK05/ket-qua/summary.json"
  if not bench.exists():bench=next((t.ROOT/"CUOI_KY/CK05").rglob("*results*.json"),None)
  if bench and bench.exists():
   cmd("DOM.enable");doc=cmd("DOM.getDocument");node=cmd("DOM.querySelector",{"nodeId":doc["root"]["nodeId"],"selector":"#benchmarkImport"})
   cmd("DOM.setFileInputFiles",{"nodeId":node["nodeId"],"files":[str(bench)]});time.sleep(.6)
  check("actual CK05 benchmark grouped bars",js("document.querySelectorAll('#benchmarkChart rect').length===30"))
  check("benchmark retains old artifact scope",js("document.querySelector('#benchmarkContext').textContent.includes('e14e8c70822c8a3880bf2e306e02f074da24e44a3b8655b961afba29f87cbad5')"))
  js("document.querySelector('#benchmarkImport').closest('label').previousElementSibling.scrollIntoView({block:'start'});scrollBy(0,-20)");shot("11_Benchmark");js("scrollTo(0,0)")
  js("go(0);document.querySelector('#notificationsOpen').click()");shot("12_Notifications");js("document.querySelector('#notificationsClose').click()")
  js("go(7)");time.sleep(.7);shot("13_Queue")
  js("go(8)");time.sleep(.7);shot("14_History")
  js("go(0);document.querySelector('#show').click()");time.sleep(.5);shot("15_Presentation")
  expected=[e for e in errors if e.get("status")==403 and (e.get("resource","").endswith("/api/events") or e.get("resource","").endswith("/api/dashboard"))]
  unexpected=[e for e in errors if e not in expected]
  (t.OUT/"browser-diagnostics.json").write_text(json.dumps({"expectedRestartToken403":expected,"unexpected":unexpected},ensure_ascii=False,indent=2),encoding="utf-8")
  print("BROWSER DIAGNOSTICS",json.dumps(unexpected),flush=True)
  check("no unexpected browser/resource exceptions",not unexpected)
  check("presentation horizontal layout",js("document.documentElement.scrollWidth<=innerWidth"))
  check("client metadata bounded",js("LanDashboard.stats().samples<=300&&LanDashboard.stats().notifications<=100&&LanDashboard.stats().chunkDetails<=512"))
  result={"jarSha256":t.digest(t.JAR),"scope":"3 JVM / HTTP loopback on ONE Windows laptop; not physical LAN or mTLS acceptance","checks":checks,"errors":errors,"ports":t.PORTS,"metrics":metrics,"beforeRestart":before_restart,"afterRestart":restored,"completed":job,"sha256":id,"elapsedSeconds":time.time()-started}
  # Allowlist evidence excludes absolute filesystem paths, original raw event logs and tokens.
  for key in ["beforeRestart","afterRestart","completed"]:
   result[key]={k:v for k,v in result[key].items() if k in ["id","name","size","chunks","state","completedChunks","sources","recoveryCount","retryRequests","failoverAttempts","received","performance"]}
  (t.OUT/"acceptance.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
  pics=sorted(t.OUT.glob("[0-9]*.png"));canvas=Image.new("RGB",(1200,370*((len(pics)+2)//3)),"#eaf0f6");draw=ImageDraw.Draw(canvas)
  for i,p in enumerate(pics):
   im=Image.open(p);im.thumbnail((392,335));x=(i%3)*400;y=(i//3)*370;canvas.paste(im,(x,y+24));draw.text((x+5,y+4),p.stem,fill="#172940")
  canvas.save(t.OUT/"Tong_hop.png")
  print("CK06.1 PASS",len(checks),flush=True)
 # Only this script's generated fixture/profile folder; resolved guard prevents unrelated deletion.
 root=t.WORK.resolve();assert root.parent==(t.ROOT/"target").resolve() and root.name.startswith("ck062-live-")
 shutil.rmtree(root)
if __name__=="__main__":main()
