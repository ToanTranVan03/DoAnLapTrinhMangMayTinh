"""Actual CK06.2 browser / loopback validation, never writes simulated data to backend."""
import ck062_helpers as t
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
  for role in "ABCDR":t.start(role)
  profile=t.WORK/"chrome"
  chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new","--disable-gpu","--disable-background-networking","--disable-component-update","--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),t.URL["R"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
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
    m=json.loads(ws.recv(timeout=60))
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
  js("go(10)");time.sleep(.2)
  shot("01_Network_Light");js("document.body.classList.add('dark')");time.sleep(.15);shot("02_Network_Dark")
  check("network navigation integrated",js("!document.querySelector('#networkPage').hidden"))
  # Four actual JVM sources; each source-count case uses a fresh file.
  for count in range(1,5):
   peers=list("ABCD"[:count]);t.api("R","peers",{"peers":"\n".join(t.URL[r] for r in peers)})
   t.api("R","settings",{"downloadLimitKiB":"1024","scheduler":"adaptive"})
   name="CK062-"+str(count)+"-sources.bin";data=os.urandom(4*1048576)
   id=None
   for role in peers:
    f=t.WORK/role/"shared"/name;f.write_bytes(data);got=t.api(role,"share",{"path":str(f)})["id"];id=id or got;assert id==got
   t.enqueue(id);wait("!!document.querySelector('#nvSession option[value=\""+id+"\"]')")
   js("document.querySelector('#nvSession').value='"+id+"';document.querySelector('#nvSession').dispatchEvent(new Event('change'))")
   t.until(lambda:t.job(id)["state"]=="COMPLETED",30)
   check(str(count)+" sources: file hash",t.digest(t.job(id)["output"])==id)
   if count==4:shot("06_MultiSource");shot("07_Adaptive")
  # Real small, unthrottled transfer while the visualization watches, before metadata may arrive.
  js("window.__ck062OldPage=true");cmd("Page.reload")
  wait("!window.__ck062OldPage&&window.LanLive?.healthy&&!!window.LanNetwork");js("go(10)");time.sleep(.15)
  check("network page visible after fresh reload",js("document.body.dataset.page==='10'&&!document.querySelector('#networkPage').hidden"))
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"0","scheduler":"adaptive"})
  fast=t.addfile("CK062-Fast-Observer.bin",4*1048576,"fast-observer");fast_begin=time.monotonic();t.enqueue(fast)
  wait("LanNetwork.selected()==='"+fast+"'&&LanNetwork.stats().receivedEvents>0",20)
  t.until(lambda:t.job(fast)["state"]=="COMPLETED",20)
  check("unthrottled transfer auto-follow and actual body events",t.digest(t.job(fast)["output"])==fast)
  # Discovery wave is triggered only by a real backend request.
  ports=",".join(str(t.PORTS[r]) for r in "ABCD")
  js("void api('devices/refresh',{ports:"+json.dumps(ports)+"})")
  time.sleep(.15);shot("03_UDP_Discovery")
  wait("document.querySelector('#nvTimeline').textContent.includes('DISCOVERY_FINISHED')",20)
  check("UDP hooks reach real event stream",js("document.querySelector('#nvTimeline').textContent.includes('DISCOVERY_RESPONSE')"))
  # 128MiB fresh fixture, two sources, fault + disk recovery.
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"8192","scheduler":"adaptive"})
  f=t.WORK/"A/shared/CK062-Recovery-128MiB.bin"
  with f.open("wb") as out:
   for _ in range(128):out.write(os.urandom(1048576))
  other=t.WORK/"B/shared"/f.name;os.link(f,other)
  id=t.api("A","share",{"path":str(f)})["id"];assert t.api("B","share",{"path":str(other)})["id"]==id
  t.enqueue(id);wait("!!document.querySelector('#nvSession option[value=\""+id+"\"]')")
  js("document.querySelector('#nvSession').value='"+id+"';document.querySelector('#nvSession').dispatchEvent(new Event('change'))")
  wait("LanNetwork.stats().receivedEvents>0");time.sleep(.25);shot("05_Transfer")
  before=t.job(id)["sources"].get(t.URL["B"],0);t.stop("A",True)
  t.until(lambda:t.job(id)["sources"].get(t.URL["B"],0)>before,35);time.sleep(.3);shot("08_Failover")
  t.stop("B",True);t.until(lambda:t.job(id)["state"]=="WAITING",60);time.sleep(1.2);shot("09_WAITING")
  check("WAITING clears successful animation",js("LanNetwork.stats().particles===0"))
  before_stop=t.job(id);partial=before_stop["completedChunks"];t.stop("R",True)
  valid_disk=[]
  with f.open("rb") as original:
   for chunk in (t.WORK/"R/transfers"/id).glob("*.chunk"):
    index=int(chunk.stem);original.seek(index*1048576)
    if hashlib.sha256(chunk.read_bytes()).digest()==hashlib.sha256(original.read(1048576)).digest():valid_disk.append(index)
  t.start("R")
  wait("LanLive.healthy&&LanDashboard.state()?.jobs.some(j=>j.id==='"+id+"'&&j.state==='RECOVERY')",60)
  js("document.querySelector('#nvSession').value='"+id+"';document.querySelector('#nvSession').dispatchEvent(new Event('change'))")
  time.sleep(.25);shot("10_RECOVERY")
  restored=t.job(id)["completedChunks"]
  audit={"scope":"observed before stop vs independent SHA-256 of quiescent chunk files vs restored backend count","beforeStopCount":partial,"validDiskCount":len(valid_disk),"validDiskIndices":sorted(valid_disk),"restoredCount":restored}
  (t.OUT/"recovery-audit.json").write_text(json.dumps(audit,indent=2),encoding="utf8")
  print("RECOVERY AUDIT",audit,flush=True)
  check("checkpoint snapshot restored",restored==len(valid_disk) and restored>=partial and restored>0)
  partial=restored
  t.start("B");t.api("B","share",{"path":str(other)});t.api("R","resume",{"id":id})
  t.until(lambda:t.job(id)["state"]=="COMPLETED",120);time.sleep(1.5);shot("11_SHA256");shot("12_COMPLETED")
  final=t.job(id);check("128/128 actual output hash",final["completedChunks"]==128 and t.digest(final["output"])==id)
  check("source accounting remains exact",sum(final["sources"].values())==128)
  # Real data is never changed by educational controls.
  before_status=t.api("R","status");before_history=t.api("R","history?page=1&limit=10");lab_network_at=len(network)
  js("document.querySelector('#nvMode').value='lab';document.querySelector('#nvMode').dispatchEvent(new Event('change'))");time.sleep(.15)
  for i in range(12):
   js("document.querySelector('#nvLesson').value='"+str(i)+"';document.querySelector('#nvLesson').dispatchEvent(new Event('change'))")
   steps=js("LanNetwork.lessons()["+str(i)+"].steps")
   for step in range(steps-1):js("document.querySelector('#nvNext').click()")
   check("Protocol Lab "+str(i+1)+" all steps",js("LanNetwork.stats().step==="+str(steps-1)))
   js("document.querySelector('#nvPrev').click()");check("Protocol Lab "+str(i+1)+" previous works",js("LanNetwork.stats().step==="+str(steps-2)))
   if i in [1,2,3,4,5,8]:
    time.sleep(.15);shot({1:"13_TCP_Handshake",2:"14_HTTP",3:"15_TLS",4:"16_mTLS",5:"17_JPAKE",8:"18_Rarest_First"}[i])
  time.sleep(.2);shot("19_Protocol_Lab")
  after_status=t.api("R","status");after_history=t.api("R","history?page=1&limit=10")
  check("Lab leaves real counters unchanged",[(j["id"],j["completedChunks"],j["sources"]) for j in before_status["jobs"]]==[(j["id"],j["completedChunks"],j["sources"]) for j in after_status["jobs"]])
  def stable_history(h):
   return {**h,"items":[{k:v for k,v in row.items() if k!="updatedAt"} for row in h["items"]]}
  check("Lab leaves history business fields unchanged",stable_history(before_history)==stable_history(after_history))
  check("Lab emits no mutating HTTP request",not any(r.get("method")=="POST" for r in network[lab_network_at:]))
  # Controls, lifecycle, accessibility and responsive tests.
  js("document.querySelector('#nvPlay').click()");time.sleep(.2);check("Lab play active",js("LanNetwork.stats().playing"))
  js("document.querySelector('#nvPause').click()");check("Lab pause",not js("LanNetwork.stats().playing"));check("Lab pause freezes animation too",js("LanNetwork.stats().frozen&&!LanNetwork.stats().rafActive"))
  js("document.querySelector('#nvReset').click()");check("Lab reset",js("LanNetwork.stats().step===0"))
  for motion in ["normal","slow","reduced","off"]:
   settings=t.api("R","status")["settings"]
   js("document.querySelector('#nvMotion').value='"+motion+"';document.querySelector('#nvMotion').dispatchEvent(new Event('change'))")
   check("motion "+motion+" keeps limiter",t.api("R","status")["settings"]==settings)
  for width,height in [(1366,768),(1536,864),(1920,1080)]:
   cmd("Emulation.setDeviceMetricsOverride",{"width":width,"height":height,"deviceScaleFactor":1,"mobile":False})
   for dark in [True,False]:
    js("document.body.classList.toggle('dark',"+str(dark).lower()+")");check("responsive "+str(width)+str(dark),js("document.documentElement.scrollWidth<=innerWidth"))
  for _ in range(15):js("go(0);go(10)")
  js("go(0)");time.sleep(.2);check("no RAF away from page",not js("LanNetwork.stats().rafActive"))
  js("go(10);document.querySelector('#nvPresentation').click()");time.sleep(.2);shot("20_Presentation")
  cmd("Emulation.setEmulatedMedia",{"features":[{"name":"prefers-reduced-motion","value":"reduce"}]});time.sleep(.15)
  check("respects reduced motion",js("document.querySelector('#nvMotion').value==='reduced'"))
  cmd("Emulation.setEmulatedMedia",{"features":[]})
  # Preview is a real MediaRecorder of the running Canvas, clearly educational, not a slideshow.
  js("document.querySelector('#nvMotion').value='normal';document.querySelector('#nvMotion').dispatchEvent(new Event('change'));document.querySelector('#nvLesson').value='11';document.querySelector('#nvLesson').dispatchEvent(new Event('change'));document.querySelector('#nvSpeed').value='1';document.body.classList.add('dark')")
  receiver=psutil.Process(t.PROCS["R"].pid);browser_process=psutil.Process(chrome.pid)
  def browser_tree():
   members=[browser_process]+browser_process.children(recursive=True);cpu=0;rss=0
   for member in members:
    try:cpu+=sum(member.cpu_times()[:2]);rss+=member.memory_info().rss
    except psutil.NoSuchProcess:pass
   return cpu,rss,len(members)
  tree_before=browser_tree()
  receiver_cpu=sum(receiver.cpu_times()[:2]);browser_cpu=sum(browser_process.cpu_times()[:2])
  start_frames=js("LanNetwork.stats().frames");begin=time.monotonic()
  video=js("""new Promise(async(resolve,reject)=>{
   try{const canvas=document.querySelector('#nvCanvas'),stream=canvas.captureStream(30),parts=[];
    const recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp9',videoBitsPerSecond:650000});
    recorder.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};
    recorder.onstop=async()=>{stream.getTracks().forEach(t=>t.stop());const bytes=new Uint8Array(await new Blob(parts,{type:'video/webm'}).arrayBuffer());let text='';for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));resolve(btoa(text));};
    recorder.onerror=e=>reject(Error('MediaRecorder failed'));recorder.start(200);document.querySelector('#nvPlay').click();setTimeout(()=>recorder.stop(),25000);
   }catch(e){reject(e)}
  })""")
  (t.OUT/"Preview_Protocol_Lab.webm").write_bytes(base64.b64decode(video))
  duration=time.monotonic()-begin;endstats=js("LanNetwork.stats()")
  metrics.append({"mode":"educational lab actual Canvas MediaRecorder","seconds":duration,"renderFrames":endstats["frames"]-start_frames,"wallFPS":(endstats["frames"]-start_frames)/duration,"engine":endstats,"receiverRSSBytes":receiver.memory_info().rss,"receiverCPUSeconds":sum(receiver.cpu_times()[:2])-receiver_cpu,"browserMainRSSBytes":browser_process.memory_info().rss,"browserMainCPUSeconds":sum(browser_process.cpu_times()[:2])-browser_cpu,"browserTreeCPUSeconds":browser_tree()[0]-tree_before[0],"browserTreeSumRSSBytes":browser_tree()[1],"browserTreeProcessCount":browser_tree()[2]})
  # Real Chromium lifecycle freeze, not a fabricated application/SSE event.
  frames=js("LanNetwork.stats().frames");cmd("Page.setWebLifecycleState",{"state":"frozen"});time.sleep(.4);cmd("Page.setWebLifecycleState",{"state":"active"})
  check("frozen browser does not render",js("LanNetwork.stats().frames")-frames<3)
  check("bounded particle count",endstats["maxParticles"]<=48)
  expected=[e for e in errors if e.get("status")==403 and any(e.get("resource","").endswith(x) for x in ["/api/events","/api/dashboard"])]
  unexpected=[e for e in errors if e not in expected]
  (t.OUT/"browser-diagnostics.json").write_text(json.dumps({"expectedRestartToken403":expected,"unexpected":unexpected},ensure_ascii=False,indent=2),encoding="utf8")
  check("no unexpected console/resource exceptions",not unexpected)
  (t.OUT/"acceptance.json").write_text(json.dumps({"scope":"5 independent JVMs / one Windows laptop HTTP loopback, not physical LAN","jarSha256":t.digest(t.JAR),"checks":checks,"metrics":metrics,"ports":t.PORTS,"recoveryChunks":partial,"finalChunks":final["completedChunks"],"sources":final["sources"],"sha256":id},ensure_ascii=False,indent=2),encoding="utf8")
  print("CK06.2 UI PASS",len(checks),flush=True)
 root=t.WORK.resolve();assert root.parent==(t.ROOT/"target").resolve() and root.name.startswith("ck062-live-");shutil.rmtree(root)
 pics=sorted(t.OUT.glob("[0-9]*.png"));canvas=Image.new("RGB",(1200,270*((len(pics)+2)//3)),"#eaf0f6");draw=ImageDraw.Draw(canvas)
 for i,p in enumerate(pics):
  im=Image.open(p);im.thumbnail((392,238));x=i%3*400;y=i//3*270;canvas.paste(im,(x,y+25));draw.text((x+4,y+4),p.stem,fill="#172940")
 canvas.save(t.OUT/"Tong_hop.png")
if __name__=="__main__":main()
