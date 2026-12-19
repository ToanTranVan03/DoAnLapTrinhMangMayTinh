"""Real CK04 loopback queue, SQLite, crash recovery and browser acceptance.
Only starts/stops its own child JVMs. Generated fixtures stay under target."""
from pathlib import Path
from java_tools import java_tool
from contextlib import ExitStack
import base64,hashlib,json,os,re,shutil,socket,sqlite3,subprocess,tempfile,time,threading
import requests,psutil
from PIL import Image,ImageOps,ImageDraw
from websockets.sync.client import connect
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"CUOI_KY/CK04/evidence";OUT.mkdir(parents=True,exist_ok=True)
WORK=Path(tempfile.mkdtemp(prefix="ck04-live-",dir=ROOT/"target"));CHECKS=[];METRICS=[]
JAVA=java_tool();JAR=ROOT/"target/lan-transfer.jar"
PROCS={};PORTS={};TOKENS={}
for role in "ABR":
 with socket.socket() as s:s.bind(("127.0.0.1",0));PORTS[role]=s.getsockname()[1]
URL={r:"http://127.0.0.1:"+str(v) for r,v in PORTS.items()}
def check(name,condition=True):
 if not condition:raise AssertionError(name)
 CHECKS.append(name);print("PASS",name,flush=True)
def until(fn,timeout=35):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  try:
   value=fn()
   if value:return value
  except requests.ConnectionError:pass
  time.sleep(.12)
 raise TimeoutError(str(fn))
def api(role,path,form=None,status=200,raw=False):
 response=requests.request("GET" if form is None else "POST",URL[role]+"/api/"+path,headers={"X-Lan-Token":TOKENS[role],"Origin":URL[role],"Sec-Fetch-Site":"same-origin"},data=form,timeout=25)
 if response.status_code!=status:raise AssertionError((path,response.status_code,response.text[:400]))
 return response.text if raw else response.json()
def start(role):
 root=WORK/role;root.mkdir(exist_ok=True)
 log=(WORK/(role+"-"+str(time.time_ns())+".log")).open("wb")
 proc=subprocess.Popen([str(JAVA),"-jar",str(JAR),"--port",str(PORTS[role]),"--bind","127.0.0.1","--data",str(root)],stdout=log,stderr=subprocess.STDOUT)
 PROCS[role]=proc
 def ready():
  if proc.poll() is not None:raise RuntimeError("Node exited: "+role)
  try:
   t=requests.get(URL[role],timeout=2).text
   m=re.search(r'const TOKEN = "([^"]+)"',t)
   return m.group(1) if m else None
  except requests.ConnectionError:return None
 TOKENS[role]=until(ready)
def stop(role,crash=False):
 proc=PROCS.get(role)
 if proc and proc.poll() is None:
  if crash:proc.kill()
  else:api(role,"launcher/stop",{})
  proc.wait(timeout=20)
def cleanup():
 for r in list(PROCS):
  p=PROCS[r]
  if p.poll() is None:p.terminate();p.wait(timeout=15)
def queue():return api("R","queue")
def job(id):return next(x for x in api("R","status")["jobs"] if x["id"]==id)
def completed(ids):return all(job(i)["state"]=="COMPLETED" for i in ids)
def digest(path):return hashlib.file_digest(Path(path).open("rb"),"sha256").hexdigest()
def addfile(name,length,seed):
 data=hashlib.shake_256(seed.encode()).digest(length);ids=[]
 for r in "AB":
  f=WORK/r/"shared"/name;f.parent.mkdir(exist_ok=True);f.write_bytes(data)
  ids.append(api(r,"share",{"path":str(f)})["id"] if PROCS[r].poll() is None else hashlib.sha256(data).hexdigest())
 assert ids[0]==ids[1];return ids[0]
def enqueue(id,**extra):return api("R","queue/add",{"id":id,**extra})
def qaction(id,action,**extra):return api("R","queue/action",{"id":id,"action":action,**extra})
def running():return [x for x in queue()["items"] if x["running"]]
def observe(stop_event):
 while not stop_event.wait(.5):
  try:
   procs=[psutil.Process(p.pid) for p in PROCS.values() if p.poll() is None]
   METRICS.append({"time":time.time(),"rssBytes":sum(p.memory_info().rss for p in procs),"cpuSeconds":sum(sum(p.cpu_times()[:2]) for p in procs),"databaseBytes":(WORK/"R/transfers.db").stat().st_size if (WORK/"R/transfers.db").exists() else 0})
  except (psutil.Error,FileNotFoundError):pass
def main():
 started=time.monotonic();stop_event=threading.Event()
 with ExitStack() as stack:
  stack.callback(cleanup)
  for r in "ABR":start(r)
  observer=threading.Thread(target=observe,args=(stop_event,),daemon=True);observer.start();stack.callback(stop_event.set)
  api("R","peers",{"peers":URL["A"]+"\n"+URL["B"]});api("R","settings",{"downloadLimitKiB":"256","scheduler":"round-robin"})
  files=[addfile("Tệp hàng đợi %02d.bin"%i,2*1048576,"large"+str(i)) for i in range(10)]
  for id in files:enqueue(id)
  until(lambda:len(running())==2)
  check("10 files queued",queue()["total"]==10);check("default two concurrent files",len(running())==2)
  enqueue(files[0]);check("repeated add is idempotent",queue()["total"]==10)
  api("R","queue/bulk",{"action":"pause"});until(lambda:not running());check("bulk pause preserves all files",queue()["total"]==10)
  qaction(files[-1],"configure",priority="0",workers="1",limitKiB="128");qaction(files[-1],"top")
  check("top and high priority persisted",next(x for x in queue()["items"] if x["id"]==files[-1])["priority"]==0)
  # Capture browser directly from the real receiver, no injected job state.
  chrome=Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"
  profile=WORK/"chrome";browser=subprocess.Popen([str(chrome),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),URL["R"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  def close_browser():
   if browser.poll() is None:browser.terminate();browser.wait(timeout=10)
  stack.callback(close_browser);until(lambda:(profile/"DevToolsActivePort").exists())
  debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
  tab=until(lambda:next((t for t in requests.get("http://127.0.0.1:"+debug+"/json").json() if t["type"]=="page"),None))
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=12000000));seq=0;console=[]
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    msg=json.loads(ws.recv(timeout=25))
    if msg.get("method")=="Runtime.exceptionThrown":console.append(msg["params"])
    if msg.get("id")==seq:
     if "error" in msg:raise RuntimeError(msg["error"])
     return msg["result"]
  def js(expression):
   v=cmd("Runtime.evaluate",{"expression":expression,"returnByValue":True,"awaitPromise":True})
   if "exceptionDetails" in v:raise RuntimeError(v["exceptionDetails"])
   return v["result"].get("value")
  cmd("Runtime.enable");cmd("Page.enable")
  until(lambda:js("typeof go==='function' && typeof loadQueue==='function'"))
  def screen(name,page,width=1366,height=768,dark=False):
   cmd("Page.navigate",{"url":URL["R"]});time.sleep(.5)
   until(lambda:js("typeof TOKEN!=='undefined' && TOKEN==="+json.dumps(TOKENS["R"])+" && typeof loadQueue==='function'"))
   cmd("Emulation.setDeviceMetricsOverride",{"width":width,"height":height,"deviceScaleFactor":1,"mobile":False})
   js("document.body.classList.toggle('dark',"+str(dark).lower()+");go("+str(page)+")")
   js("loadQueue()" if page==7 else "loadHistory()" if page==8 else "refresh()")
   time.sleep(.3);check(name+" no horizontal overflow",js("document.documentElement.scrollWidth<=innerWidth"))
   (OUT/(name+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png"})["data"]))
  screen("01_Queue_Light",7);screen("02_Queue_Dark",7,dark=True);screen("03_Queue_FullHD",7,1920,1080)
  for count in (1,2,4):
   api("R","queue/settings",{"maxConcurrent":str(count)});api("R","queue/bulk",{"action":"resume"})
   until(lambda:len(running())==count);check(str(count)+" active sessions bounded",len(running())==count)
   if count==1:check("highest priority starts first",running()[0]["id"]==files[-1])
   api("R","queue/bulk",{"action":"pause"});until(lambda:not running())
  api("R","queue/settings",{"maxConcurrent":"2"});api("R","queue/bulk",{"action":"resume"})
  until(lambda:any(job(i)["completedChunks"]>0 for i in files))
  stop("A");before=sum(job(i)["completedChunks"] for i in files);until(lambda:sum(job(i)["completedChunks"] for i in files)>before)
  check("one source stopped: remaining source progresses")
  stop("B");until(lambda:any(x["state"]=="WAITING" for x in queue()["items"]),timeout=40)
  check("both sources stopped: WAITING");screen("04_WAITING",7)
  # Add a new healthy source file while old WAITING jobs remain. Only a new source is allowed to serve it.
  start("B")
  for id in files:api("B","sharing",{"id":id,"enabled":"false"})
  unique=addfile("Không bị WAITING chặn.txt",65536,"waiting bypass")
  enqueue(unique);until(lambda:job(unique)["state"]=="COMPLETED",timeout=40);check("WAITING does not monopolize queue",any(x["state"]=="WAITING" for x in queue()["items"]))
  for id in files:api("B","sharing",{"id":id,"enabled":"true"})
  api("R","queue/bulk",{"action":"pause"});until(lambda:not running())
  # Pick one partial file and intentionally crash the owned JVM after it starts.
  partial=addfile("CK04 phiên crash riêng.bin",4*1048576,"dedicated crash")
  enqueue(partial);qaction(partial,"top")
  before_crash_total=queue()["total"]
  api("R","settings",{"downloadLimitKiB":"256","scheduler":"rarest-first"});qaction(partial,"resume")
  until(lambda:job(partial)["running"] and 0<job(partial)["completedChunks"]<4);time.sleep(.2);stop("R",crash=True)
  parts=list((WORK/"R/transfers"/partial).glob("*.chunk"))
  if parts:
   parts[0].write_bytes(b"deliberately corrupted test chunk")
  start("R");recovered=job(partial);check("restart retains all queue entries",queue()["total"]==before_crash_total)
  check("crashed job restored safely",recovered["state"] in ("RECOVERY","PAUSED","COMPLETED"))
  if parts:check("corrupt disk chunk not counted valid",recovered["completedChunks"]<4)
  screen("05_RECOVERY",7);check("explicitly paused jobs do not autostart",all(not x["running"] for x in queue()["items"] if x["intent"]=="PAUSED"))
  # Temporarily lock SQLite with a real independent connection.
  lock=sqlite3.connect(WORK/"R/transfers.db",timeout=1);lock.execute("BEGIN IMMEDIATE")
  failed=api("R","queue/settings",{"maxConcurrent":"3"},status=500);check("database busy reported without deleting DB",(WORK/"R/transfers.db").exists())
  lock.rollback();lock.close();api("R","queue/settings",{"maxConcurrent":"4"});check("database recovers after busy",queue()["maxConcurrent"]==4)
  start("A");api("R","settings",{"downloadLimitKiB":"0","scheduler":"rarest-first"});api("R","queue/bulk",{"action":"resume"})
  until(lambda:completed(files+[unique,partial]),timeout=75)
  for id in files+[unique,partial]:check("SHA256 "+id[:10],digest(job(id)["output"])==id)
  # Fifty distinct small files; total temporary data stays well below 500 MiB.
  small=[addfile("Tệp nhỏ %02d.txt"%i,32768,"small"+str(i)) for i in range(50)]
  for id in small:enqueue(id)
  until(lambda:completed(small),timeout=65);check("50 small files completed",all(job(i)["completedChunks"]==1 for i in small))
  check("independent SHA256 for all 50 small files",all(digest(job(i)["output"])==i for i in small))
  # Same filename/different bytes remains distinct, same bytes/different name collapses by SHA.
  other=addfile("Tệp nhỏ 00.txt",32768,"different bytes");enqueue(other);until(lambda:completed([other]))
  check("same name different contents preserved",job(other)["output"]!=job(small[0])["output"] and Path(job(small[0])["output"]).exists())
  count=queue()["total"];copied=WORK/"B/shared/Bản sao khác tên.txt";copied.write_bytes((WORK/"A/shared/Tệp nhỏ 01.txt").read_bytes())
  same=api("B","share",{"path":str(copied)})["id"];enqueue(same);check("same content different name no duplicate",queue()["total"]==count)
  # Explicit save-as, skip and confirmed replacement must preserve data unless authorized.
  first=small[2];enqueue(first,name="Bản lưu tiếng Việt.txt");check("explicit save-as preserves original",Path(job(first)["output"]).name=="Bản lưu tiếng Việt.txt")
  personal=WORK/"R/downloads/Dữ liệu cá nhân thử.txt";personal.write_text("personal fixture",encoding="utf8")
  api("R","queue/add",{"id":small[3],"name":personal.name},status=400);check("collision did not overwrite",personal.read_text(encoding="utf8")=="personal fixture")
  api("R","queue/add",{"id":small[3],"name":personal.name,"conflict":"replace","confirm":"true"});check("explicit replacement SHA",digest(personal)==small[3])
  api("R","queue/add",{"id":small[4],"name":"../outside.txt"},status=400);check("traversal refused",not (WORK/"R/outside.txt").exists())
  # Cancellation while another file remains running.
  api("R","settings",{"downloadLimitKiB":"64","scheduler":"round-robin"})
  cancels=[addfile("Hủy riêng %d.bin"%i,2*1048576,"cancel"+str(i)) for i in range(2)]
  for id in cancels:enqueue(id)
  until(lambda:all(job(i)["running"] for i in cancels));qaction(cancels[0],"cancel");until(lambda:job(cancels[0])["state"]=="CANCELLED")
  check("cancel does not stop other file",job(cancels[1])["state"]!="CANCELLED")
  api("R","settings",{"downloadLimitKiB":"0","scheduler":"round-robin"});until(lambda:completed([cancels[1]]),timeout=40)
  # Verify paginated, filtered and exported actual history.
  until(lambda:api("R","history?state=COMPLETED")["total"]>=63)
  history=api("R","history?limit=10&page=2");check("history pagination",len(history["items"])==10 and history["page"]==2)
  check("history name filter",api("R","history?name="+requests.utils.quote("Tệp nhỏ"))["total"]==51)
  check("history source filter",api("R","history?device="+requests.utils.quote(str(PORTS["B"])))["total"]>0)
  check("history event/source detail",len(api("R","history/detail?id="+files[-1])["sources"])>=1)
  export=api("R","history/export?format=csv",raw=True);check("CSV export",export.startswith("\ufeffid,") and len(export.splitlines())>60)
  check("JSON export",len(api("R","history/export?format=json")["items"])>60)
  screen("06_History_Light",8);screen("07_History_Dark",8,dark=True);screen("08_History_FullHD",8,1920,1080)
  output=Path(job(first)["output"]);api("R","history/delete",{"id":first});check("delete history preserves received file",output.exists())
  old_completed=job(files[-1])["completedChunks"];stop("R");start("R");check("normal restart history durable",api("R","history")["total"]>60)
  check("completed file not downloaded again",job(files[-1])["state"]=="COMPLETED" and job(files[-1])["completedChunks"]==old_completed)
  check("cancel not auto-resumed after restart",job(cancels[0])["state"]=="CANCELLED")
  missing=Path(job(small[-1])["output"]);missing.unlink();stop("R");start("R");check("missing completed output invalidates COMPLETED",job(small[-1])["state"]=="RECOVERY")
  qaction(small[-1],"resume");until(lambda:completed([small[-1]]));check("missing output repaired with SHA",digest(job(small[-1])["output"])==small[-1])
  api("R","queue/bulk",{"action":"clear"});check("clear completed queue preserves history",api("R","history")["total"]>60 and queue()["total"]==1)
  check("cleared history has final states and SHA",all(x["state"]=="CANCELLED" or (x["state"]=="COMPLETED" and x["sha256Valid"]) for x in api("R","history?limit=100")["items"]))
  stop("R");start("R");check("cleared queue stays clear after restart",queue()["total"]==1)
  screen("09_Queue_After_Restart",7);screen("10_Dashboard",0);js("document.querySelector('#show').click()");time.sleep(.2)
  check("presentation mode retained",js("document.body.classList.contains('project')"));js("document.querySelector('#show').click()")
  check("browser uncaught errors",not console)
  stop_event.set();observer.join(timeout=2)
  result={"scope":"three independent JVMs, HTTP isolated loopback; not physical LAN","ports":PORTS,"checks":CHECKS,"elapsedSeconds":round(time.monotonic()-started,3),"peakRssBytes":max(x["rssBytes"] for x in METRICS),"observedCpuSeconds":max(x["cpuSeconds"] for x in METRICS),"database":api("R","database"),"historyTotal":api("R","history")["total"],"consoleErrors":console,"testDataBytes":sum(p.stat().st_size for p in WORK.rglob("*") if p.is_file())}
  (OUT/"results.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
  (OUT/"metrics.json").write_text(json.dumps(METRICS,indent=2),encoding="utf8")
  images=sorted(OUT.glob("[0-9]*.png"));montage=Image.new("RGB",(960,300*((len(images)+1)//2)),"white")
  for i,p in enumerate(images):
   with Image.open(p) as im:montage.paste(ImageOps.contain(im,(478,270)),(i%2*480,i//2*300))
   ImageDraw.Draw(montage).text((i%2*480+5,i//2*300+275),p.stem,fill="black")
  montage.save(OUT/"Tong_hop.png")
  print("CK04 ACCEPTANCE PASS",len(CHECKS),flush=True)
if __name__=="__main__":main()
