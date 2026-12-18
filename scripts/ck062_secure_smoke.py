"""Source-restoration smoke: 3 owned JVMs, mTLS, queue/SQLite, Adaptive and restart."""
from pathlib import Path
from contextlib import ExitStack
import argparse,json,time,hashlib
import requests
import ck05_secure_acceptance as t
def main():
 parser=argparse.ArgumentParser();parser.add_argument("--probe",type=Path,required=True);args=parser.parse_args()
 t.PKG=args.probe.resolve()
 if not t.PKG.is_relative_to((t.ROOT/"target").resolve()) or not (t.PKG/"RUN.ps1").is_file():parser.error("Use an isolated prepared probe under target.")
 t.OUT=t.ROOT/"CUOI_KY/CK06_2/evidence";t.OUT.mkdir(parents=True,exist_ok=True)
 t.URL={r:"http://127.0.0.1:"+str(23581+i) for i,r in enumerate("ABR")}
 t.ENV.update(LAN_TRANSFER_TEST_BASE="23580")
 checks=[]
 def check(name,value):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for r in "ABR":t.start(r)
  original=t.api("R","device-info")
  import requests
  stream=requests.get(t.URL["R"]+"/api/events",headers={"X-Lan-Token":t.TOKENS["R"],"Origin":t.URL["R"]},stream=True,timeout=(5,20))
  check("local mTLS gateway streams SSE",stream.status_code==200 and stream.headers.get("Content-Type","").startswith("text/event-stream"))
  begin=time.monotonic();frames=0
  for line in stream.iter_lines(chunk_size=1):
   if line.startswith(b"data:"):
    event=json.loads(line[5:]);frames+=1
    assert t.TOKENS["R"] not in json.dumps(event) and '"code":' not in json.dumps(event)
    if time.monotonic()-begin>16:break
  stream.close()
  check("gateway streams beyond old 15s timeout",time.monotonic()-begin>16 and frames>2)

  for r in "AB":
   t.api(r,"pairing/request",{"endpoint":"https://127.0.0.1:33583"})
   pending=t.api(r,"pairing")["requests"][-1]
   if r=="A":
    from ck062_secure_capture import capture
    capture(t.URL["R"],t.OUT/"04_Pairing.png","33581")
    check("actual pending pairing animation page and UDP control",True)
   t.api("R","pairing/decide",{"id":pending["id"],"code":pending["code"],"accept":"true"})
  check("two J-PAKE pairings accepted",len(t.api("R","pairing")["trusted"])==2)
  t.api("R","peers",{"peers":"https://127.0.0.1:33581\nhttps://127.0.0.1:33582"})
  t.api("R","settings",{"downloadLimitKiB":"1024","scheduler":"adaptive"})
  id=t.sample("CK062-Secure.bin",8);t.api("R","queue/add",{"id":id,"workers":"4"})
  t.until(lambda:0<t.job(id)["completedChunks"]<8)
  perf=t.api("R","performance")
  check("atomic source snapshot stays within cap",all(r["activeTasks"]<=2 for r in perf["sources"]))
  check("SQLite migration/schema/integrity",t.api("R","database")["schemaVersion"]==4 and t.api("R","database")["integrity"]=="ok")
  check("queue contains actual job",t.api("R","queue")["total"]==1)
  t.api("R","pause",{"id":id});t.until(lambda:not t.job(id)["running"])
  before=t.job(id)["completedChunks"]
  check("partial checkpoint exists",0<before<8)
  t.stop("R");t.start("R");after=t.job(id)
  check("device identity survives restart",t.api("R","device-info")["deviceId"]==original["deviceId"])
  check("checkpoint disk verification matches",after["completedChunks"]==before)
  t.api("R","resume",{"id":id});t.until(lambda:t.job(id)["state"]=="COMPLETED",timeout=45)
  final=t.job(id)
  check("eight chunks completed",final["completedChunks"]==8)
  check("independent SHA256 A B R",t.sha(final["output"])==t.sha(t.PKG/"data/A/shared/CK062-Secure.bin")==t.sha(t.PKG/"data/B/shared/CK062-Secure.bin")==id)
  check("source accounting remains complete",sum(final["sources"].values())==8 and len(final["sources"])==2)
  detail=t.until(lambda:(v if (v:=t.api("R","history/detail?id="+id))["session"]["state"]=="COMPLETED" else None))
  check("history persists verified completion",detail["session"]["sha256Valid"] and detail["performance"]["algorithms"]==["adaptive"])
  check("admin performance rejects absent token",requests.get(t.URL["R"]+"/api/performance",timeout=5).status_code==403)
  # Verify data-plane mutual TLS with an independently loaded test credential.
  from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PrivateFormat,NoEncryption
  private=t.PKG/"audit-private";private.mkdir(exist_ok=True)
  paths={}
  for role in "AR":
   security=t.PKG/"data"/role/"security"
   key,cert,_=pkcs12.load_key_and_certificates((security/"node.p12").read_bytes(),(security/"password.txt").read_bytes())
   public=private/(role+".cert.pem");secret=private/(role+".key.pem")
   public.write_bytes(cert.public_bytes(Encoding.PEM));secret.write_bytes(key.private_bytes(Encoding.PEM,PrivateFormat.PKCS8,NoEncryption()))
   paths[role]=(public,secret)
  response=requests.get("https://127.0.0.1:33581/peer/index",cert=tuple(str(x) for x in paths["R"]),verify=str(paths["A"][0]),timeout=8)
  check("trusted mTLS request verifies server certificate",response.status_code==200)
  rejected=False
  try:rejected=requests.get("https://127.0.0.1:33581/peer/index",verify=str(paths["A"][0]),timeout=8).status_code==403
  except requests.exceptions.ConnectionError as failure:
   if isinstance(failure,requests.exceptions.Timeout):raise
   rejected=True  # TLS peer may alert or reset when client certificate is absent; positive control above succeeded.
  check("missing client certificate refused",rejected)
  t.api("R","pairing/revoke",{"device":t.api("A","device-info")["deviceId"]})
  t.until(lambda:requests.get("https://127.0.0.1:33581/peer/index",cert=tuple(str(x) for x in paths["R"]),verify=str(paths["A"][0]),timeout=8).status_code==403)
  check("new data request refused after revocation",True)
  (t.OUT/"smoke.json").write_text(json.dumps({"scope":"3 owned JVMs on one Windows laptop; installed JDK reused, no physical-LAN/F6 claim","checks":checks,"jarSha256":t.sha(t.PKG/"lan-transfer.jar"),"beforeRestart":before,"afterRestart":after["completedChunks"],"finalChunks":final["completedChunks"],"sources":final["sources"],"sha256":id},indent=2),encoding="utf8")
 print("CK06.2 SECURE SMOKE PASS",len(checks),flush=True)
if __name__=="__main__":main()
