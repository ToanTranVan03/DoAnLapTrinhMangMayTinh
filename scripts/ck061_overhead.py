"""Six small attached-SSE versus detached-SSE transfers; not the CK05 benchmark."""
import ck061_helpers as t
import json,time,hashlib,threading,requests,statistics,shutil,os
def main():
 rows=[]
 try:
  for r in "ABR":t.start(r)
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"8192","scheduler":"round-robin"})
  for trial in range(3):
   for attached in ([False,True] if trial%2==0 else [True,False]):
    response=None;thread=None
    if attached:
     response=requests.get(t.URL["R"]+"/api/events",headers={"X-Lan-Token":t.TOKENS["R"]},stream=True,timeout=(5,5))
     def drain():
      try:
       for _ in response.iter_lines(chunk_size=512):pass
      except (requests.RequestException,AttributeError,ValueError):pass
     thread=threading.Thread(target=drain,daemon=True);thread.start()
    id=t.addfile("CK061-overhead-"+str(trial)+"-"+str(attached)+".bin",8*1048576,"ck061-"+str(trial)+str(attached))
    begin=time.monotonic();t.enqueue(id);t.until(lambda:t.job(id)["state"]=="COMPLETED",30);elapsed=time.monotonic()-begin;j=t.job(id)
    assert t.digest(j["output"])==id and sum(j["sources"].values())==8
    rows.append({"trial":trial,"SSEAttached":attached,"seconds":elapsed,"payloadBytes":8*1048576,"goodputBytesPerSecond":8*1048576/elapsed,"sha256Verified":True})
    if response:response.close()
    if thread:thread.join(timeout=6)
  means={str(attached):statistics.mean(r["seconds"] for r in rows if r["SSEAttached"]==attached) for attached in [False,True]}
  result={"jarSha256":t.digest(t.JAR),"scope":"six 8MiB round-robin transfers, one Windows laptop/three JVM HTTP loopback; same backend in both cases, only attached SSE consumer changes; polling timer and OS noise included; not pre-change baseline, not physical LAN/mTLS benchmark","rows":rows,"meanSeconds":means,"relativeAttachedTimePercent":100*(means["True"]/means["False"]-1)}
  (t.OUT/"overhead.json").write_text(json.dumps(result,indent=2),encoding="utf-8");print("OVERHEAD 6/6 hashes verified",means,flush=True)
 finally:t.cleanup()
 root=t.WORK.resolve();assert root.parent==(t.ROOT/"target").resolve() and root.name.startswith("ck061-live-");shutil.rmtree(root)
if __name__=="__main__":main()
