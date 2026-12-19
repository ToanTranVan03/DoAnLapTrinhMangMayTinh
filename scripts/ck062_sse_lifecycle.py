"""Transport lifecycle and small same-node API resource comparison, real HTTP loopback."""
import ck062_helpers as t
import requests,json,time,hashlib,threading,psutil,shutil
def main():
 checks=[];streams=[]
 def check(n,v=True):
  if not v:raise AssertionError(n)
  checks.append(n);print("PASS",n,flush=True)
 def stream(last=None):
  headers={"X-Lan-Token":t.TOKENS["R"],"Origin":t.URL["R"]}
  if last:headers["Last-Event-ID"]=last
  r=requests.get(t.URL["R"]+"/api/events",headers=headers,stream=True,timeout=(4,8));streams.append(r);return r
 def frame(r):
  for line in r.iter_lines(chunk_size=1):
   if line.startswith(b"data:"):return json.loads(line[5:])
 try:
  t.start("R");a=stream();e=frame(a);check("first snapshot",e["type"]=="SNAPSHOT")
  b=stream(e["id"]);replay=frame(b);check("LastID returns ordered replay/snapshot",replay["epoch"]==e["epoch"] and int(replay["id"].split(":")[-1])>int(e["id"].split(":")[-1]))
  check("multiple subscribers receive",e["payload"]["port"]==t.PORTS["R"])
  a.close();b.close();time.sleep(6)
  c=stream("old-epoch:1");check("foreign epoch gives snapshot",frame(c)["type"]=="SNAPSHOT");c.close();time.sleep(6)
  slots=[stream() for _ in range(8)];check("eight transport clients",all(r.status_code==200 for r in slots));overflow=stream();check("ninth HTTP stream 503",overflow.status_code==503)
  for r in streams:r.close()
  streams.clear();time.sleep(6)
  check("closed subscriber slots released",t.api("R","dashboard")["events"]["clients"]==0)
  before=t.api("R","dashboard");proc=psutil.Process(t.PROCS["R"].pid)
  trials=[]
  for mode in ["poll","sse"]:
   cpu=sum(proc.cpu_times()[:2]);rss=proc.memory_info().rss;begin=time.monotonic();count=0;payload=0
   if mode=="poll":
    for i in range(10):
     body=t.api("R","dashboard");payload+=len(json.dumps(body).encode());count+=1;time.sleep(1)
   else:
    r=stream()
    for line in r.iter_lines(chunk_size=1):
     payload+=len(line)
     if line.startswith(b"data:"):count+=1
     if time.monotonic()-begin>=10:break
    r.close()
   trials.append({"mode":mode,"seconds":time.monotonic()-begin,"httpRequests":10 if mode=="poll" else 1,"snapshots":count,"approxPayloadBytes":payload,"receiverCPUSeconds":sum(proc.cpu_times()[:2])-cpu,"receiverRSSBefore":rss,"receiverRSSAfter":proc.memory_info().rss})
  # Auth/data minimization and Host defenses are exercised on the real API.
  body=json.dumps(t.api("R","dashboard"))
  check("snapshot omits token paths and pairing codes",t.TOKENS["R"] not in body and str(t.WORK) not in body and '"code":' not in body)
  check("foreign Host forbidden",requests.get(t.URL["R"]+"/api/events",headers={"X-Lan-Token":t.TOKENS["R"],"Host":"evil.invalid"},timeout=3).status_code==403)
  (t.OUT/"sse-lifecycle.json").write_text(json.dumps({"jarSha256":t.digest(t.JAR),"scope":"one JVM, isolated HTTP loopback; sequential 10s idle transport comparison, not throughput benchmark","checks":checks,"trials":trials},indent=2),encoding="utf-8")
  print("LIFECYCLE PASS",len(checks),flush=True)
 finally:
  for r in streams:r.close()
  t.cleanup()
 root=t.WORK.resolve();assert root.parent==(t.ROOT/"target").resolve() and root.name.startswith("ck062-live-");shutil.rmtree(root)
if __name__=="__main__":main()
