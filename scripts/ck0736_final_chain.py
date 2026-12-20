"""Install only validated final build after pre-fix test JVMs exit; final soak then paired measurements."""
import ck0736_run as c
import os,sys,time,json,shutil,psutil,stat,sqlite3,zipfile
from pathlib import Path
assert 'BUILD SUCCESS' in (c.V/'maven-final-diagnostic.log').read_text(errors='replace')
def active():
 found=[]
 for p in psutil.process_iter(['name','cwd']):
  try:
   if (p.info['name'] or '').lower() in ['java.exe','javaw.exe'] and p.info['cwd'] and Path(p.info['cwd']).resolve()==c.D.resolve():found.append(p.pid)
  except (psutil.Error,OSError):pass
 return found
assert not active(),active()
# Before deleting own pre-fix fixture bytes, preserve independent A/B/R hashes and SQLite health.
proof=[]
for p in (c.D/'data/A/shared').glob('*.bin'):
 digest=c.sha(p);other=c.D/'data/B/shared'/p.name;outs=list((c.D/'data/R/downloads').glob(digest[:12]+'-*'))
 if other.exists() and len(outs)==1:
  hashes=[digest,c.sha(other),c.sha(outs[0])];assert len(set(hashes))==1;proof.append({'size':p.stat().st_size,'hashes':hashes})
c.save('pre-fix-soak-independent-hashes.json',proof)
if (c.D/'logs').exists():shutil.copytree(c.D/'logs',c.V/'pre-fix-soak-logs',dirs_exist_ok=True)
before=shutil.disk_usage(c.R).free
for name in ['data','state','logs']:
 target=c.D/name
 if target.exists():
  assert target.resolve().parent==c.D.resolve()
  assert not any((Path(dp)/n).lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT for dp,dn,fn in os.walk(target,followlinks=False) for n in dn)
  shutil.rmtree(target)
shutil.copy2(c.S/'maven-final/lan-transfer.jar',c.D/'app/lan-transfer.jar');shutil.copytree(c.S/'maven-final/lib',c.D/'app/lib',dirs_exist_ok=True);c.updateManifest()
for folder in ['classes','test-classes','lib']:shutil.copytree(c.S/'maven-final'/folder,c.R/'target'/folder,dirs_exist_ok=True)
shutil.copy2(c.S/'maven-final/lan-transfer.jar',c.R/'target/lan-transfer.jar')
with zipfile.ZipFile(c.D/'app/lan-transfer.jar') as z:
 assert z.testzip() is None
 for p in (c.R/'src/main/resources').rglob('*'):
  if p.is_file():assert z.read(p.relative_to(c.R/'src/main/resources').as_posix())==p.read_bytes()
(c.S/'storage-final').mkdir(exist_ok=True)
c.command([c.J/'java.exe','-cp',str(c.S/'maven-final/classes')+';'+str(c.S/'maven-final/test-classes')+';'+str(c.S/'maven-final/lib/*'),'vn.doan.laptrinhmang.StorageFaultInjectionTest',c.S/'storage-final'],'storage-final.log',timeout=120)
c.save('final-source-frozen.json',dict(source=c.source(),jar=c.sha(c.D/'app/lan-transfer.jar'),rootJar=c.sha(c.R/'target/lan-transfer.jar'),launcher=c.sha(c.D/'app/launcher.jar'),preFixDataRemoved=True,freeBefore=before,freeAfter=shutil.disk_usage(c.R).free))
c.checkpoint('final-artifact-install','PASS')
env=dict(c.ENV,CK0736_FINAL_BUILD='1')
c.command([sys.executable,'-X','utf8',c.R/'scripts/ck0736_soak.py'],'soak-final-console.log',timeout=2100,env=env)
c.command([sys.executable,'-X','utf8',c.R/'scripts/ck0736_performance.py'],'performance-console.log',timeout=900)
c.checkpoint('final-validation-chain','PASS')
