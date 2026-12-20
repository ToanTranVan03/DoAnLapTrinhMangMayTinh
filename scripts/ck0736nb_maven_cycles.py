from pathlib import Path
import os,subprocess,time,json,psutil,socket,traceback,atexit
R=Path(__file__).resolve().parents[1];V=R/'CUOI_KY/CK07_3_6_NETBEANS/evidence';S=R/'target/netbeans-validation';root=S/'maven-run-final';root.mkdir(exist_ok=True)
J=Path('C:/Program Files/Java/jdk-22');env=dict(os.environ,JAVA_HOME=str(J),LAN_TRANSFER_TEST_BASE='32330',LAN_TRANSFER_NO_BROWSER='1')
MVN='C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd';results=[]
pom=R/'.ck0736-netbeans-final-pom.xml'
expected=(R/'pom.xml').read_text(encoding='utf8').replace('<build>','<build><directory>'+str(S/'maven-final').replace('\\','/')+'</directory>',1)
if not pom.exists():
 pom.write_text(expected,encoding='utf8')
 def drop_own_pom():
  if pom.exists() and pom.read_text(encoding='utf8')==expected:pom.unlink()
 atexit.register(drop_own_pom)
else:assert pom.read_text(encoding='utf8')==expected,'Existing temporary POM differs; preserve it'

def owned():
 out=[]
 for p in psutil.process_iter(['cmdline']):
  try:
   args=p.info['cmdline'] or []
   if 'vn.doan.laptrinhmang.DesktopMain' in args and '-Dlan.transfer.dev.root='+str(root) in args:out.append(p)
  except psutil.Error:pass
 return out
def until(fn,n=35):
 end=time.monotonic()+n
 while time.monotonic()<end:
  x=fn()
  if x:return x
  time.sleep(.1)
 raise TimeoutError('condition')
# Keep the existing project node untouched; only this process has the unique test root VM arg.
for cycle in range(10):
 log=(V/f'maven-run-{cycle}.log').open('wb')
 args=[MVN,'-o','-f',str(R/'.ck0736-netbeans-final-pom.xml'),'-PRunSourceA','-Dlan.launcher.root='+str(root),'-Dexec.mainClass=vn.doan.laptrinhmang.DesktopMain','-Dexec.appArgs=','process-classes','org.codehaus.mojo:exec-maven-plugin:3.1.0:exec']
 p=subprocess.Popen(args,cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
 try:
  child=until(lambda:owned());assert len(child)==1;child=child[0]
  until(lambda:(root/'state/ui.lock').exists());time.sleep(.6);assert child.is_running()
  for port in (32331,32332,32333):
   with socket.socket() as s:assert s.connect_ex(('127.0.0.1',port))!=0,'Auto-started a node'
  if cycle==0:
   # A second Run Project must focus the existing UI and terminate, not open a second window.
   with (V/'maven-duplicate.log').open('wb') as log2:
    duplicate=subprocess.run(args,cwd=R,env=env,stdout=log2,stderr=subprocess.STDOUT,timeout=45)
   assert duplicate.returncode==0 and len(owned())==1
  # Simulate cancellation of the exact exec child, not the user's Maven/Java tree.
  bootstrap=child.parent();assert bootstrap and bootstrap.name().lower()=='powershell.exe';bootstrap.terminate();bootstrap.wait(10);child.wait(10);p.wait(20)
  results.append({'cycle':cycle,'status':'PASS','childPid':child.pid,'cancellationExit':p.returncode,'noAutoNodes':True})
 except Exception:
  results.append({'cycle':cycle,'status':'FAIL','trace':traceback.format_exc()});raise
 finally:
  for q in owned():q.terminate();q.wait(10)
  if p.poll() is None:p.terminate();p.wait(10)
  log.close();(V/'maven-run-cycles.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
 print(cycle,'PASS',flush=True)
