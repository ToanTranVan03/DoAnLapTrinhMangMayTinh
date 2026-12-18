"""Three independent hard-restart observations with quiescent disk SHA-256 as ground truth."""
import ck062_helpers as t
from pathlib import Path
import hashlib,json,shutil
def main():
 rows=[]
 try:
  for role in "ABR":t.start(role)
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"1024","scheduler":"adaptive"})
  for run in range(3):
   id=t.addfile("CK062-Audit-"+str(run)+".bin",8*1048576,"audit"+str(run));t.enqueue(id)
   t.until(lambda:1<=t.job(id)["completedChunks"]<8)
   observed=t.job(id)["completedChunks"];t.stop("R",True)
   valid=[]
   with (t.WORK/"A/shared"/("CK062-Audit-"+str(run)+".bin")).open("rb") as source:
    for chunk in (t.WORK/"R/transfers"/id).glob("*.chunk"):
     index=int(chunk.stem);source.seek(index*1048576)
     if hashlib.sha256(chunk.read_bytes()).digest()==hashlib.sha256(source.read(1048576)).digest():valid.append(index)
   t.start("R");restored=t.job(id)
   assert restored["completedChunks"]==len(valid) and len(valid)>=observed,(observed,len(valid),restored["completedChunks"])
   assert sum(restored["sources"].values())==len(valid)
   t.api("R","resume",{"id":id});t.until(lambda:t.job(id)["state"]=="COMPLETED",45);j=t.job(id);assert t.digest(j["output"])==id and sum(j["sources"].values())==8
   rows.append({"run":run,"observedBeforeStop":observed,"validQuiescentDisk":len(valid),"restored":restored["completedChunks"],"sourceAccountingAfterRestore":sum(restored["sources"].values()),"completed":8,"sha256":id,"sha256Verified":True})
   print("RESTART VERIFIED",rows[-1],flush=True)
  (t.OUT/"restart-audit.json").write_text(json.dumps({"scope":"three 8MiB hard-restart trials / 3 owned JVMs / HTTP loopback; no physical LAN","rows":rows},indent=2),encoding="utf8")
 finally:t.cleanup()
 work=t.WORK.resolve();assert work.parent==(t.ROOT/"target").resolve() and work.name.startswith("ck062-live-");shutil.rmtree(work)
if __name__=="__main__":main()
