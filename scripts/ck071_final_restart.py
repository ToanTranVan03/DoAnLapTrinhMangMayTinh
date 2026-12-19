import ck071_final_helpers as t
from pathlib import Path
import json,hashlib,shutil
out=t.ROOT/'CUOI_KY/CK07_1/evidence/final';rows=[]
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']});t.api('R','settings',{'downloadLimitKiB':'512','scheduler':'round-robin'});id=t.addfile('Restart3lần cùng phiên.bin',8*1048576,'CK071_FINAL_RESTART');t.enqueue(id,workers='1');floor=0
 for trial in range(3):
  t.until(lambda:t.job(id)['completedChunks']>floor,30);t.stop('R',crash=True)
  valid=0
  for f in (t.WORK/'R/transfers'/id).glob('*.chunk'):
   index=int(f.stem)
   with (t.WORK/'A/shared/Restart3lần cùng phiên.bin').open('rb') as source:source.seek(index*1048576);expected=source.read(1048576)
   if hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256(expected).digest():valid+=1
  t.start('R');restored=t.job(id)['completedChunks'];assert restored==valid and valid>floor;rows.append({'restart':trial+1,'validQuiescentDisk':valid,'restored':restored,'status':'PASS'});(out/'consecutive-restart-progress.json').write_text(json.dumps(rows));floor=restored;t.qaction(id,'resume')
 t.stop('R');t.start('R');t.qaction(id,'resume');t.until(lambda:t.completed([id]),45);assert t.digest(t.job(id)['output'])==id
 (out/'consecutive-restart.json').write_text(json.dumps({'FAULT-25':{'status':'PASS','sameJob':id,'threeAbruptRestarts':rows,'finalChunks':t.job(id)['completedChunks'],'sha256Valid':True},'FAULT-20':{'status':'PASS','actual':'graceful stop/reopen after three crashes; resume and full SHA256 match'}},indent=2))
finally:
 t.cleanup()
 for log in t.WORK.glob('*.log'):shutil.copyfile(log,out/('restart-'+log.name+'.txt'))
 assert t.WORK.resolve().parent==(t.ROOT/'target').resolve() and t.WORK.name.startswith('ck071-final-live-');shutil.rmtree(t.WORK);(out/'restart-cleanup.json').write_text(json.dumps({'removed':True}))
