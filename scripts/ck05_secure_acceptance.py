"""CK04 live revocation during concurrent mTLS transfers and missing-block recovery.
Requires the isolated runtime probe created from the existing CK03.2 ZIP; creates no ZIP."""
from pathlib import Path
import os,json,re,hashlib,time,subprocess,sqlite3
from contextlib import ExitStack
import requests
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PrivateFormat,NoEncryption
ROOT=Path(__file__).resolve().parents[1];PKG=Path(os.environ.get("LAN_TRANSFER_CK05_PROBE",ROOT/"target/ck05-runtime-probe/LAN_TRANSFER_PRO_NHOM_6_CK03_2_PORTABLE"))
OUT=ROOT/"CUOI_KY/CK05/evidence";URL={r:"http://127.0.0.1:"+str(23081+i) for i,r in enumerate("ABR")};TOKENS={};PROCS={};CHECKS=[]
ENV=dict(os.environ,LAN_TRANSFER_TEST_BASE="23080",LAN_TRANSFER_TEST_NOPAUSE="1",LAN_TRANSFER_NO_BROWSER="1")
def check(name,condition=True):
 if not condition:raise AssertionError(name)
 CHECKS.append(name);print("PASS",name,flush=True)
def until(f,timeout=40):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  try:
   v=f()
   if v:return v
  except requests.ConnectionError:pass
  time.sleep(.15)
 raise TimeoutError(str(f))
def command(action,role=None):
 args=["powershell","-NoProfile","-ExecutionPolicy","Bypass","-File",str(PKG/"RUN.ps1"),"-Action",action]
 return args+(["-Role",role] if role else [])
def api(r,path,data=None):
 res=requests.request("GET" if data is None else "POST",URL[r]+"/api/"+path,headers={"X-Lan-Token":TOKENS[r],"Origin":URL[r]},data=data,timeout=25)
 res.raise_for_status();return res.json()
def start(r):
 log=(ROOT/("target/ck05-secure-live-"+r+".log")).open("ab")
 PROCS[r]=subprocess.Popen(command("start",r),env=ENV,stdout=log,stderr=subprocess.STDOUT)
 def ready():
  if PROCS[r].poll() is not None:raise RuntimeError("Supervisor exited "+r)
  try:
   m=re.search(r'const TOKEN = "([^"]+)"',requests.get(URL[r],timeout=2).text);return m.group(1) if m else None
  except requests.ConnectionError:return None
 TOKENS[r]=until(ready)
def stop(r):
 subprocess.run(command("stop",r),env=ENV,check=True,stdout=subprocess.DEVNULL);PROCS[r].wait(timeout=20)
def cleanup():
 subprocess.run(command("stop-all"),env=ENV,timeout=45,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def job(id):return next(j for j in api("R","status")["jobs"] if j["id"]==id)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def sample(name,mib):
 body=os.urandom(mib*1048576);ids=[]
 for r in "AB":
  f=PKG/"data"/r/"shared"/name;f.write_bytes(body);ids.append(api(r,"share",{"path":str(f)})["id"])
 assert ids[0]==ids[1];return ids[0]
def credentials(r):
 security=PKG/"data"/r/"security";password=(security/"password.txt").read_bytes().strip()
 key,cert,_=pkcs12.load_key_and_certificates((security/"node.p12").read_bytes(),password)
 public=ROOT/("target/ck05-"+r+"-public.pem");private=ROOT/("target/ck05-"+r+"-private.pem")
 public.write_bytes(cert.public_bytes(Encoding.PEM));private.write_bytes(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()))
 return public,private
def main():
 if not (PKG/"RUN.ps1").is_file() or not PKG.resolve().is_relative_to((ROOT/"target").resolve()):raise RuntimeError("Use an isolated runtime probe under project/target; never point to the official package")
 with ExitStack() as stack:
  stack.callback(cleanup)
  for r in "ABR":start(r)
  a_id=api("A","device-info")["deviceId"]
  if a_id not in api("R","pairing")["trusted"]:
   api("A","pairing/request",{"endpoint":"https://127.0.0.1:33083"})
   pending=api("A","pairing")["requests"][-1]
   api("R","pairing/decide",{"id":pending["id"],"code":pending["code"],"accept":"true"})
  api("R","peers",{"peers":"https://127.0.0.1:33081\nhttps://127.0.0.1:33082"});api("R","settings",{"downloadLimitKiB":"512","scheduler":"round-robin"})
  ids=[sample("CK04 Bảo mật %d.bin"%i,4) for i in range(2)]
  for id in ids:api("R","queue/add",{"id":id})
  until(lambda:all(job(i)["running"] for i in ids));until(lambda:sum(job(i)["completedChunks"] for i in ids)>0)
  check("two files concurrently over mTLS",all(job(i)["state"]=="DOWNLOADING" for i in ids))
  a=api("A","device-info")["deviceId"];api("R","pairing/revoke",{"device":a})
  certR,keyR=credentials("R");certA,_=credentials("A")
  denied=requests.get("https://127.0.0.1:33081/peer/index",cert=(str(certR),str(keyR)),verify=str(certA),timeout=8)
  check("revoked peer returns 403 during active transfers",denied.status_code==403)
  api("R","settings",{"downloadLimitKiB":"0","scheduler":"round-robin"})
  until(lambda:all(job(i)["state"]=="COMPLETED" for i in ids),timeout=50)
  check("remaining trusted source completes both files",all(sha(job(i)["output"])==i for i in ids))
  check("surviving source has actual contributions",all(job(i)["sources"].get("https://127.0.0.1:33082",0)>0 for i in ids))
  # Independent missing block case, distinct from corruption and missing final output.
  id=sample("CK04 Thiếu khối sau restart.bin",6)
  api("R","settings",{"downloadLimitKiB":"512","scheduler":"rarest-first"});api("R","queue/add",{"id":id})
  until(lambda:0<job(id)["completedChunks"]<6)
  api("R","pause",{"id":id});until(lambda:not job(id)["running"]);before=job(id)["completedChunks"]
  stop("R");parts=sorted((PKG/"data/R/transfers"/id).glob("*.chunk"));assert parts
  parts[0].unlink();start("R");after=job(id)
  check("missing chunk reduces verified disk count",after["completedChunks"]==before-1)
  check("explicit pause still requires resume",after["state"]=="PAUSED" and not after["running"])
  api("R","settings",{"downloadLimitKiB":"0","scheduler":"rarest-first"});api("R","resume",{"id":id})
  until(lambda:job(id)["state"]=="COMPLETED",timeout=40);check("missing chunk downloaded again with SHA256",sha(job(id)["output"])==id)
  with sqlite3.connect(PKG/"data/R/transfers.db") as c:version=c.execute("select sqlite_version()").fetchone()[0];integrity=c.execute("pragma integrity_check").fetchone()[0]
  check("runtime JDBC database integrity",integrity=="ok")
  (OUT/"secure-active-results.json").write_text(json.dumps({"scope":"three JVMs, bundled Windows runtime, loopback mTLS; not physical LAN","checks":CHECKS,"buildSha256":sha(PKG/"lan-transfer.jar"),"inspectorSqliteVersion":version,"jdbcDatabase":api("R","database"),"missingBlock":{"before":before,"after":after["completedChunks"],"sha256":id},"files":[{"id":i,"sources":job(i)["sources"]} for i in ids]},ensure_ascii=False,indent=2),encoding="utf8")
  print("CK04 SECURE ACTIVE PASS",len(CHECKS),flush=True)
if __name__=="__main__":main()
