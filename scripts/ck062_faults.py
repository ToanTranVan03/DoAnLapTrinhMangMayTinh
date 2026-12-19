"""Real bad-hash fixture and output-save conflict; no fabricated SSE."""
import ck062_helpers as t
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import requests,threading,json,shutil,time,os
from pathlib import Path
def main():
 checks=[];events=[];response=None;stop=threading.Event();state={"corrupted":False,"slow":False}
 def check(name,ok=True):
  if not ok:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 try:
  for role in "ABR":t.start(role)
  class Proxy(BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def do_GET(self):
    r=requests.get(t.URL["A"]+self.path,timeout=5);body=r.content
    if "/peer/chunk?" in self.path and not state["corrupted"] and r.status_code==200:
     state["corrupted"]=True;body=bytes([body[0]^1])+body[1:]
    if state["slow"] and "/peer/chunk?" in self.path:time.sleep(.18)
    self.send_response(r.status_code);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
  proxy=ThreadingHTTPServer(("127.0.0.1",0),Proxy);threading.Thread(target=proxy.serve_forever,daemon=True).start()
  response=requests.get(t.URL["R"]+"/api/events",headers={"X-Lan-Token":t.TOKENS["R"]},stream=True,timeout=(4,8))
  def drain():
   try:
    for line in response.iter_lines(chunk_size=1):
     if line.startswith(b"data:"):
      e=json.loads(line[5:]);events.append({"type":e["type"],"jobId":e["jobId"],"payload":{k:v for k,v in e["payload"].items() if k in ["source","chunk","sha256Valid","state","reasonCategory"]}})
   except (requests.RequestException,AttributeError,ValueError):pass
  worker=threading.Thread(target=drain,daemon=True);worker.start()
  t.api("R","peers",{"peers":"http://127.0.0.1:"+str(proxy.server_port)});t.api("R","settings",{"downloadLimitKiB":"2048","scheduler":"round-robin"})
  bad=t.addfile("CK062-Bad-Hash.bin",4*1048576,"bad-fixture");t.enqueue(bad)
  t.until(lambda:t.job(bad)["state"]=="COMPLETED",40)
  t.until(lambda:any(e["type"]=="CHUNK_REJECTED" for e in events))
  check("invalid SHA fixture rejected",state["corrupted"])
  check("rejected chunk not accepted as corrupt output",t.digest(t.job(bad)["output"])==bad)
  check("actual retry after bad hash",t.job(bad)["retryRequests"]>0)
  state["slow"]=True
  slow_url="http://127.0.0.1:"+str(proxy.server_port)
  t.api("R","peers",{"peers":slow_url+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"0","scheduler":"adaptive"})
  mixed=t.addfile("CK062-Slow-Fast.bin",8*1048576,"slow-fast");t.enqueue(mixed);t.until(lambda:t.job(mixed)["state"]=="COMPLETED",40)
  mixed_job=t.job(mixed);check("slow-fast adaptive SHA matches",t.digest(mixed_job["output"])==mixed)
  check("fast and delayed sources both actually contribute",len(mixed_job["sources"])==2)
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"1024","scheduler":"adaptive"})
  concurrent=[t.addfile("CK062-Concurrent-"+str(i)+".bin",4*1048576,"multi"+str(i)) for i in range(2)]
  for item in concurrent:t.enqueue(item)
  t.until(lambda:t.queue()["active"]==2,20);check("two sessions active concurrently")
  for item in concurrent:t.until(lambda:t.job(item)["state"]=="COMPLETED",40)
  check("concurrent output hashes",all(t.digest(t.job(item)["output"])==item for item in concurrent))
  conflict=t.addfile("CK062-Output-Conflict.bin",8*1048576,"output-conflict");t.enqueue(conflict)
  t.until(lambda:0<t.job(conflict)["completedChunks"]<8)
  output=Path(t.job(conflict)["output"]);output.write_bytes(b"OWN-TEST-SENTINEL")
  t.until(lambda:t.job(conflict)["state"]=="FAILED",40);j=t.job(conflict)
  check("all blocks but output save failed",j["completedChunks"]==8 and j["state"]=="FAILED")
  check("no false output verification",not j["pipeline"]["outputVerified"])
  check("unrelated output not overwritten",output.read_bytes()==b"OWN-TEST-SENTINEL")
  (t.OUT/"faults.json").write_text(json.dumps({"scope":"three JVMs plus controlled HTTP proxy / one laptop loopback","checks":checks,"corruptedOnce":state["corrupted"],"slowFastSources":mixed_job["sources"],"slowFastMetrics":mixed_job["performance"]["sources"],"failedJob":{"chunks":j["completedChunks"],"state":j["state"],"pipeline":j["pipeline"]},"events":events[-300:]},indent=2),encoding="utf8")
  proxy.shutdown();proxy.server_close();print("FAULTS PASS",len(checks),flush=True)
 finally:
  if response:response.close()
  t.cleanup()
 root=t.WORK.resolve();assert root.parent==(t.ROOT/"target").resolve() and root.name.startswith("ck062-live-");shutil.rmtree(root)
if __name__=="__main__":main()
