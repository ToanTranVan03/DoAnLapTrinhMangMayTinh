"""CK07.3.6: resumable local-only product validation; no publishing/packaging."""
from pathlib import Path
import os,sys,json,time,hashlib,subprocess,shutil,traceback,csv,re,psutil,zipfile
R=Path(__file__).resolve().parents[1]
E=R/'CUOI_KY/CK07_3_6_SYSTEM_VALIDATION';E.mkdir(exist_ok=True)
V=E/'evidence';V.mkdir(exist_ok=True)
S=R/'target/ck0736';S.mkdir(parents=True,exist_ok=True)
D=R/'target/CK0736 Launcher'
J=Path('C:/Program Files/Java/jdk-21/bin')
ENV=dict(os.environ,JAVA_HOME=str(J.parent),LAN_TRANSFER_TEST_BASE='32230',LAN_TRANSFER_NO_BROWSER='1',CK734_FIX='1')
def save(name,value):
 p=V/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def source():
 paths=list((R/'src').rglob('*'))+list((R/'tools/portable-final').rglob('*'))+[R/'pom.xml',R/'build.ps1',R/'nbactions.xml']
 return {str(p.relative_to(R)):sha(p) for p in paths if p.is_file()}
def checkpoint(task,status,**kw):
 p=V/'progress.json';v=json.loads(p.read_text(encoding='utf8')) if p.exists() else {}
 v[task]=dict(status=status,updated=time.strftime('%Y-%m-%dT%H:%M:%S%z'),**kw);save('progress.json',v)
 (E/'CK07_3_6_PROGRESS.md').write_text('# CK07.3.6 – Tiến độ kiểm thử\n\n'+ '\n'.join('- **'+k+'**: '+x['status']+'; '+x['updated'] for k,x in v.items())+'\n\nKhông dùng kết quả CK07.3.5 làm PASS mới. Chi tiết và tiến trình tại evidence/progress.json.\n',encoding='utf8')
 print(task,status,flush=True)
def command(args,log,cwd=R,timeout=300,env=None):
 with (V/log).open('ab') as out:
  q=subprocess.run([str(x) for x in args],cwd=cwd,env=env or ENV,stdout=out,stderr=subprocess.STDOUT,timeout=timeout)
 if q.returncode:raise RuntimeError(f'{log}: exit {q.returncode}')
def git(*args):return subprocess.check_output(['git',*args],cwd=R).decode('utf8',errors='replace').strip()
def optional_ref(ref):
 q=subprocess.run(['git','rev-parse','--verify','--quiet',ref],cwd=R,capture_output=True,text=True)
 return q.stdout.strip() if q.returncode==0 else None

def setup():
 if not (V/'baseline.json').exists():
  save('baseline.json',dict(epoch=time.time(),source=source(),branch=git('branch','--show-current'),head=git('rev-parse','HEAD'),main=optional_ref('refs/heads/main') or optional_ref('refs/remotes/origin/main'),tag=optional_ref('refs/tags/midterm-group6-v1'),status=git('status','--porcelain=v1','--untracked-files=all'),worktrees=git('worktree','list'),free=shutil.disk_usage(R).free,targetChildren=[p.name for p in (R/'target').iterdir()],processes=[{'pid':p.pid,'name':p.info['name']} for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower() in ['java.exe','javaw.exe','chrome.exe']]))
  requirements=Path(os.environ.get('LAN_TRANSFER_TEST_REQUIREMENTS',str(R/'docs/QA_REQUIREMENTS_CK0736.md'))).read_text(encoding='utf-8-sig')
  rows=[];group='';section='';i=0
  for line in requirements.splitlines():
   if line.startswith('PHẦN '):group=line
   if re.match(r'6\.\d+\.',line):section=line
   if line.startswith('- '):
    i+=1;rows.append(dict(testId=f'CK736-R{i:04}',group=group,section=section,objective=line[2:].rstrip('.'),initial='Sandbox độc lập; source baseline SHA-256',data='Theo nhóm kiểm thử',steps='Chưa thực hiện',expected=line[2:],actual='',status='NOT RUN',evidence='',issue='',retest='',artifact='evidence/baseline.json',unit='requirement',origin='new'))
  with (E/'02_MA_TRAN_KIEM_THU.csv').open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 checkpoint('baseline','PASS',free=shutil.disk_usage(R).free)
def build():
 checkpoint('build','RUNNING')
 # Source POM untouched; absolute output path is set only in a temporary POM at root.
 text=(R/'pom.xml').read_text(encoding='utf8');temp=R/'.ck0736-pom.xml'
 assert not temp.exists();text=text.replace('<build>','<build><directory>'+str(S/'maven').replace('\\','/')+'</directory>',1)
 temp.write_text(text,encoding='utf8')
 try:

  if not ((S/'maven/lan-transfer.jar').exists() and 'BUILD SUCCESS' in (V/'maven.log').read_text(errors='replace')):
   command(['C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd','-o','-f',temp,'clean','package'], 'maven.log',timeout=600)
 finally:temp.unlink(missing_ok=True)
 rows=[]
 # exec plugin covers baseline tests, run disk fault separately.
 (S/'storage').mkdir(exist_ok=True)
 command([J/'java.exe','-cp',str(S/'maven/classes')+';'+str(S/'maven/test-classes')+';'+str(S/'maven/lib/*'),'vn.doan.laptrinhmang.StorageFaultInjectionTest',S/'storage'],'storage-retest.log',timeout=120)
 log=(V/'maven.log').read_text(encoding='utf8',errors='replace')
 assert 'BUILD SUCCESS' in log
 with zipfile.ZipFile(S/'maven/lan-transfer.jar') as z:
  assert z.testzip() is None
  for p in (R/'src/main/resources').rglob('*'):
   if p.is_file():assert z.read(str(p.relative_to(R/'src/main/resources')).replace('\\','/'))==p.read_bytes(),str(p)
 save('build.json',dict(status='PASS',jar=sha(S/'maven/lan-transfer.jar'),frontendByteExact=True,java=21,offline=True,source=source()))
 # Existing root classes are used by older harnesses, refresh from same clean source only.
 for folder in ['classes','test-classes','lib']:
  shutil.copytree(S/'maven'/folder,R/'target'/folder,dirs_exist_ok=True)
 if D.exists():raise RuntimeError('CK0736 trial already exists; do not overwrite')
 original=R/'target/CK0735 Launcher'
 for path in original.rglob('*'):
  rel=path.relative_to(original)
  if rel.parts[0] not in ['runtime','app','scripts','docs']:continue
  dest=D/rel
  if path.is_dir():dest.mkdir(parents=True,exist_ok=True)
  elif path.is_file():
   dest.parent.mkdir(parents=True,exist_ok=True)
   if rel.parts[0]=='runtime':os.link(path,dest)
   else:shutil.copy2(path,dest)
 for p in (S/'maven').glob('lan-transfer.jar'):shutil.copy2(p,D/'app/lan-transfer.jar')
 shutil.copytree(S/'maven/lib',D/'app/lib',dirs_exist_ok=True)
 shutil.copy2(R/'tools/portable-final/RUN.ps1',D/'scripts/RUN.ps1')
 (D/'classes').mkdir(exist_ok=True)
 command([J/'javac.exe','--release','21','-encoding','UTF-8','-d',D/'classes',R/'tools/portable-final/Launcher.java',*list((R/'tools/portable-final/tests').glob('*.java'))],'launcher-compile.log',timeout=120)
 with zipfile.ZipFile(D/'app/launcher.jar','w') as z:
  z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\nMain-Class: Launcher\n\n')
  for p in (D/'classes').glob('Launcher*.class'):
   if p.name=='Launcher.class' or p.name.startswith('Launcher$'):z.write(p,p.name)
 updateManifest()
 for n,a in [('START_TEST','menu'),('STOP_TEST','stop-all')]:
  (D/(n+'.bat')).write_bytes(('@echo off\r\nsetlocal\r\nset "LAN_TRANSFER_TEST_BASE=32230"\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\\RUN.ps1" -Action '+a+'\r\nif errorlevel 1 pause\r\n').encode('ascii'))
 shutil.copy2(D/'START_TEST.bat',D/'START.bat');shutil.copy2(D/'STOP_TEST.bat',D/'STOP.bat')
 checkpoint('build','PASS',artifact=str(D),jar=sha(D/'app/lan-transfer.jar'))
def updateManifest():
 p=D/'app/SHA256SUMS.txt';lines=p.read_text().splitlines();p.write_text('\n'.join(sha(D/x.split('  ',1)[1])+'  '+x.split('  ',1)[1] for x in lines if x.strip())+'\n')
def harness(case,port):
 sys.argv=['ck0734.py',case,str(port)];os.environ['CK734_FIX']='1'
 import ck0734 as h
 suffix='-final' if os.getenv('CK0736_PHASE')=='final' else ''
 old=h.E;h.E=V/('web-'+case+suffix);h.E.mkdir(exist_ok=True);h.OUT=h.E;(h.E/'screenshots').mkdir(exist_ok=True)
 if old.exists() and not any(old.iterdir()):old.rmdir()
 save('owner-'+case+suffix+'.json',dict(sandbox=str(h.W),ports=h.U))
 return h

def web(case):
 h=harness(case,32330)
 try:
  if case in ['boundary','dense']:
   txt=(R/'scripts/ck0734fix.py').read_text(encoding='utf8');txt=txt.rsplit('\ntry:\n if case in',1)[0]
   exec(compile(txt,'ck0734fix.py','exec'),h.__dict__)
   h.boundary() if case=='boundary' else h.dense()
  else:h.init();h.openui();getattr(h,case)()
  h.save('receipt.json',dict(status='PASS',checks=h.CHECKS,source=source()))
 finally:h.finish()
 checkpoint('web-'+case+('-final' if os.getenv('CK0736_PHASE')=='final' else ''),'PASS')
if __name__=='__main__':
 task=sys.argv[1]
 try:
  if task=='setup':setup()
  elif task=='build':build()
  elif task=='web':web(sys.argv[2])
  else:raise ValueError(task)
 except Exception:
  checkpoint(task,'FAIL',trace=traceback.format_exc());raise
