"""Delete only this checkpoint's proven temporary roots; preserve all receipts."""
from pathlib import Path
import os,json,time,shutil,psutil,sqlite3,base64,contextlib,hashlib,subprocess,re
R=Path(__file__).resolve().parents[1];S=R/'target/netbeans-validation';E=R/'CUOI_KY/CK07_3_6_NETBEANS';V=E/'evidence';baseline=json.loads((V/'baseline.json').read_text());mode=os.getenv('LAN_NB_CLEANUP_MODE','completed')
protected=S/'stable-final';free=shutil.disk_usage(R).free;receipt=V/('cleanup-'+mode+'.json');rows=[];kept=[];dbs=[];aliases=[]
# Save small reproducible test source; no complete-project/runtime backup.
fixture=V/'fixtures';fixture.mkdir(exist_ok=True)
for p in S.glob('*.java'):shutil.copy2(p,fixture/p.name)
processes=[]
for p in psutil.process_iter(['name','cwd','cmdline']):
 try:
  if (p.info['name'] or '').lower() in ['java.exe','javaw.exe','chrome.exe','python.exe']:processes.append((p.pid,Path(p.info['cwd']).resolve() if p.info['cwd'] else None,' '.join(p.info['cmdline'] or [])))
 except (psutil.Error,OSError):pass

def active(root):return any((cwd and (cwd==root or cwd.is_relative_to(root))) or re.search(re.escape(str(root))+r'(?=[\\/;\s\"]|$)',args,re.I) is not None for pid,cwd,args in processes)
def save():receipt.write_text(json.dumps({'mode':mode,'beforeFree':free,'afterFree':shutil.disk_usage(R).free,'removed':rows,'kept':kept,'aliasesRemoved':aliases,'sqliteQuickChecks':dbs},ensure_ascii=False,indent=2),encoding='utf8')
def remove(root,why):
 if not root.exists():return
 root=root.absolute();real=root.resolve();assert real.is_relative_to((R/'target').resolve()) and real!=(R/'target').resolve()
 if root.is_symlink() or root.is_junction() or active(real):kept.append({'path':str(root),'why':'active or reparse root'});save();return
 assert not subprocess.check_output(['git','ls-files','--',str(root.relative_to(R))],cwd=R).strip()
 for dp,dn,fn in os.walk(root,followlinks=False):
  if any((Path(dp)/n).lstat().st_file_attributes&1024 for n in dn+fn):kept.append({'path':str(root),'why':'reparse descendant'});save();return
 # Share references outside this owned sandbox mean possible manual/private data: keep it.
 for manifest in root.rglob('shares.txt'):
  for line in manifest.read_text(encoding='utf8').splitlines():
   if not line:continue
   try:source=Path(base64.b64decode(line).decode('utf8')).resolve()
   except Exception:kept.append({'path':str(root),'why':'unrecognized shares format'});save();return
   if not source.is_relative_to(real):kept.append({'path':str(root),'why':'foreign/manual share reference'});save();return
 for db in root.rglob('*.db'):
  try:
   with contextlib.closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as con:check=con.execute('pragma quick_check').fetchone()[0]
   dbs.append({'root':root.name,'name':db.name,'result':check});assert check=='ok'
  except sqlite3.Error as e:kept.append({'path':str(root),'why':'SQLite audit '+type(e).__name__});save();return
 for err in root.rglob('*.err'):
  if err.stat().st_size:
   dest=V/'sandbox-stderr'/root.name/err.relative_to(root);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(err,dest)
 # Remove only junction aliases whose exact existing targets are descendants of this owner root.
 for parent in [Path(os.environ['TEMP']),Path(os.environ.get('PUBLIC','C:/Users/Public'))/'Documents']:
  for private in parent.glob('LANTransferProRuntime-*'):
   if not private.is_dir() or private.is_symlink() or private.is_junction():continue
   for alias in private.iterdir():
    if alias.is_junction():
     target=alias.resolve()
     if target==real or target.is_relative_to(real):
      assert target.exists() and alias.resolve()==target;os.rmdir(alias);assert target.exists();aliases.append({'alias':str(alias),'target':str(target)})
 count=0;logical=0
 for dp,dn,fn in os.walk(root):
  for n in fn:count+=1;logical+=(Path(dp)/n).stat().st_size
 try:shutil.rmtree(root);rows.append({'path':str(root),'files':count,'logicalBytes':logical,'reason':why})
 except PermissionError:kept.append({'path':str(root),'why':'locked or ACL; not forced'})
 save()
whitelist=['stable','functional','fast','audit','audit-r2','tour','boundary','dense','extra','extra-r2','screens','record','component','maven-run','maven-run-final','rapid-run','cancel-with-node','paths','paths-final','maven-path-fixtures','storage','portable-contract','bootstrap-smoke','maven','record-shot2','gallery-profile']
if mode=='final':
 assert json.loads((V/'stable-final/status.json').read_text())['status']=='PASS'
 assert json.loads((V/'stable-final/receipt.json').read_text())['seconds']>=1800
 whitelist.append('stable-final')
for name in whitelist:remove(S/name,'Owned automated sandbox, receipts/independent hashes/images retained')
# Unit test directories are accepted only by exact paths emitted in this run's Maven logs.
import re
allowed=set()
for log in V.glob('maven*.log'):
 raw=log.read_bytes();text=raw.decode('utf16') if raw.startswith(b'\xff\xfe') else raw.decode('utf8',errors='replace')
 for path in re.findall(r'D:\\DoAnLapTrinhMang\\target\\([A-Za-z0-9_-]+)',text):
  p=R/'target'/path
  if p.is_dir() and p.stat().st_ctime>=baseline['epoch']-2 and re.fullmatch(r'(integration|network-extension|security-lifecycle|optimization|deployment|observability|acceptance|ck02-test|ck03-unit|ck032-unit|ck04-live|ck064-identity|desktop-entry-test|ck06-final-connection)[-_].*',p.name):allowed.add(p)
for p in sorted(allowed):remove(p,'Exact new Java test root named in current Maven log')
save();print('Removed',len(rows),'roots; kept',len(kept),'free GiB',shutil.disk_usage(R).free/2**30)
