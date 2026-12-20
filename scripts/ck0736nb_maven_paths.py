from pathlib import Path
import os,subprocess,psutil,time,json,shutil
R=Path(__file__).resolve().parents[1];S=R/'target/netbeans-validation';V=R/'CUOI_KY/CK07_3_6_NETBEANS/evidence';results=[];env=dict(os.environ,JAVA_HOME='C:/Program Files/Java/jdk-22',LAN_TRANSFER_TEST_BASE='32430',LAN_TRANSFER_NO_BROWSER='1')
for i,name in enumerate(['Maven Run Space','Đồ án lập trình mạng/Nhóm 6 HUTECH (Final)']):
 root=S/'maven-path-fixtures'/name;root.mkdir(parents=True,exist_ok=True)
 for source in [R/'pom.xml',*list((R/'src/main').rglob('*')),*list((R/'tools/portable-final').glob('*'))]:
  if not source.is_file():continue
  dest=root/source.relative_to(R);dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():os.link(source,dest)
 log=(V/f'maven-path-{i}.log').open('wb');cmd=['C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd','-o','-PRunSourceA','process-classes','org.codehaus.mojo:exec-maven-plugin:3.1.0:exec'];p=subprocess.Popen(cmd,cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT)
 try:
  deadline=time.monotonic()+50;child=None
  while time.monotonic()<deadline:
   for q in psutil.Process(p.pid).children(recursive=True):
    try:
     if 'vn.doan.laptrinhmang.DesktopMain' in (q.cmdline() or []):child=q;break
    except psutil.Error:pass
   if child and (root/'target/desktop/state/ui.lock').exists():break
   if p.poll() is not None:raise RuntimeError('Maven exited '+str(p.returncode))
   time.sleep(.1)
  assert child and child.is_running() and (root/'target/desktop/state/ui.lock').exists()
  time.sleep(.8);assert child.is_running()
  bootstrap=child.parent();assert bootstrap and bootstrap.name().lower()=='powershell.exe';bootstrap.terminate();bootstrap.wait(10);child.wait(10);p.wait(20)
  results.append({'case':name,'status':'PASS','maven':'actual current POM process-classes exec:exec, profile RunSourceA','sourceLayout':'minimal hardlinked source fixture under target, no runtime/project/worktree copy','compiledDesktopMain':(root/'target/classes/vn/doan/laptrinhmang/DesktopMain.class').exists(),'gui':'actual Swing JVM from Maven; no native NetBeans GUI operation'})
 finally:
  if p.poll() is None:
   for q in psutil.Process(p.pid).children(recursive=True):
    try:q.terminate();q.wait(8)
    except psutil.Error:pass
   p.terminate();p.wait(8)
  log.close();(V/'maven-source-paths.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
 print(name,'PASS',flush=True)
