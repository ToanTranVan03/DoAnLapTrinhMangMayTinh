import ck0736_run as c
from ck0736_launcher import P,clone,run
import psutil,time,os,json,subprocess
from pathlib import Path
try:
 for role in 'AB':run([P/'runtime/bin/java.exe','-cp','classes','Launcher','start',role],'fault-process-setup.log')
 found=[]
 for p in psutil.process_iter(['cmdline','cwd']):
  try:
   a=p.info['cmdline'] or []
   if 'app/lan-transfer.jar' in a and 'data/A' in a and Path(p.info['cwd']).resolve()==P.resolve():
    parent=p.parent();assert 'serve' in parent.cmdline() and 'A' in parent.cmdline();found.append((p,parent))
  except (psutil.Error,TypeError):pass
 assert len(found)==1
 p,parent=found[0];run([P/'runtime/bin/java.exe','-cp','classes','LauncherFaultTest',p.pid,parent.pid,int(p.create_time()*1000)],'LauncherFaultTest.log')
 c.save('launcher-process-fault.json',{'status':'PASS','verifiedPid':p.pid,'verifiedParent':parent.pid,'assertions':13})
finally:run([P/'runtime/bin/java.exe','-cp','classes','Launcher','stop-all'],'fault-process-stop.log')
case=c.S/'pathguards';clone(case);sentinel=c.S/'path-sentinel';sentinel.mkdir();(sentinel/'keep.txt').write_text('CK0736 safe sentinel')
download=case/'data/R/downloads';download.parent.mkdir(parents=True)
subprocess.run(['cmd','/c','mklink','/J',str(download),str(sentinel)],check=True,stdout=subprocess.DEVNULL)
try:run([case/'runtime/bin/java.exe','-cp','classes','LauncherPathTest','deny'],'path-guard.log',cwd=case)
finally:
 assert download.resolve()==sentinel.resolve();os.rmdir(download)
assert (sentinel/'keep.txt').read_text()=='CK0736 safe sentinel'
alias=c.S/'pathguard-alias';subprocess.run(['cmd','/c','mklink','/J',str(alias),str(case)],check=True,stdout=subprocess.DEVNULL)
try:run([case/'runtime/bin/java.exe','-cp','classes','LauncherPathTest','allow'],'path-guard.log',cwd=alias)
finally:
 assert alias.resolve()==case.resolve();os.rmdir(alias)
c.save('pathguards.json',{'status':'PASS','childJunctionRejected':True,'rootAliasCanonical':True,'sentinelUnchanged':True})
c.checkpoint('process-and-path-fault','PASS')
