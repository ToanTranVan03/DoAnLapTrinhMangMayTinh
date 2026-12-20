"""CK0736 Recovery Final: isolated, resumable QA of restored original source."""
from pathlib import Path
import os,sys,json,time,subprocess,hashlib,shutil,traceback,re,psutil,zipfile
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3_6_RECOVERY_FINAL';V=E/'evidence';S=R/'target/recovery-final';M=S/os.getenv('RECOVERY_MAVEN_DIR','maven-fixed');J=Path('C:/Program Files/Java/jdk-21/bin');BASE_ENV=dict(os.environ,JAVA_HOME=str(J.parent),JAVA_TOOL_OPTIONS='-Xms16m -Xmx256m -XX:+UseSerialGC -XX:CompressedClassSpaceSize=32m -XX:ActiveProcessorCount=2 -XX:ReservedCodeCacheSize=64m -Djava.io.tmpdir='+str(S/'temp')+' -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8',PYTHONIOENCODING='utf-8',PYTHONPATH=str(R/'scripts'),TEMP=str(S/'temp'),TMP=str(S/'temp'),LAN_TRANSFER_NO_BROWSER='1')
for p in [E,V,S,S/'temp']:p.mkdir(exist_ok=True)
def save(n,v):
 p=V/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def commit_available():
 import ctypes
 class Memory(ctypes.Structure):
  _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong),*[(n,ctypes.c_ulonglong) for n in ['totalPhysical','availablePhysical','commitLimit','availableCommit','totalVirtual','availableVirtual','extended']]]
 m=Memory();m.length=ctypes.sizeof(m)
 if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):raise OSError('GlobalMemoryStatusEx failed')
 return m.availableCommit
def product():return {r:sha(R/r) for r in json.loads((V/'baseline-recovered-108.json').read_text(encoding='utf8'))['source']}
def run(name,args,timeout=600):
 start=time.time();save('resources-before-'+name+'.json',{'freeC':shutil.disk_usage('C:/').free,'freeD':shutil.disk_usage(R).free,'memory':psutil.virtual_memory()._asdict(),'commitAvailable':commit_available(),'TEMP':BASE_ENV['TEMP'],'TMP':BASE_ENV['TMP'],'JAVA_TOOL_OPTIONS':BASE_ENV['JAVA_TOOL_OPTIONS'],'sequential':True});save('running-'+name+'.json',{'at':start,'args':[str(x) for x in args],'source':product()})
 with (V/(name+'.log')).open('wb') as out:
  q=subprocess.run([str(x) for x in args],cwd=R,env=BASE_ENV,stdout=out,stderr=subprocess.STDOUT,timeout=timeout)
 result={'id':name,'status':'PASS' if q.returncode==0 else 'FAIL','exit':q.returncode,'seconds':time.time()-start,'source':product(),'freeC':shutil.disk_usage('C:/').free,'freeD':shutil.disk_usage(R).free};save('result-'+name+'.json',result);print(name,result['status'],round(result['seconds'],1),flush=True);return result

def wrapper(name):
 text=(R/'scripts'/name).read_text(encoding='utf-8-sig');lines=text.splitlines();prefix=f"R=Path({str(R)!r});E=Path({str(E)!r});V=E/'evidence';S=R/'target/recovery-final';J=Path('C:/Program Files/Java/jdk-21/bin');M=S/os.getenv('RECOVERY_MAVEN_DIR','maven-fixed')"
 for i,line in enumerate(lines):
  if line.startswith('R=Path(__file__)'):
   extra=''
   if name=='ck0736nb_maven_cycles.py':extra=";root=S/'maven-run-final';root.mkdir(exist_ok=True)"
   elif name=='ck0736nb_paths.py':extra=';rows=[];base=34330'
   lines[i]=prefix+extra;break
 else:raise ValueError('No explicit root mapping '+name)
 text='\n'.join(lines)+'\n'
 if name=='ck0736nb_validate.py':
  marker="   source=source.replace('  if i==26:',"
  inject="   source=source.replace(\"  if sec>760 and 'third' not in actions:\",\"  if sec>760 and 'third' not in actions:\\n   api('R','settings',{'scheduler':'rarest-first','downloadLimitKiB':'1024'})\")\n"
  assert marker in text;text=text.replace(marker,inject+marker,1)
 if name=='ck0736nb_validate.py' and os.getenv('RECOVERY_CLASS_OVERLAY'):
  text=text.replace("CP=str(M/'classes')","CP=os.environ['RECOVERY_CLASS_OVERLAY']+';'+str(M/'classes')",1)
 if name=='ck0736nb_validate.py':
  fixture="""import ck0734 as h
# Deterministic synthetic fixtures, streamed in1MiB blocks to bound Python RAM.
def bounded_fixture(name,n,roles='AB'):
 original=h.W/'A'/'shared'/name
 with original.open('wb') as out:
  remaining=n;counter=0
  while remaining:
   block=hashlib.shake_256(name.encode('utf8')+counter.to_bytes(8,'big')).digest(min(1048576,remaining));out.write(block);remaining-=len(block);counter+=1
 expected=h.digest(original)
 for role in roles:
  path=h.W/role/'shared'/name
  if role!='A' and not path.exists():os.link(original,path)
  assert h.api(role,'share',{'path':str(path)})['id']==expected
 return expected
h.fixture=bounded_fixture
"""
  text=text.replace('import ck0734 as h\n',fixture,1)
  if os.getenv('CK_REPLAY_DIAG')=='1':
   diag="""  import threading
  old_request=h.request
  def diagnosed_request(*args,**kwargs):
   def capture():
    pid=h.proc['R'].pid;stamp=str(time.time_ns());diagnostic_env=dict(os.environ,JAVA_TOOL_OPTIONS='-Xmx64m -XX:+UseSerialGC -Djava.io.tmpdir='+str(S/'temp'))
    try:
     for command,filename in [(['Thread.dump_to_file','-format=json',str(h.E/('threads-'+stamp+'.json'))],'dump-'+stamp+'.log'),(['Thread.print','-l'],'platform-'+stamp+'.log')]:
      with (h.E/filename).open('wb') as out:subprocess.run([str(J/'jcmd.exe'),str(pid),*command],env=diagnostic_env,stdout=out,stderr=subprocess.STDOUT,timeout=12)
    except Exception:save('diagnostic-error.json',{'trace':traceback.format_exc()})
   timer=threading.Timer(4,capture);timer.start()
   try:return old_request(*args,**kwargs)
   finally:timer.cancel();timer.join(30)
  h.request=diagnosed_request
"""
   text=text.replace("  (h.boundary if case=='boundary' else h.dense)()",diag+"  (h.boundary if case=='boundary' else h.dense)()",1)
 if name=='ck0736nb_maven_cycles.py':
  text=text.replace("for p in psutil.process_iter(['cmdline']):","for p in psutil.process_iter(['name']):").replace("   args=p.info['cmdline'] or []","   if (p.info['name'] or '').lower() not in ['java.exe','javaw.exe']:continue\n   args=p.cmdline()")
 text=text.replace('.ck0736-netbeans-final-pom.xml','.ck0736-recovery-cycles-pom.xml');dest=E/'harness'/name;dest.parent.mkdir(exist_ok=True);dest.write_text(text,encoding='utf8');return dest

def web(case,port=30330):
 code=wrapper('ck0736nb_validate.py');env=dict(BASE_ENV);env['LAN_NB_CASE_SUFFIX']=os.getenv('LAN_NB_CASE_SUFFIX','-recovery');subprocess.run([sys.executable,'-u',str(code),case,str(port)],cwd=R,env=env,check=True)

def component():
 cp=str(M/'classes')+';'+str(R/'target/desktop-classes')+';'+str(M/'lib/*');out=S/'component';out.mkdir(exist_ok=True);src=E/'harness/ComponentLifecycle.java'
 # This is the pre-existing component harness, not native desktop automation.
 subprocess.run([str(J/'javac.exe'),'--release','21','-encoding','UTF-8','-cp',cp,'-d',str(out),str(src)],cwd=R,env=BASE_ENV,check=True)
 env=dict(BASE_ENV,LAN_TRANSFER_TEST_BASE='30380');subprocess.run([str(J/'java.exe'),'-Dlan.transfer.dev.bind=127.0.0.1','-Dlan.transfer.dev.root='+str(S/'launcher-components'),'-cp',cp+';'+str(out),'ComponentLifecycle',str(V/'launcher-images')],cwd=R,env=env,check=True)

def cleanup_case(case):
 root=S/(case+'-recovery')/'data'
 if not root.exists():return
 safe_delete(root,'fresh-'+case)

def safe_delete(root,tag):
 assert root.resolve().is_relative_to(S.resolve()) and root!=S
 for p in [root,*root.parents]:
  if p==S.parent:break
  assert not p.is_symlink() and not os.path.isjunction(p)
 for p in psutil.process_iter(['cwd','cmdline']):
  try:
   if (p.info['cwd'] or '').lower().startswith(str(root).lower()) or any(str(root).lower() in a.lower() for a in p.info['cmdline'] or []):raise RuntimeError('Active sandbox '+str(p.pid))
  except (psutil.NoSuchProcess,psutil.AccessDenied):pass
 rows=[];ids={}
 for rt,ds,fs in os.walk(root):
  for n in ds:assert not (Path(rt)/n).is_symlink() and not os.path.isjunction(Path(rt)/n)
  for n in fs:
   p=Path(rt)/n;st=p.stat();ids[(st.st_dev,st.st_ino)]=st.st_size;rows.append({'path':str(p.relative_to(R)),'bytes':st.st_size,'sha256':sha(p),'fileId':[st.st_dev,st.st_ino]})
 save('cleanup/'+tag+'.json',{'files':rows,'logical':sum(x['bytes'] for x in rows),'uniqueContentBytes':sum(ids.values())});shutil.rmtree(root)

def chain():
 tasks=[('storage', [J/'java.exe','-cp',str(M/'classes')+';'+str(M/'test-classes')+';'+str(M/'lib/*'),'vn.doan.laptrinhmang.StorageFaultInjectionTest',S/'storage'],120),('engine',['node','scripts/ck0736fix_engine_test.cjs'],30),('cli10',[sys.executable,__file__,'cli10'],600),('component',[sys.executable,__file__,'component'],1200),('unicode',[sys.executable,__file__,'unicode'],900)]
 (S/'storage').mkdir(exist_ok=True)
 for case in ['functional','audit','geometry','fast','deep','record','tour','boundary','dense','extra']:tasks.append(('web-'+case,[sys.executable,__file__,'web',case,'31330'],1200))
 for name,args,timeout in tasks:
  time.sleep(2) # Let the previous owned JVM exit before the next capacity check.
  p=V/('result-'+name+'.json')
  if p.exists() and json.loads(p.read_text(encoding='utf8')).get('status')=='PASS':continue
  if shutil.disk_usage('C:/').free<128*2**20 or shutil.disk_usage(R).free<4*2**30 or (psutil.virtual_memory().available<256*2**20 or commit_available()<1536*2**20):save('result-'+name+'.json',{'id':name,'status':'BLOCKED','reason':'Emergency guard: C<128MiB, D<4GiB, available RAM<256MiB or Windows available commit<1536MiB; all QA temp on D','freeC':shutil.disk_usage('C:/').free,'freeD':shutil.disk_usage(R).free,'availableRAM':psutil.virtual_memory().available,'availableCommit':commit_available()});continue
  try:result=run(name,args,timeout)
  except Exception:save('result-'+name+'.json',{'id':name,'status':'FAIL','trace':traceback.format_exc()});continue
  if name.startswith('web-'):
   try:cleanup_case(name[4:])
   except Exception:save('cleanup-error-'+name+'.json',{'trace':traceback.format_exc()})
 save('chain-complete.json',{'at':time.time(),'results':[json.loads(p.read_text(encoding='utf8')) for p in V.glob('result-*.json')]})
if __name__=='__main__':
 sys.path.insert(0,str(R/'scripts'));os.environ.update(BASE_ENV);task=sys.argv[1]
 if task=='web':web(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 30330)
 elif task=='cli10':subprocess.run([sys.executable,str(wrapper('ck0736nb_maven_cycles.py'))],cwd=R,env=dict(BASE_ENV,JAVA_TOOL_OPTIONS=BASE_ENV['JAVA_TOOL_OPTIONS'].replace('-Xmx256m','-Xmx128m')),check=True)
 elif task=='unicode':subprocess.run([sys.executable,str(wrapper('ck0736nb_paths.py'))],cwd=R,env=BASE_ENV,check=True)
 elif task=='component':component()
 elif task=='chain':chain()
 else:raise ValueError(task)
