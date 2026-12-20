"""Sequential isolated Maven and reusable QA groups for Launcher Final."""
from pathlib import Path
import os,sys,time,json,subprocess,shutil,types,traceback,psutil
R=Path(__file__).resolve().parents[1];S=R/'target/launcher-final';V=R/'CUOI_KY/CK07_3_6_LAUNCHER_FINAL/evidence';M=S/'current';J=Path('C:/Program Files/Java/jdk-21/bin');T=S/'temp';T.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,TEMP=str(T),TMP=str(T),JAVA_HOME=str(J.parent),PYTHONIOENCODING='utf-8',LAN_TRANSFER_NO_BROWSER='1')
env['JAVA_TOOL_OPTIONS']='-Xms16m -Xmx256m -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(T)+' -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8'
os.environ.update(env)
def run(name,args,cwd=R,timeout=1200):
 assert shutil.disk_usage('D:/').free>8*2**30
 start=time.monotonic()
 with (V/(name+'.log')).open('wb') as out:q=subprocess.run(list(map(str,args)),cwd=cwd,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=timeout)
 row={'status':'PASS' if q.returncode==0 else 'FAIL','exit':q.returncode,'seconds':time.monotonic()-start};(V/(name+'-result.json')).write_text(json.dumps(row,indent=2),encoding='utf8');print(name,row,flush=True);assert q.returncode==0,name
mode=sys.argv[1]
(V/('resources-before-'+mode+'.json')).write_text(json.dumps({'freeD':shutil.disk_usage('D:/').free,'memory':psutil.virtual_memory()._asdict(),'sequential':True}),encoding='utf8')
assert psutil.virtual_memory().available>768*2**20,'Insufficient available RAM for this owned test group'
if mode=='maven':
 pom=R/'.launcher-final-test-pom.xml';assert not pom.exists()
 text=(R/'pom.xml').read_text(encoding='utf8').replace('<build>','<build><directory>'+M.as_posix()+'</directory>',1);pom.write_text(text,encoding='utf8')
 try:run('final-java',[Path('C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd'),'-f',pom,'-Dmaven.repo.local='+str(R/'.build/maven-repository'),'clean','package'])
 finally:pom.unlink()
elif mode=='component':
 fixture=S/'component-project';(fixture/'tools/portable-final').mkdir(parents=True,exist_ok=True)
 for n in ['pom.xml','tools/portable-final/Launcher.java','tools/portable-final/HUONG_DAN_NHANH.html']:shutil.copy2(R/n,fixture/n)
 CP=';'.join(map(str,[S/'launcher-classes',M/'classes',M/'lib/*']))
 env['LAN_TRANSFER_TEST_BASE']='33800'
 run('component74',[J/'java.exe','-Dlan.transfer.test=true','-Dlan.transfer.test.hidden=true','-Dlan.transfer.dev.root='+str(S/'component-data'),'-Dlan.transfer.dev.bind=127.0.0.1','-cp',CP,'ComponentLifecycle',V/'component-images'],fixture,1500)
elif mode=='web':
 text=(R/'scripts/verify_source_tree.py').read_text(encoding='utf8');text=text.replace("S=R/'target/git-source-verify'","S=R/'target/launcher-final/web-checks'");text=text.replace("CP=str(R/'target/classes')+';'+str(R/'target/lib/*')","CP=str(R/'target/launcher-final/current/classes')+';'+str(R/'target/launcher-final/current/lib/*')")
 module=types.ModuleType('launcher_final_web');module.__file__=str(R/'scripts/verify_source_tree.py');sys.argv=[module.__file__,'--mode','full','--base','33900','--cases',sys.argv[2] if len(sys.argv)>2 else 'functional,audit,boundary,dense,catalog']
 try:exec(compile(text,module.__file__,'exec'),module.__dict__)
 finally:
  owned=S/'web-checks';dest=V/'web-checks';dest.mkdir(exist_ok=True)
  # Preserve receipts and screenshots, exclude generated data and personal material.
  for folder in owned.glob('*/evidence'):
   target=dest/folder.parent.name;shutil.copytree(folder,target,dirs_exist_ok=True)
  if (owned/'evidence').exists():shutil.copytree(owned/'evidence',dest/'group',dirs_exist_ok=True)
elif mode=='paths':
 text=(R/'scripts/ck0736nb_paths.py').read_text(encoding='utf8');lines=text.splitlines()
 for i,line in enumerate(lines):
  if line.startswith('R=Path(__file__)'):lines[i]="R=Path("+repr(str(R))+ ");S=R/'target/launcher-final';V=R/'CUOI_KY/CK07_3_6_LAUNCHER_FINAL/evidence';J=Path('C:/Program Files/Java/jdk-21/bin');M=S/'current';rows=[];base=34100";break
 for i,line in enumerate(lines):
  if line.startswith('names='):lines[i]="names="+repr(['ASCII','CK0735 Launcher','CK0735 Máy thử','Đồ án lập trình mạng','Nhóm 6 HUTECH','LAN Transfer Pro (Final)','Lồng nhau/Thư mục có dấu/Người dùng Nhóm 6']);break
 exec(compile('\n'.join(lines),'launcher-final-unicode','exec'),{'__name__':'__main__'})
elif mode=='cycles':
 import socket,psutil
 fixture=S/'f6-project';(fixture/'tools/portable-final').mkdir(parents=True,exist_ok=True)
 for n in ['pom.xml','tools/portable-final/Launcher.java','tools/portable-final/HUONG_DAN_NHANH.html','tools/portable-final/RUN.ps1']:shutil.copy2(R/n,fixture/n)
 root=S/'f6-data';root.mkdir(exist_ok=True);pom=R/'.launcher-final-f6-pom.xml';assert not pom.exists()
 text=(R/'pom.xml').read_text(encoding='utf8').replace('<build>','<build><directory>'+M.as_posix()+'</directory>',1)
 text=text.replace('${project.basedir}/tools/portable-final/RUN.ps1',(fixture/'tools/portable-final/RUN.ps1').as_posix()).replace('<workingDirectory>${project.basedir}</workingDirectory>','<workingDirectory>'+fixture.as_posix()+'</workingDirectory>');pom.write_text(text,encoding='utf8')
 env['LAN_TRANSFER_TEST_BASE']='34000';env['JAVA_TOOL_OPTIONS']+=' -Dlan.transfer.test=true -Dlan.transfer.test.hidden=true';results=[]
 def owned():
  found=[]
  for q in psutil.process_iter(['cmdline']):
   try:
    if 'vn.doan.laptrinhmang.DesktopMain' in (q.info['cmdline'] or []) and '-Dlan.transfer.dev.root='+str(root) in q.info['cmdline']:found.append(q)
   except psutil.Error:pass
  return found
 def wait(fn):
  end=time.monotonic()+35
  while time.monotonic()<end:
   if value:=fn():return value
   time.sleep(.1)
  raise TimeoutError('F6 equivalent condition')
 args=[str(Path('C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd')),'-o','-f',str(pom),'-Dmaven.repo.local='+str(R/'.build/maven-repository'),'-PRunSourceA','-Dlan.launcher.root='+str(root),'process-classes','org.codehaus.mojo:exec-maven-plugin:3.1.0:exec']
 try:
  for cycle in range(10):
   with (V/f'f6-{cycle}.log').open('wb') as out:
    proc=subprocess.Popen(args,cwd=R,env=env,stdout=out,stderr=subprocess.STDOUT)
    try:
     children=wait(owned);assert len(children)==1;child=children[0];wait(lambda:(root/'state/ui.lock').exists());time.sleep(.8);assert child.is_running()
     for port in (34001,34002,34003):
      with socket.socket() as probe:assert probe.connect_ex(('127.0.0.1',port))!=0,'Unexpected auto-started node'
     if cycle==0:
      with (V/'f6-duplicate.log').open('wb') as dup:other=subprocess.run(args,cwd=R,env=env,stdout=dup,stderr=subprocess.STDOUT,timeout=45)
      assert other.returncode==0 and len(owned())==1
     bootstrap=child.parent();assert bootstrap and bootstrap.name().lower()=='powershell.exe';bootstrap.terminate();bootstrap.wait(10);child.wait(10);proc.wait(20)
     results.append({'cycle':cycle,'status':'PASS','childPid':child.pid,'exit':proc.returncode,'noAutoNodes':True,'scope':'Maven F6-equivalent CLI, hidden Swing; not NetBeans GUI'})
    finally:
     for q in owned():q.terminate();q.wait(10)
     if proc.poll() is None:proc.terminate();proc.wait(10)
     (V/'f6-cycles.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
   print('F6-equivalent',cycle,'PASS',flush=True)
 finally:pom.unlink()
elif mode=='small':
 CP=';'.join(map(str,[M/'classes',M/'test-classes',M/'lib/*']));disk=S/'disk';disk.mkdir(exist_ok=True)
 run('disk10',[J/'java.exe','-cp',CP,'vn.doan.laptrinhmang.StorageFaultInjectionTest',disk]);run('engine8',['node',R/'scripts/ck0736fix_engine_test.cjs'])
else:raise ValueError(mode)
