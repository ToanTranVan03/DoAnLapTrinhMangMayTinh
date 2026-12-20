"""Reconstructed source-before-CK06.1 vs current JAR; six small controlled HTTP-loopback transfers."""
import ck061_helpers as t
from pathlib import Path
import subprocess,threading,time,json,statistics,shutil,requests
def main():
 root=t.ROOT;owned=t.WORK;current=t.JAR;build=owned/"baseline-classes";build.mkdir()
 backups=root/".build/ck061-before";sources=[];used=[]
 for source in (root/"src/main/java").rglob("*.java"):
  saved=backups/source.relative_to(root)
  chosen=saved if saved.exists() else source
  sources.append(chosen);
  if saved.exists():used.append({"file":str(source.relative_to(root)).replace("\\","/"),"sha256":t.digest(saved)})
 argfile=owned/"javac.args";argfile.write_text("\n".join('"'+p.as_posix()+'"' for p in sources),encoding="utf-8")
 subprocess.run([str(t.JAVA.parent/"javac.exe"),"--release","21","-encoding","UTF-8","-cp",str(root/"target/lib/*"),"-d",str(build),"@"+str(argfile)],check=True)
 (build/"web").mkdir();shutil.copyfile(backups/"src/main/resources/web/index.html",build/"web/index.html")
 baseline=root/"target/ck061-before.jar";manifest=owned/"baseline.mf"
 libs=" ".join("lib/"+p.name for p in sorted((root/"target/lib").glob("*.jar")))
 manifest.write_text("Manifest-Version: 1.0\nMain-Class: vn.doan.laptrinhmang.Main\nClass-Path: "+libs+"\n\n",encoding="ascii")
 subprocess.run([str(t.JAVA.parent/"jar.exe"),"--create","--file",str(baseline),"--manifest",str(manifest),"-C",str(build),"."],check=True)
 rows=[]
 try:
  for trial in range(3):
   for mode in (["before","after"] if trial%2==0 else ["after","before"]):
    t.WORK=owned/(mode+str(trial));t.WORK.mkdir();t.JAR=baseline if mode=="before" else current
    for r in "ABR":t.start(r)
    t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"8192","scheduler":"round-robin"})
    id=t.addfile("BeforeAfter-"+str(trial)+"-"+mode+".bin",16*1048576,"ck061-beforeafter-"+str(trial)+mode)
    done=threading.Event();counters={"controlRequests":0,"frames":0};response=None
    def polling():
     while not done.is_set():
      try:t.api("R","status");counters["controlRequests"]+=1
      except requests.RequestException:pass
      done.wait(1.2)
    def drain():
     try:
      for line in response.iter_lines(chunk_size=512):
       if line.startswith(b"data:"):counters["frames"]+=1
     except (requests.RequestException,AttributeError,ValueError):pass
    if mode=="after":
     response=requests.get(t.URL["R"]+"/api/events",headers={"X-Lan-Token":t.TOKENS["R"]},stream=True,timeout=(5,8));response.raise_for_status();counters["controlRequests"]=1
    thread=threading.Thread(target=drain if mode=="after" else polling,daemon=True);thread.start()
    begin=time.monotonic();t.enqueue(id);t.until(lambda:t.job(id)["state"]=="COMPLETED",35);elapsed=time.monotonic()-begin;j=t.job(id)
    assert t.digest(j["output"])==id and sum(j["sources"].values())==16
    done.set()
    if response:response.close()
    thread.join(timeout=8)
    rows.append({"trial":trial,"mode":mode,"seconds":elapsed,"bytes":16*1048576,"goodputBytesPerSecond":16*1048576/elapsed,"sha256Verified":True,**counters})
    print("VERIFIED",trial,mode,round(elapsed,3),flush=True);t.cleanup()
  means={mode:statistics.mean(r["seconds"] for r in rows if r["mode"]==mode) for mode in ["before","after"]}
  result={"scope":"reconstructed pre-CK06.1 source vs current source JAR; same installed JDK/release21, three JVMs, HTTP loopback, 16MiB, RR, receiver 8192KiB/s; alternating order; completion observer polls at 120ms in both; not physical LAN, mTLS or original published binary","baselineReplacedSource":used,"beforeJarSha256":t.digest(baseline),"afterJarSha256":t.digest(current),"rows":rows,"meanSeconds":means,"relativeAfterTimePercent":100*(means["after"]/means["before"]-1)}
  (t.OUT/"before-after.json").write_text(json.dumps(result,indent=2),encoding="utf-8");print("BEFORE/AFTER 6/6",means,flush=True)
 finally:
  t.cleanup();t.WORK=owned;t.JAR=current
 # Generated outputs only; no worktree, source copy or runtime duplication.
 assert owned.resolve().parent==(root/"target").resolve() and owned.name.startswith("ck061-live-")
 shutil.rmtree(owned);baseline.unlink(missing_ok=True)
if __name__=="__main__":main()
