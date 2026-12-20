"""Small paired observational transfer-cost check; not CK05 benchmark or physical LAN."""
import ck064_helpers as t
from pathlib import Path
import os,time,json,statistics,psutil
rows=[]
try:
 for r in 'ABR':t.start(r)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']})
 for rep in range(3):
  for enabled in ([False,True] if rep%2==0 else [True,False]):
   t.api('R','settings',{'downloadLimitKiB':'512','scheduler':'round-robin'})
   f=t.WORK/'A/shared'/('cost-'+str(rep)+'-'+str(enabled)+'.bin');f.write_bytes(os.urandom(8*1048576));os.link(f,t.WORK/'B/shared'/f.name)
   id=t.api('A','share',{'path':str(f)})['id'];assert t.api('B','share',{'path':str(t.WORK/'B/shared'/f.name)})['id']==id
   t.enqueue(id);t.qaction(id,'pause')
   if enabled:t.api('R','replay/start',{'job':id})
   t.api('R','settings',{'downloadLimitKiB':'0','scheduler':'round-robin'})
   process=psutil.Process(t.PROCS['R'].pid);cpu0=sum(process.cpu_times()[:2]);begin=time.monotonic();t.qaction(id,'resume');t.until(lambda:t.job(id)['state']=='COMPLETED',35);seconds=time.monotonic()-begin
   good=t.digest(t.job(id)['output'])==id
   stop=time.monotonic()
   if enabled:t.api('R','replay/stop',{})
   rows.append({'rep':rep,'recording':enabled,'MiB':8,'secondsToCompleted':seconds,'flushStopSeconds':time.monotonic()-stop,'receiverCPUSeconds':sum(process.cpu_times()[:2])-cpu0,'receiverRSSBytes':process.memory_info().rss,'sha256Valid':good});assert good
   print('PASS cost',rep,enabled,round(seconds,4),flush=True)
 out={'scope':'6 fresh 8MiB loopback samples, alternating order, no claim of zero overhead or LAN benchmark','jarSha256':t.digest(t.JAR),'rows':rows,'medianOffSeconds':statistics.median(x['secondsToCompleted'] for x in rows if not x['recording']),'medianOnSeconds':statistics.median(x['secondsToCompleted'] for x in rows if x['recording'])}
 (t.OUT/'transfer-cost.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print('TRANSFER COST PASS 6',flush=True)
finally:t.cleanup()
