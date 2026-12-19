"""Reproducible HTTP payload benchmark: real Java receiver, controlled loopback source emulators.
No firewall changes. Fresh data/checkpoints and fresh receiver JVM per run. No physical-LAN claim."""
from pathlib import Path
from java_tools import java_tool
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
import argparse,base64,csv,hashlib,json,math,os,random,re,shutil,socket,statistics,subprocess,threading,time,traceback
import requests,psutil
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"CUOI_KY/CK07_2/evidence/benchmark";OUT.mkdir(parents=True,exist_ok=True)
JAVA=java_tool("jlink").with_name("java.exe");JAR=ROOT/"target/lan-transfer.jar";CHUNK=1048576;SEED=20261218
BASE=hashlib.shake_256(b"LAN Transfer Pro CK05 benchmark 20261218").digest(8*CHUNK)
FILES={hashlib.sha256(BASE).hexdigest():("CK05-Benchmark.bin",BASE)}
MULTI={hashlib.sha256(BASE[i*2*CHUNK:(i+1)*2*CHUNK]+bytes([i])).hexdigest():("CK05-Nhieu-tep-%d.bin"%i,BASE[i*2*CHUNK:(i+1)*2*CHUNK]+bytes([i])) for i in range(4)}
def manifest(id,name,data):
 return ("LANFILE/1\n"+id+"\n"+base64.b64encode(name.encode()).decode()+"\n"+str(len(data))+"\n1048576\n"+"\n".join(hashlib.sha256(data[i:i+CHUNK]).hexdigest() for i in range(0,len(data),CHUNK))+"\n").encode()
class Source:
 def __init__(self,index):
  self.index=index;self.lock=threading.Lock();owner=self
  class Handler(BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_GET(self):
    try:owner.get(self)
    except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
  self.server=ThreadingHTTPServer(("127.0.0.1",0),Handler);self.server.daemon_threads=True
  self.url="http://127.0.0.1:"+str(self.server.server_port)
  threading.Thread(target=self.server.serve_forever,daemon=True).start()
 def setup(self,scenario,files,clock):
  self.scenario=scenario;self.files=files;self.clock=clock;self.requests=0;self.faults=0;self.active=0;self.peak=0;self.valid=0;self.sent=0;self.firstFailure=None;self.firstRecovery=None
 def send(self,h,code,data=b""):
  h.send_response(code);h.send_header("Content-Length",str(len(data)));h.end_headers()
  if data:h.wfile.write(data)
 def get(self,h):
  u=urlparse(h.path);q=parse_qs(u.query);id=q.get("id",[""])[0]
  if u.path=="/peer/index":return self.send(h,200,"\n".join(self.files).encode())
  if u.path=="/peer/catalog":return self.send(h,200,b"[]")
  if id not in self.files:return self.send(h,404)
  name,data=self.files[id];total=(len(data)+CHUNK-1)//CHUNK;holders=set(range(total))
  if self.scenario=="B06":holders=set(range(total-1)) if self.index==0 else set(range(total//2,total))
  if u.path=="/peer/manifest":return self.send(h,200,manifest(id,name,data))
  if u.path=="/peer/availability":
   bits=sum(1<<i for i in holders);raw=bits.to_bytes((bits.bit_length()+7)//8,"little")
   return self.send(h,200,("LANFILE-AVAIL/1\n"+id+"\n"+str(total)+"\n"+base64.b64encode(raw).decode()+"\n").encode())
  if u.path!="/peer/chunk":return self.send(h,404)
  index=int(q.get("index",["-1"])[0])
  with self.lock:
   self.requests+=1;request=self.requests
   if self.clock[0] is None:self.clock[0]=time.monotonic()
   t=time.monotonic()-self.clock[0]
   fault=(self.scenario=="B04" and self.index==0 and request>1) or (self.scenario=="B05" and self.index==0 and request>1 and t<1.2) or (self.scenario=="B10" and (t<.7 or self.index!=0))
   if fault:
    self.faults+=1
    if self.firstFailure is None:self.firstFailure=t
  if fault:return self.send(h,503)
  if index not in holders:return self.send(h,404)
  delay=.025;rate=32*CHUNK
  if self.scenario=="B02" and self.index==1:delay=.10;rate=3*CHUNK
  if self.scenario=="B03" and self.index==1:delay=.30
  if self.scenario=="B05" and self.index==1:rate=CHUNK//2
  if self.scenario=="B07":delay=[.01,.08,.18][self.index];rate=[32*CHUNK,6*CHUNK,2*CHUNK][self.index]
  block=data[index*CHUNK:(index+1)*CHUNK]
  with self.lock:self.active+=1;self.peak=max(self.peak,self.active)
  try:
   time.sleep(delay);h.send_response(200);h.send_header("Content-Length",str(len(block)));h.end_headers()
   for i in range(0,len(block),16384):
    piece=block[i:i+16384];h.wfile.write(piece);h.wfile.flush()
    with self.lock:self.sent+=len(piece)
    time.sleep(len(piece)/rate)
   with self.lock:
    self.valid+=1
    if self.firstFailure is not None and t>=self.firstFailure and self.firstRecovery is None:self.firstRecovery=time.monotonic()-self.clock[0]
  finally:
   with self.lock:self.active-=1
 def close(self):self.server.shutdown();self.server.server_close()
def _run_case(sources,scenario,algorithm,iteration,warm=False):
 assert shutil.disk_usage(ROOT).free>8*2**30,"Disk guard"
 data=FILES if scenario!="B08" else MULTI
 selected=sources if scenario=="B07" else sources[:2];clock=[None]
 for s in selected:s.setup(scenario,data,clock)
 directory=ROOT/"target/ck072-benchmark-current";assert directory.resolve().parent==(ROOT/"target").resolve() and not directory.is_symlink() and not directory.is_junction()
 if directory.exists():raise RuntimeError("Unexpected existing sandbox; preserve for review")
 directory.mkdir()
 with socket.socket() as sock:sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
 url="http://127.0.0.1:"+str(port);log=(directory/"receiver.log").open("wb")
 proc=subprocess.Popen([str(JAVA),"-jar",str(JAR),"--bind","127.0.0.1","--port",str(port),"--data",str(directory/"R")],stdout=log,stderr=subprocess.STDOUT)
 token=None;row={"scenario":scenario,"algorithm":algorithm,"iteration":iteration,"warmup":warm,"seed":SEED,"scope":"loopback source emulators + real Java receiver; isolated HTTP, no TLS","authentication":"same isolated HTTP policy for every algorithm","payloadBytes":sum(len(x[1]) for x in data.values()),"workersPerFile":4,"maxFiles":4 if scenario=="B08" else 2,"limitKiB":2048 if scenario=="B09" else 0,"success":False,"jarSha256":hashlib.sha256(JAR.read_bytes()).hexdigest(),"sourceCap":2,"sourceCapPerFileWhenMultiple":1}
 try:
  end=time.monotonic()+20
  while time.monotonic()<end:
   if proc.poll() is not None:raise RuntimeError("receiver exited before ready")
   try:
    response=requests.get(url,timeout=1);m=re.search(r'const TOKEN = "([^"]+)"',response.text)
    if m:token=m.group(1);break
   except requests.ConnectionError:pass
   time.sleep(.05)
  if not token:raise TimeoutError("ready")
  session=requests.Session();session.headers.update({"X-Lan-Token":token,"Origin":url})
  def api(path,form=None):
   r=session.get(url+"/api/"+path,timeout=20) if form is None else session.post(url+"/api/"+path,data=form,timeout=20);r.raise_for_status();return r.json()
  api("peers",{"peers":"\n".join(s.url for s in selected)});api("settings",{"scheduler":algorithm,"downloadLimitKiB":row["limitKiB"]})
  api("queue/settings",{"maxConcurrent":row["maxFiles"]})
  timer=time.monotonic();peak=0;sourcePeak=0;metrics=[];p=psutil.Process(proc.pid)
  for id in data:api("queue/add",{"id":id,"workers":"4"})
  jobs=[];deadline=time.monotonic()+35
  while time.monotonic()<deadline:
   live=api("performance");jobs=live["jobs"];peak=max(peak,p.memory_info().rss)
   sourceActive={source["peer"]:source["activeTasks"] for source in live["sources"]}
   sourcePeak=max(sourcePeak,max(sourceActive.values(),default=0))
   metrics.append({"sourceActiveTasks":sourceActive,"t":round(time.monotonic()-timer,3),"received":sum(j["received"] for j in jobs),"throughput":sum(j["performance"]["throughput"] for j in jobs),"goodput":sum(j["performance"]["goodput"] for j in jobs)})
   if all(j["state"]=="COMPLETED" for j in jobs) and len(jobs)==len(data):break
   if any(j["state"]=="FAILED" for j in jobs):raise AssertionError("FAILED: "+str([(j["name"],j["message"]) for j in jobs]))
   time.sleep(.06)
  elapsed=time.monotonic()-timer;hashes=[]
  for j in jobs:
   file=Path(j["output"])
   with file.open("rb") as f:actual=hashlib.file_digest(f,"sha256").hexdigest()
   hashes.append({"id":j["id"],"actual":actual,"match":actual==j["id"]})
  success=len(hashes)==len(data) and all(x["match"] for x in hashes) and all(j["state"]=="COMPLETED" for j in jobs)
  net=sum(j["performance"]["processNetworkBytes"] for j in jobs);good=sum(j["performance"]["processGoodBytes"] for j in jobs);retry=sum(j["performance"]["retryBytes"] for j in jobs)
  row.update({"success":success,"seconds":elapsed,"throughputBytesPerSecond":net/elapsed,"goodputBytesPerSecond":good/elapsed,"networkBytes":net,"goodBytes":good,"retryBytes":retry,"recoveredBytes":0,"validChunks":sum(j["completedChunks"] for j in jobs),"retryRequests":sum(j["retryRequests"] for j in jobs),"failoverAttempts":sum(j["failoverAttempts"] for j in jobs),"observedMaxSourceActiveTasks":sourcePeak,"cpuSecondsReceiver":sum(p.cpu_times()[:2]),"peakRssReceiver":peak,"diskBytes":sum(f.stat().st_size for f in directory.rglob("*") if f.is_file()),"hashes":hashes,"sourceValidChunks":{s.url:sum(j.get("sources",{}).get(s.url,0) for j in jobs) for s in selected},"sources":[{"endpoint":s.url,"requests":s.requests,"injectedFaults":s.faults,"maxActiveHandlerSections":s.peak,"completedBodies":s.valid,"sentBodyBytes":s.sent,"recoverySeconds":None if s.firstRecovery is None else s.firstRecovery-s.firstFailure} for s in selected],"metricSamples":metrics,"blockPolicy":"index order" if scenario!="B06" or algorithm!="rarest-first" else "actual rarest-first; heterogeneous bitmaps","pipeline":"completion-driven" if algorithm=="adaptive" else "legacy bounded batches"})
  row["errorRate"]=sum(x["failedRequests"] for j in jobs for x in j["performance"]["sources"])/max(1,sum(x["assigned"] for j in jobs for x in j["performance"]["sources"]))
  if sourcePeak>2:raise AssertionError("receiver source cap exceeded")
  if not success:row["error"]="output incomplete/hash mismatch"
 except Exception as error:
  row["success"]=False
  row["error"]=str(error);row["traceback"]=traceback.format_exc(limit=3)
 finally:
  if proc.poll() is None:
   try:requests.post(url+"/api/launcher/stop",headers={"X-Lan-Token":token or "","Origin":url},data={},timeout=5);proc.wait(timeout=15)
   except Exception:proc.terminate();proc.wait(timeout=15)
  log.close()
  # Never retain a token in public evidence; receiver log has no token but keep failures only.
  if not row["success"] and (directory/"receiver.log").exists():shutil.copy2(directory/"receiver.log",OUT/("failure-"+scenario+"-"+algorithm+"-"+str(iteration)+".log"))
  shutil.rmtree(directory)
 return row
MAPPING={'B01':'B01','B02':'B02','B03':'B03','B04':'B06','B05':'B04','B06':'B05','B07':'B08'}
def run_case(sources,scenario,algorithm,iteration,warm=False):
 row=_run_case(sources,MAPPING[scenario],algorithm,iteration,warm);row['scenario']=scenario;row['emulatorScenario']=MAPPING[scenario];row['sourceModel']='controlled Python HTTP emulators;503 models unavailability,not physical JVM termination';return row

def main():
 parser=argparse.ArgumentParser();parser.add_argument("--repeats",type=int,default=5);parser.add_argument("--scenarios",default=",".join("B%02d"%i for i in range(1,8)));options=parser.parse_args()
 sources=[Source(i) for i in range(3)];rows=[];algorithms=["round-robin","rarest-first","adaptive"];scenarios=options.scenarios.split(",");rng=random.Random(SEED)
 try:
  for a in algorithms:
   row=run_case(sources,"B01",a,0,True);rows.append(row);print("WARM",a,row["success"],flush=True)
  plan=[(b,a,i) for i in range(1,options.repeats+1) for b in scenarios for a in algorithms];rng.shuffle(plan)
  with (OUT/"runs.jsonl").open("w",encoding="utf8") as stream:
   for n,(b,a,i) in enumerate(plan,1):
    row=run_case(sources,b,a,i);rows.append(row);stream.write(json.dumps(row,ensure_ascii=False)+"\n");stream.flush()
    print(n,"/",len(plan),b,a,i,"PASS" if row["success"] else "FAIL",round(row.get("seconds",0),3),flush=True)
 finally:
  for s in sources:s.close()
 summary=[]
 for b in scenarios:
  for a in algorithms:
   selected=[r for r in rows if not r["warmup"] and r["scenario"]==b and r["algorithm"]==a];success=[r for r in selected if r["success"]];times=[r["seconds"] for r in success]
   summary.append({"scenario":b,"algorithm":a,"runs":len(selected),"success":len(success),"failed":len(selected)-len(success),"meanSeconds":statistics.mean(times) if times else None,"medianSeconds":statistics.median(times) if times else None,"minSeconds":min(times) if times else None,"maxSeconds":max(times) if times else None,"stddevSeconds":statistics.stdev(times) if len(times)>1 else None,"meanGoodput":statistics.mean([r["goodputBytesPerSecond"] for r in success]) if success else None})
 result={"config":{"sourceConcurrencyDefinition":"atomic node-wide snapshot activeTasks are client leases (cap2); emulator handler count includes final pacing sleep and connection turnover, not client active leases","sourceRecoveryDefinition":"first injected fault to first fully written successful body on source emulator; not receiver checkpoint latency","chunkBytes":CHUNK,"basePayloadBytes":len(BASE),"sourceDelaysSeconds":{"B01":[.025,.025],"B02":[.025,.10],"B03":[.025,.30],"B07":[.01,.08,.18]},"sourceRatesMiB":{"normal":32,"B02":[32,3],"B05":[32,.5],"B07":[32,6,2]},"faults":{"B04":"A returns503 after its first request for the remaining transfer","B05":"A serves first chunk, then 503 until 1.2 seconds","B10":"all chunks 503 for first 0.7s, then only A returns"},"B06":"A has all but last; B has latter half","B08":"four distinct files, maxConcurrent=4","B09":"global 2048 KiB/s","B01_B05_B07_B10":"fixed index-order chunk policy; rarest differs only with heterogeneous bitmap in B06"},"scope":"one laptop: controlled Python source emulators + independent Java receiver JVM per run; isolated HTTP, not physical LAN or secure-mode throughput","seed":SEED,"jarSha256":hashlib.sha256(JAR.read_bytes()).hexdigest(),"fixtureSha256":list(FILES),"warmup":"three separate B01 runs warm OS/fixture paths, not persistent JVM JIT","rows":rows,"summary":summary}
 (OUT/"results.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
 (OUT/"summary.json").write_text(json.dumps({k:result[k] for k in ["scope","seed","jarSha256","fixtureSha256","warmup","summary"]},ensure_ascii=False,indent=2),encoding="utf8")
 with (OUT/"summary.csv").open("w",newline="",encoding="utf-8-sig") as f:w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
 print("BENCHMARK FINISHED",sum(r["success"] for r in rows if not r["warmup"]),"/",len(plan),flush=True)
 return 0 if all(r["success"] for r in rows) and len(rows)==len(plan)+3 else 1
if __name__=="__main__":
 code=main();p=OUT/'results.json';result=json.loads(p.read_text());result['CK072ScenarioMapping']=MAPPING;result['scenarioDescriptions']={'B01':'equal sources','B02':'fast/slow','B03':'different latency','B04':'different availability bitmaps','B05':'A returns503 after first request','B06':'A returns503 temporarily then recovers','B07':'four concurrent files'};p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');raise SystemExit(code)
