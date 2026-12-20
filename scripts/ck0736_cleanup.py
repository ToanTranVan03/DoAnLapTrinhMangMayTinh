"""Final bounded cleanup: only this run's recorded sandboxes and reproducible unit outputs."""
import ck0736_run as c
import os,re,json,shutil,stat,psutil,subprocess,time,zipfile
from pathlib import Path
assert json.loads((c.V/'progress.json').read_text(encoding='utf8')).get('final-validation-chain',{}).get('status')=='PASS'
baseline=json.loads((c.V/'baseline.json').read_text(encoding='utf8'));before=shutil.disk_usage(c.R).free;deleted=[];kept=[]
processes=[]
for p in psutil.process_iter(['cmdline','cwd']):
 try:processes.append((p.pid,' '.join(p.info['cmdline'] or [])+' '+str(p.info['cwd'] or '')))
 except psutil.Error:pass

def safeRemove(p,reason):
 if not p.exists():return
 resolved=p.resolve();assert resolved.is_relative_to((c.R/'target').resolve()) and resolved!=(c.R/'target').resolve(),p
 if any(str(p).lower() in args.lower() for pid,args in processes):kept.append({'path':str(p),'reason':'active process'});return
 if p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:kept.append({'path':str(p),'reason':'reparse root'});return
 for dp,dn,fn in os.walk(p,followlinks=False):
  if any((Path(dp)/n).lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT for n in dn):kept.append({'path':str(p),'reason':'reparse descendant'});return
 try:shutil.rmtree(p);deleted.append({'path':str(p),'reason':reason})
 except PermissionError:kept.append({'path':str(p),'reason':'Windows file mapping/ACL; no force or attribute change'})
# All owner files were produced by this CK0736 harness.
for f in c.V.glob('owner-*.json'):
 p=Path(json.loads(f.read_text(encoding='utf8'))['sandbox'])
 if p.exists() and p.resolve().parent==(c.R/'target/ck734').resolve():
  assert p.name.startswith('fix_')
  for err in p.glob('*.err'):
   if err.stat().st_size:
    dest=c.V/'sandbox-stderr'/p.name/err.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(err,dest)
  safeRemove(p,'Recorded current-run sandbox, receipts/images already preserved')
# Only aliases whose canonical targets are inside our own fresh CK0736 sandbox.
aliases=[]
for private in Path(os.environ['TEMP']).glob('LANTransferProRuntime-*'):
 if private.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:continue
 for p in private.iterdir():
  try:
   if p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and p.resolve().is_relative_to(c.S.resolve()):
    target=str(p.resolve());os.rmdir(p);aliases.append({'alias':str(p),'target':target})
  except OSError:pass
# Explicit roots created by this run; do not delete the project or the entire target tree.
for rel in ['controls','unicode','unicode-focus','unicode-sameport-sameport','unicode-focus-sameport','pathguards','path-sentinel','entrypoints','storage','storage-final','encoder','metadata-test']:
 p=c.S/rel
 if p.exists():
  if rel=='controls' and (p/'logs').exists():shutil.copytree(p/'logs',c.V/'controls-service-logs',dirs_exist_ok=True)
  safeRemove(p,'Current-run reproducible test clone/fixture; runtime original is retained')
# Preserve own trial launcher/runtime/JAR. Its large synthetic data is not a deliverable.
expected={r['hashes'][0] for r in json.loads((c.V/'web-stable-final/independent-hashes.json').read_text(encoding='utf8'))}
unknown=[]
for role in 'ABR':
 for folder in ['shared','downloads']:
  root=c.D/'data'/role/folder
  if root.exists():
   for p in root.iterdir():
    if p.is_file() and c.sha(p) not in expected:unknown.append(str(p))
if unknown:kept.append({'path':str(c.D/'data'),'reason':'Unrecognized data retained','files':unknown})
else:
 if (c.D/'logs').exists():shutil.copytree(c.D/'logs',c.V/'final-soak-service-logs',dirs_exist_ok=True)
 for rel in ['data','state','logs']:safeRemove(c.D/rel,'Own final soak fixtures, source/hash/recording receipts retained')
# Identify Java temp outputs from exact source prefixes and current-run creation window.
prefixes=set()
for source in (c.R/'src/test/java').rglob('*.java'):
 text=source.read_text(encoding='utf8')
 for m in re.finditer(r'createTempDirectory\(([^;]+)',text):
  quoted=re.findall(r'"([^"]+)"',m.group(1))
  if quoted and 'target' in quoted:prefixes.add(quoted[-1])
for p in (c.R/'target').iterdir():
 if not p.is_dir() or p.name in baseline['targetChildren']:continue
 if not any(p.name.startswith(prefix) and re.fullmatch(r'[0-9]+',p.name[len(prefix):]) for prefix in prefixes):continue
 if p.stat().st_ctime<baseline['epoch']-2:continue
 tracked=subprocess.check_output(['git','ls-files','--',str(p.relative_to(c.R))],cwd=c.R)
 if tracked:kept.append({'path':str(p),'reason':'tracked'});continue
 safeRemove(p,'Completed main-based Java tests; prefix/source + creation window + untracked + no active process')
# Old compilation output only. Keep current final Maven output for reproducing receipts.
safeRemove(c.S/'maven','Superseded pre-fix compile output; final Maven/classes and target build retained')
now=c.source();frozen=json.loads((c.V/'final-source-frozen.json').read_text(encoding='utf8'));changes={k:now.get(k) for k in set(now)|set(frozen['source']) if now.get(k)!=frozen['source'].get(k)}
assert {k.replace('\\','/') for k in changes}.issubset({'tools/portable-final/tests/LauncherRobotTest.java'}),changes
assert c.sha(c.D/'app/lan-transfer.jar')==frozen['jar']==c.sha(c.R/'target/lan-transfer.jar')
with zipfile.ZipFile(c.D/'app/lan-transfer.jar') as z:
 assert z.testzip() is None
 for p in (c.R/'src/main/resources').rglob('*'):
  if p.is_file():assert z.read(p.relative_to(c.R/'src/main/resources').as_posix())==p.read_bytes()
c.save('source-final-verification.json',{'productSourceUnchangedDuringFinalSoak':True,'testHarnessDelta':changes,'reason':'Only additional mouse/focus diagnostic in standalone Robot helper, not part of product JAR or soak','jar':frozen['jar'],'rootAndTrialJarEqual':True,'CRC':'PASS','frontendByteExact':True,'source':now})
assert c.git('branch','--show-current')==baseline['branch'];assert c.git('rev-parse','HEAD')==baseline['head'];assert c.git('rev-parse','main')==baseline['main'];assert c.git('rev-parse','midterm-group6-v1')==baseline['tag']
c.save('final-git.json',{'branch':c.git('branch','--show-current'),'head':c.git('rev-parse','HEAD'),'main':c.git('rev-parse','main'),'midtermTag':c.git('rev-parse','midterm-group6-v1'),'status':c.git('status','--porcelain=v1','--untracked-files=all'),'staged':c.git('diff','--cached','--name-only'),'pushed':False})
c.save('final-cleanup.json',{'freeBefore':before,'freeAfter':shutil.disk_usage(c.R).free,'removed':deleted,'kept':kept,'aliasesRemoved':aliases,'sourceUntouchedByCleanup':True,'newTrialPreserved':str(c.D),'previousAttempt':'First bounded cleanup removed own fixtures, then stopped at a Windows backslash-versus-slash assertion in this harness. Product hashes were unchanged; this receipt describes the resumed verification only. No complete deletion count or per-attempt byte total is claimed for that first attempt.'})
(c.V/'stop-watch.flag').write_text('Complete current-run process watch')
c.checkpoint('cleanup','PASS',removed=len(deleted),kept=len(kept),free=shutil.disk_usage(c.R).free)
print('Cleanup removed',len(deleted),'kept',len(kept),'freeGiB',shutil.disk_usage(c.R).free/2**30)
