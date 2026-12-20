"""Bounded cleanup with incremental receipts, canonical path checks and no force."""
from ck0736fix_common import *
import psutil,stat,subprocess,zipfile,sqlite3
from contextlib import closing
assert (V/'chain.json').exists() and len(load('chain.json'))==3,'Finish all serial tests first'
baseline=load('baseline.json');before=shutil.disk_usage(R).free;removed=[];kept=[];aliases=[]
def receipt():save('cleanup.json',dict(freeBefore=before,freeAfter=shutil.disk_usage(R).free,removed=removed,kept=kept,aliases=aliases))
processes=[]
for p in psutil.process_iter(['cwd','cmdline','name','create_time']):
 try:
  cwd=Path(p.info['cwd']).resolve() if p.info['cwd'] else None
  if (p.info['name'] or '').lower() in ['java.exe','javaw.exe','chrome.exe']:processes.append((p.pid,cwd,' '.join(p.info['cmdline'] or [])))
 except (psutil.Error,OSError):pass
def delete(p,why):
 if not p.exists():return
 real=p.resolve();assert real.is_relative_to((R/'target').resolve()) and real!=(R/'target').resolve()
 if any((cwd and (cwd==real or cwd.is_relative_to(real))) or str(p).lower() in args.lower() for pid,cwd,args in processes):kept.append({'path':str(p),'reason':'active process'});receipt();return
 if p.is_junction() or p.is_symlink():kept.append({'path':str(p),'reason':'reparse root'});receipt();return
 for dp,dn,fn in os.walk(p,followlinks=False):
  if any((Path(dp)/n).lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT for n in dn+fn):kept.append({'path':str(p),'reason':'reparse descendant'});receipt();return
 if c.git('ls-files','--',str(p.relative_to(R))):kept.append({'path':str(p),'reason':'tracked'});receipt();return
 try:shutil.rmtree(p);removed.append({'path':str(p),'reason':why})
 except PermissionError:kept.append({'path':str(p),'reason':'mapped image/ACL; not forced'})
 receipt()
# Preserve DB health and stderr before disposing this run's exact owner directories.
databases=[]
for owner in V.glob('owner-*.json'):
 p=Path(json.loads(owner.read_text())['sandbox'])
 if not p.exists():continue
 assert p.resolve().parent==(R/'target/ck734').resolve() and p.name.startswith('fix_')
 for db in p.rglob('*.db'):
  try:
   with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as con:result=con.execute('pragma quick_check').fetchone()[0]
   databases.append({'sandbox':p.name,'database':db.name,'quickCheck':result})
  except sqlite3.Error as e:databases.append({'database':db.name,'error':str(e)})
 for err in p.glob('*.err'):
  if err.stat().st_size:
   dest=V/'sandbox-stderr'/p.name/err.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(cleanlog(err.read_text(encoding='utf8',errors='replace')),encoding='utf8')
 delete(p,'Own FIX sandbox; receipts, hashes and screenshots retained')
save('sqlite-after-tests.json',databases)
for private in Path(os.environ['TEMP']).glob('LANTransferProRuntime-*'):
 if private.is_junction() or private.is_symlink():continue
 for p in private.iterdir():
  try:
   if p.is_junction() and p.resolve().is_relative_to(S.resolve()):
    target=p.resolve()
    if not any(cwd and cwd.is_relative_to(target) for pid,cwd,args in processes):os.rmdir(p);aliases.append({'alias':str(p),'target':str(target)});receipt()
  except OSError:pass
artifactScope=[]
with zipfile.ZipFile(S/'maven/lan-transfer.jar') as finalJar:
 for jar in (S/'unicode').rglob('app/lan-transfer.jar'):
  with zipfile.ZipFile(jar) as oldJar:
   names=set(oldJar.namelist())|set(finalJar.namelist());delta=[n for n in names if not n.endswith('/') and (n not in oldJar.namelist() or n not in finalJar.namelist() or oldJar.read(n)!=finalJar.read(n))]
  metadata='META-INF/maven/vn.doan/do-an-lap-trinh-mang/pom.xml'
  if metadata in delta:
   with zipfile.ZipFile(jar) as prior:
    normalized=re.sub(rb'<build><directory>[^<]+</directory>',b'<build><directory>ISOLATED_BUILD</directory>',prior.read(metadata))
   current=re.sub(rb'<build><directory>[^<]+</directory>',b'<build><directory>ISOLATED_BUILD</directory>',finalJar.read(metadata))
   assert normalized==current,'Unexpected embedded POM difference'
  assert set(delta).issubset({'web/assets/animation/engine.js',metadata}),delta
  artifactScope.append({'path':str(jar.parent.parent),'jar':c.sha(jar),'changedEntriesVersusFinal':delta,'allJavaClassesByteExact':True,'bootstrapByteExact':c.sha(jar.parent.parent/'scripts/RUN.ps1')==c.sha(R/'tools/portable-final/RUN.ps1')})
save('unicode-artifact-scope.json',artifactScope)
for db in (S/'unicode').rglob('*.db'):
 try:
  with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as con:result=con.execute('pragma quick_check').fetchone()[0]
  databases.append({'database':str(db.relative_to(S)),'quickCheck':result,'phase':'After all Unicode lifecycle and menu JVMs stopped'})
 except sqlite3.Error as error:databases.append({'database':str(db.relative_to(S)),'error':str(error)})
save('sqlite-after-tests.json',databases)
for part in ['unicode','controls','udp-collision-data','storage']:
 delete(S/part,'Own temporary lifecycle/runtime/UDP/storage fixtures; diagnostics retained')
# Keep the user-visible trial and original paused checkpoint. Payload hashes alone
# cannot establish that all identity/trust metadata remained exclusively test data.
kept.append({'path':str(c.D),'reason':'Keep fixed runtime, final JAR, trial data/identity and UI history for user review'})
kept.append({'path':load('user-pause-receipt.json')['sandbox'],'reason':'Protected original interrupted checkpoint; no blanket cleanup'})
receipt()
# Newly created unit-test outputs only, matched to exact source temp prefixes and creation window.
prefixes=set()
for f in (R/'src/test/java').rglob('*.java'):
 for m in re.finditer(r'createTempDirectory\(([^;]+)',f.read_text(encoding='utf8')):
  q=re.findall(r'"([^"]+)"',m.group(1))
  if q and 'target' in q:prefixes.add(q[-1])
for p in (R/'target').iterdir():
 if p.is_dir() and p.stat().st_ctime>=baseline['epoch']-2 and any(p.name.startswith(x) and re.fullmatch(r'\d+',p.name[len(x):]) for x in prefixes):delete(p,'New main-based Java test output, matched prefix/time and untracked')
source=c.source();delta={k:v for k,v in source.items() if v!=baseline['source'].get(k)}
assert {k.replace('\\','/') for k in delta}=={'src/main/resources/web/assets/animation/engine.js'},delta
for path in ['src/main/java/vn/doan/laptrinhmang/LocalAdminGateway.java','src/test/java/vn/doan/laptrinhmang/GatewayMetadataTest.java','src/test/java/vn/doan/laptrinhmang/SecurityLifecycleTest.java','pom.xml','build.ps1']:
 key=str(Path(path));assert source[key]==baseline['source'][key]
assert c.sha(c.D/'app/lan-transfer.jar')==c.sha(S/'maven/lan-transfer.jar')==c.sha(R/'target/lan-transfer.jar')
with zipfile.ZipFile(c.D/'app/lan-transfer.jar') as z:
 assert z.testzip() is None
 for p in (R/'src/main/resources').rglob('*'):
  if p.is_file():assert z.read(p.relative_to(R/'src/main/resources').as_posix())==p.read_bytes()
assert c.git('rev-parse','HEAD')==baseline['head'];assert c.git('rev-parse','main')==baseline['main'];assert c.git('rev-parse','midterm-group6-v1')==baseline['tag'];assert c.git('branch','--show-current')=='feature/final-project'
save('final-verification.json',dict(source=source,productDelta=delta,gatewayFixPreserved=True,jar=c.sha(c.D/'app/lan-transfer.jar'),CRC='PASS',resourcesByteExact=True,gitStatus=c.git('status','--porcelain=v1','--untracked-files=all'),staged=c.git('diff','--cached','--name-only'),head=baseline['head'],main=baseline['main'],tag=baseline['tag'],freeBeforeTask=baseline['free'],freeAfter=shutil.disk_usage(R).free))
receipt();checkpoint('cleanup','PASS',removed=len(removed),kept=len(kept));print('Free GiB',shutil.disk_usage(R).free/2**30)
