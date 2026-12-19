"""30 minute isolated A/B/R stability run. No video or user-node controls."""
import ck071_final_helpers as t
import time,json,threading,psutil,shutil,subprocess
from pathlib import Path
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence/resume';OUT.mkdir(parents=True,exist_ok=True)
rows=[];trials=[];error=None;start=time.monotonic();end=threading.Event()
def sample():
 while not end.wait(10):
  row={'seconds':time.monotonic()-start,'freeBytes':shutil.disk_usage(t.ROOT).free,'processes':[]}
  for role,p in t.PROCS.copy().items():
   try:
    q=psutil.Process(p.pid);row['processes'].append({'role':role,'rss':q.memory_info().rss,'cpuSeconds':sum(q.cpu_times()[:2]),'threads':q.num_threads(),'handles':q.num_handles(),'connections':len(q.net_connections())})
   except psutil.Error:pass
  row['sqliteBytes']=sum(p.stat().st_size for p in t.WORK.rglob('*') if p.is_file() and any(x in p.name for x in ['.db','.wal','-wal','-shm']))
  rows.append(row);(OUT/'soak-samples.json').write_text(json.dumps(rows))
  print('SAMPLE',round(row['seconds']),row['freeBytes'],flush=True)
try:
 for r in 'ABR':t.start(r)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']})
 id=t.addfile('Soak riêng 8MiB.bin',8*1048576,'CK071_SOAK')
 th=threading.Thread(target=sample);th.start();deadline=time.monotonic()+1800
 while time.monotonic()<deadline:
  assert shutil.disk_usage(t.ROOT).free>8*2**30,'Free disk below 8GiB'
  t.enqueue(id);t.until(lambda:t.completed([id]),45)
  j=t.job(id);assert t.digest(j['output'])==id
  trials.append({'seconds':time.monotonic()-start,'sha256':True,'state':j['state']});(OUT/'soak-trials.json').write_text(json.dumps(trials))
  output=Path(j['output']);t.api('R','remove',{'id':id});output.unlink()
  t.api('R','dashboard');t.api('R','replay')
  time.sleep(min(20,max(0,deadline-time.monotonic())))
except Exception as e:
 error=repr(e);raise
finally:
 end.set()
 if 'th' in globals():th.join(15)
 (OUT/'soak-result.json').write_text(json.dumps({'elapsedSeconds':time.monotonic()-start,'trials':trials,'error':error,'work':str(t.WORK),'jarSha256':t.digest(t.JAR),'scope':'three JVM HTTP loopback; periodic real transfers and API polling, no browser soak, not physical LAN'},indent=2))
 t.cleanup()

 if t.WORK.exists():
  assert t.WORK.resolve().parent==(t.ROOT/"target").resolve() and not t.WORK.is_junction() and not t.WORK.is_symlink()
  shutil.rmtree(t.WORK)
