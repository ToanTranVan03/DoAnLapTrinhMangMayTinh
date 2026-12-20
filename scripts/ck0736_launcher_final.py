import ck0736_run as c
from ck0736_launcher import P,run
import shutil,json,time,psutil
from pathlib import Path
assert not any((p.info['name'] or '').lower() in ['java.exe','javaw.exe'] and p.info['cwd'] and Path(p.info['cwd']).resolve()==P.resolve() for p in psutil.process_iter(['name','cwd']))
shutil.copy2(c.D/'app/lan-transfer.jar',P/'app/lan-transfer.jar');shutil.copytree(c.D/'app/lib',P/'app/lib',dirs_exist_ok=True)
p=P/'app/SHA256SUMS.txt';p.write_text('\n'.join(c.sha(P/x.split('  ',1)[1])+'  '+x.split('  ',1)[1] for x in p.read_text().splitlines() if x.strip())+'\n')
start=time.time();rows=[]
for name in ['LauncherLifecycleTest','LauncherStopRaceTest']:
 try:run([P/'runtime/bin/java.exe','-cp','classes',name],'final-'+name+'.log',timeout=300);status='PASS'
 except Exception:status='FAIL'
 rows.append({'test':name,'status':status,'backendJar':c.sha(P/'app/lan-transfer.jar')});c.save('launcher-final.json',rows);print('FINAL LAUNCHER',name,status,flush=True)
for p in P.glob('*.png'):
 if p.stat().st_mtime>=start:
  dest=c.E/'images/launcher-final';dest.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest/p.name)
c.checkpoint('launcher-final-cycles','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL')
