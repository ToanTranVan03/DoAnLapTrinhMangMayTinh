"""Measure real payload counters with two files and live global/session caps."""
import ck04_acceptance as t
from pathlib import Path
import tempfile,time,json,csv
from contextlib import ExitStack
t.WORK=Path(tempfile.mkdtemp(prefix="ck05-bandwidth-",dir=t.ROOT/"target"))
OUT=t.ROOT/"CUOI_KY/CK05/evidence/bandwidth";OUT.mkdir(parents=True,exist_ok=True)
def main():
 checks=[];samples=[];windows=[]
 def check(n,v):
  if not v:raise AssertionError(n)
  checks.append(n);print("PASS",n,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for r in "ABR":t.start(r)
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]})
  t.api("R","settings",{"scheduler":"adaptive","downloadLimitKiB":"512"})
  ids=[t.addfile("CK05 rate %s.bin"%i,4*1048576,"CK05rate"+str(i)) for i in range(2)]
  for id in ids:t.enqueue(id,limitKiB="384")
  def count():
   return {j["id"]:j["performance"]["processNetworkBytes"] for j in t.api("R","status")["jobs"]}
  for phase,globalRate,fileRate,duration in [("512global",512,384,5),("1024global",1024,768,4),("unlimited",0,0,1)]:
   t.api("R","settings",{"scheduler":"adaptive","downloadLimitKiB":str(globalRate)})
   for id in ids:t.qaction(id,"configure",limitKiB=str(fileRate))
   start=time.monotonic();local=[]
   while time.monotonic()-start<duration:
    row={"phase":phase,"t":time.monotonic(),"bytes":count()};local.append(row);samples.append(row);time.sleep(.1)
   if globalRate:
    for i,a in enumerate(local):
     b=next((b for b in local[i+1:] if b["t"]-a["t"]>=1),None)
     if b is None:continue
     dt=b["t"]-a["t"];delta={k:b["bytes"][k]-v for k,v in a["bytes"].items()}
     windows.append({"phase":phase,"seconds":dt,"totalBytes":sum(delta.values()),"fileBytes":delta})
     # Max 64 KiB token burst + one 16 KiB read per four workers/file + polling timing.
     check("global one-second budget "+phase+str(i),sum(delta.values())<=globalRate*1024*dt+196608)
     check("session one-second budgets "+phase+str(i),all(v<=fileRate*1024*dt+131072 for v in delta.values()))
    check("both files progress "+phase,all(local[-1]["bytes"][id]>local[0]["bytes"][id] for id in ids))
  t.until(lambda:t.completed(ids),timeout=30)
  check("independent output SHA256",all(t.digest(t.job(id)["output"])==id for id in ids))
  check("no recovered bytes counted",all(sum(b["restored"] for b in t.job(id)["chunkBins"])==0 for id in ids))
 (OUT/"results.json").write_text(json.dumps({"scope":"three JVMs, HTTP loopback; counters include chunk payload only","checks":checks,"samples":samples,"windows":windows},indent=2),encoding="utf8")
 with (OUT/"windows.csv").open("w",newline="",encoding="utf-8-sig") as f:
  w=csv.writer(f);w.writerow(["phase","seconds","totalBytes","bytesPerSecond"])
  for r in windows:w.writerow([r["phase"],r["seconds"],r["totalBytes"],r["totalBytes"]/r["seconds"]])
 print("CK05 BANDWIDTH PASS",len(checks),flush=True)
if __name__=="__main__":main()
