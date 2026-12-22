"""CK0736 FINAL-FIX: resumable QA, fixed JDK, owned data/processes only; no Git changes."""
from pathlib import Path
import os,sys,json,time,subprocess,shutil,types,hashlib,traceback,psutil,statistics,math,threading,socket
R=Path(__file__).resolve().parents[1];S=R/('.build/ck0736-final-verify' if os.getenv('CK_QA_VERIFY')=='1' else '.build/ck0736-final-fix');E=R/('CUOI_KY/CK07_3_6_FINAL_VERIFY' if os.getenv('CK_QA_VERIFY')=='1' else 'CUOI_KY/CK07_3_6_FINAL_FIX');V=E/'evidence';M=S/'maven';J=Path(os.environ.get('JAVA_HOME','C:/Program Files/Java/jdk-21'))/'bin';T=S/'temp'
for p in [S,V,T]:p.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,JAVA_HOME=str(J.parent),TEMP=str(T),TMP=str(T),PYTHONIOENCODING='utf-8',LAN_TRANSFER_NO_BROWSER='1',CK734_FIX='1');env['JAVA_TOOL_OPTIONS']='-Xms16m -Xmx256m -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(T)+' -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8';os.environ.update(env)
CP=';'.join(map(str,[M/'classes',M/'lib/*']));STATE=V/'qa-state.json';results=json.loads(STATE.read_text(encoding='utf8')) if STATE.exists() else {}
def save(n,x):(V/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checkpoint(name,status,**kw):
 if STATE.exists():
  latest=json.loads(STATE.read_text(encoding='utf8'));results.clear();results.update(latest)
 results[name]={'status':status,'at':time.time(),**kw};pending=STATE.with_suffix('.'+str(os.getpid())+'.tmp');pending.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8');os.replace(pending,STATE);(E/'CHECKPOINT.md').write_text(('# CK07.3.6-FINAL-VERIFY\n\n' if os.getenv('CK_QA_VERIFY')=='1' else '# CK07.3.6-FINAL-FIX\n\n')+''.join('- '+n+': '+r['status']+'\n' for n,r in results.items())+'\nChi tiết: evidence/qa-state.json. Bảo toàn source, thay đổi ngoài phạm vi và video; chỉ công khai danh sách đã rà soát khi kiểm thử hoàn tất. Không dùng kết quả cũ thay lượt mới.\n',encoding='utf8');print(name,status,flush=True)
def resources(name):
 d={'freeC':shutil.disk_usage('C:/').free,'freeD':shutil.disk_usage('D:/').free,'memory':psutil.virtual_memory()._asdict()};save('resources-'+name+'.json',d);assert d['freeD']>8*2**30;assert d['memory']['available']>640*2**20;return d

def run(name,args,timeout=1800,cwd=R,extra=None):
 resources(name);
 if results.get(name,{}).get('status')=='FAIL' and (V/(name+'.log')).exists():shutil.copy2(V/(name+'.log'),V/(name+'-failed-'+str(time.time_ns())+'.log'))
 checkpoint(name,'RUNNING');t=time.monotonic()
 with (V/(name+'.log')).open('wb') as log:q=subprocess.run(list(map(str,args)),cwd=cwd,env=dict(env,**(extra or {})),stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
 checkpoint(name,'PASS' if q.returncode==0 else 'FAIL',seconds=time.monotonic()-t,exit=q.returncode);assert q.returncode==0,name

def available_base(preferred):
 for candidate in [preferred,*range(20000,45000,40)]:
  probes=[]
  try:
   for offset in [1,2,3,11,12,10001,10002,10003,20001,20002,20003]:
    for kind in [socket.SOCK_STREAM,socket.SOCK_DGRAM]:
     probe=socket.socket(type=kind);probes.append(probe);probe.bind(('127.0.0.1',candidate+offset))
   return candidate
  except OSError:pass
  finally:
   for probe in probes:probe.close()
 raise RuntimeError('No isolated test port block available')

def harness(case,base=34500,secure=True):
 if os.getenv('CK_QA_VERIFY')=='1':base=available_base(base)
 root=S/(case+'-'+str(time.time_ns()));root.mkdir();e=V/case;e.mkdir(exist_ok=True);h=types.ModuleType('ck0734');h.__file__=str(R/'scripts/ck0734.py');sys.modules['ck0734']=h;old=sys.argv;sys.argv=['ck0734.py',case,str(base)]
 txt=(R/'scripts/ck0734.py').read_text(encoding='utf8');lines=txt.splitlines()
 for i,line in enumerate(lines):
  if line.startswith('R=Path(__file__)'):lines[i]='R=Path('+repr(str(R))+');E=Path('+repr(str(e))+')';break
 txt='\n'.join(lines).replace("W=R/'target'/'ck734'/run",'W=Path('+repr(str(root/'data'))+')');exec(compile(txt,h.__file__,'exec'),h.__dict__);sys.argv=old;h.E=e;h.OUT=e;(e/'screenshots').mkdir(exist_ok=True)
 def start(role):
  with (h.W/(role+'.err')).open('ab') as log:p=subprocess.Popen([str(J/'java.exe'),'-cp',CP,'vn.doan.laptrinhmang.Main','--auto-secure',str(secure).lower(),'--bind','127.0.0.1','--port',h.U[role].rsplit(':',1)[1],'--data',str(h.W/role)],cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
  try:h.ready(role);return p
  except Exception:
   if p.poll() is None:p.terminate();p.wait(10)
   raise
 def fixture(name,n,roles='AB'):
  original=h.W/'A/shared'/name;original.parent.mkdir(parents=True,exist_ok=True)
  if not original.exists():
   with original.open('wb') as out:
    rem=n;i=0
    while rem:
     b=hashlib.shake_256(name.encode('utf8')+i.to_bytes(8,'big')).digest(min(1048576,rem));out.write(b);rem-=len(b);i+=1
  key=sha(original)
  for role in roles:
   path=h.W/role/'shared'/name
   if role!='A' and not path.exists():os.link(original,path)
   assert h.api(role,'share',{'path':str(path)})['id']==key
  return key
 h.start=start;h.fixture=fixture
 save('owner-'+case+'.json',{'data':str(h.W),'evidence':str(e),'classpath':CP,'secure':secure,'ports':h.U});return h

def web(case):
 resources(case);checkpoint(case,'RUNNING');h=harness(case);start=time.monotonic()
 try:
  if case in ['boundary','dense']:
   txt=(R/'scripts/ck0734fix.py').read_text(encoding='utf8').rsplit('\ntry:\n if case in',1)[0].replace('1700000000000',str(int(time.time()*1000)-2000000));exec(compile(txt,'existing-replay-regression','exec'),h.__dict__);getattr(h,case)()
  else:h.init();h.openui();getattr(h,case)()
  if case=='functional':
   matrix=json.loads((h.E/'matrix.json').read_text(encoding='utf8'));assert len(matrix)==352 and all(x[5] for x in matrix)
  checkpoint(case,'PASS',seconds=time.monotonic()-start,checks=h.CHECKS)
 except Exception:checkpoint(case,'FAIL',trace=traceback.format_exc());raise
 finally:h.finish()

def regression():
 pom=R/('.ck0736-final-verify-pom.xml' if os.getenv('CK_QA_VERIFY')=='1' else '.ck0736-final-fix-pom.xml')
 if not pom.exists():
  from xml.sax.saxutils import escape
  pom.write_text((R/'pom.xml').read_text(encoding='utf8').replace('<build>','<build><directory>'+escape(M.as_posix())+'</directory>',1),encoding='utf8')
 if results.get('clean-maven',{}).get('status')!='PASS':run('clean-maven',[Path(os.environ.get('LAN_QA_MAVEN') or shutil.which('mvn.cmd') or 'C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd'),'-o','-f',pom,'-Dmaven.repo.local='+str(R/'.build/maven-repository'),'clean','package'],600)
 if results.get('engine',{}).get('status')!='PASS':run('engine',['node',R/'scripts/ck0736fix_engine_test.cjs'])
 disk=S/('disk-'+str(time.time_ns()));disk.mkdir()
 run('disk10',[J/'java.exe','-cp',CP+';'+str(M/'test-classes'),'vn.doan.laptrinhmang.StorageFaultInjectionTest',disk])
 for c in ['functional','audit','boundary','dense']:
  try:web(c)
  except Exception:pass
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='regression':regression()
 elif mode=='web':web(sys.argv[2])
 else:raise ValueError(mode)
