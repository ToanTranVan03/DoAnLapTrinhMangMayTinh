"""Real CK04 loopback queue, SQLite, crash recovery and browser acceptance.
Only starts/stops its own child JVMs. Generated fixtures stay under target."""
from pathlib import Path
from java_tools import java_tool
from contextlib import ExitStack
import base64,hashlib,json,os,re,shutil,socket,sqlite3,subprocess,tempfile,time,threading
import requests,psutil
from PIL import Image,ImageOps,ImageDraw
from websockets.sync.client import connect
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"CUOI_KY/CK06_FINAL/evidence";OUT.mkdir(parents=True,exist_ok=True)
WORK=Path(tempfile.mkdtemp(prefix="ck06-final-live-",dir=ROOT/"target"));CHECKS=[];METRICS=[]
JAVA=java_tool().resolve()
# Oracle javapath is a launcher process, not the JVM whose RSS/CPU we measure.
if not (JAVA.parent.parent/"release").is_file():
 candidates=sorted((Path(os.environ.get("ProgramFiles","C:/Program Files"))/"Java").glob("*/bin/java.exe"),reverse=True)
 JAVA=next((p for p in candidates if (p.parent.parent/"release").is_file()),JAVA)
JAR=ROOT/"target/lan-transfer.jar"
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
  if crash:
   for child in psutil.Process(proc.pid).children(recursive=True):child.kill()
   proc.kill()
  else:api(role,"launcher/stop",{})
  proc.wait(timeout=20)
def cleanup():
 for r in list(PROCS):
  p=PROCS[r]
  if p.poll() is None:
   for child in psutil.Process(p.pid).children(recursive=True):child.kill()
   p.kill();p.wait(timeout=15)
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
