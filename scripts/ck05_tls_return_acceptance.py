import ck05_secure_acceptance as t
import psutil,time,json
from contextlib import ExitStack
def main():
 if not (t.PKG/"RUN.ps1").is_file() or not t.PKG.resolve().is_relative_to((t.ROOT/"target").resolve()):raise RuntimeError("Set LAN_TRANSFER_CK05_PROBE to an isolated probe under target")
 checks=[]
 def check(name,value):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for r in "ABR":t.start(r)
  # Re-pair explicitly if the preceding revocation test removed A.
  a=t.api("A","device-info")["deviceId"]
  if a not in t.api("R","pairing")["trusted"]:
   t.api("A","pairing/request",{"endpoint":"https://127.0.0.1:33083"})
   pending=t.api("A","pairing")["requests"][-1]
   t.api("R","pairing/decide",{"id":pending["id"],"code":pending["code"],"accept":"true"})
  t.api("R","peers",{"peers":"https://127.0.0.1:33081"})
  t.api("R","settings",{"downloadLimitKiB":"512","scheduler":"adaptive"})
  id=t.sample("CK05 TLS nguon tro lai.bin",8);t.api("R","queue/add",{"id":id})
  t.until(lambda:t.job(id)["performance"]["processNetworkBytes"]>16384)
  children=psutil.Process(t.PROCS["A"].pid).children(recursive=True)
  nodes=[p for p in children if "lan-transfer.jar" in p.cmdline() and "data/A" in p.cmdline()]
  check("identified only owned source A JVM",len(nodes)==1)
  nodes[0].kill();nodes[0].wait(timeout=15);t.PROCS["A"].wait(timeout=20)
  t.until(lambda:t.job(id)["state"]=="WAITING",timeout=30)
  before=t.job(id)["completedChunks"];check("secure source outage reaches WAITING",before<8)
  t.start("A")
  t.until(lambda:t.job(id)["state"]=="COMPLETED",timeout=50)
  check("automatic TLS source return without resume or authorization reset",t.sha(t.job(id)["output"])==id)
  check("no HTTP downgrade",all(p.startswith("https://") for p in t.job(id)["sources"]))
  check("eight verified chunks",t.job(id)["completedChunks"]==8)
  result={"scope":"three independent JVMs, one Windows laptop; actual owned source JVM killed and restarted; not physical LAN","checks":checks,"jarSha256":t.sha(t.PKG/"lan-transfer.jar"),"before":before,"after":8,"sha256":id,"sources":t.job(id)["sources"],"events":t.job(id)["performance"]["decisions"]}
  (t.OUT/"tls-source-return.json").write_text(json.dumps(result,indent=2),encoding="utf8")
 print("CK05 TLS RETURN PASS",len(checks),flush=True)
if __name__=="__main__":main()
