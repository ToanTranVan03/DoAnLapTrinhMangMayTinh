import ck0736_run as c
import os,sys,json,shutil,subprocess,time,socket,psutil,traceback,stat
from pathlib import Path
P=c.S/'controls'
def clone(dest):
 assert dest.resolve().is_relative_to(c.S.resolve()),dest
 for folder in ['runtime','app','scripts','classes']:
  for path in (c.D/folder).rglob('*'):
   target=dest/path.relative_to(c.D)
   if path.is_dir():target.mkdir(parents=True,exist_ok=True)
   else:
    target.parent.mkdir(parents=True,exist_ok=True)
    if folder=='runtime':
     if target.exists():assert os.path.samefile(path,target)
     else:os.link(path,target)
    else:shutil.copy2(path,target)
def run(args,log,cwd=P,timeout=180,env=None):
 c.command(args,log,cwd=cwd,timeout=timeout,env=env or dict(c.ENV,LAN_TRANSFER_TEST_BASE='32530'))
def controls():
 clone(P)
 results=[]
 for name in ['LauncherVisualTest','LauncherRobotTest','LauncherStopRaceTest','LauncherComboTest','LauncherReadinessTest','LauncherLifecycleTest']:
  begin=time.time()
  try:run([P/'runtime/bin/java.exe','-cp','classes',name],name+'.log',timeout=300);status='PASS'
  except Exception:status='FAIL';c.save(name+'-failure.json',{'trace':traceback.format_exc()})
  results.append(dict(test=name,status=status,seconds=time.time()-begin));c.save('launcher-results.json',results);print(name,status,flush=True)
 for scale in [1,1.25,1.5,1.75,2]:
  name='layout-'+str(scale)
  try:run([P/'runtime/bin/java.exe','-Dsun.java2d.uiScale='+str(scale),'-cp','classes','LauncherLayoutTest',str(scale)],name+'.log');status='PASS'
  except Exception:status='FAIL'
  results.append(dict(test=name,status=status));c.save('launcher-results.json',results)
 for p in P.glob('*.png'):
  dst=c.E/'images/launcher';dst.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst/p.name)
 c.checkpoint('launcher-controls','PASS' if all(x['status']=='PASS' for x in results) else 'FAIL')
def unicode():
 names=['CK0736 Launcher','CK0736 Máy thử','Đồ án lập trình mạng','Nhóm 6 HUTECH','LAN Transfer Pro (Final)','Thư mục lồng nhau có dấu/Đồ án máy tính','Nguyễn Văn A','Đồ án cuối kỳ - Nhóm 6','Kiểm thử mạng & truyền tệp','Thư mục cha có dấu/Thư mục con có dấu']
 rows=[]
 env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='32630',JAVA_HOME='C:/JavaDoesNotExistForCK0736',PATH=os.environ['WINDIR']+'/System32;'+os.environ['WINDIR']+'/System32/WindowsPowerShell/v1.0')
 import requests
 for i,name in enumerate(names):
  dest=c.S/'unicode'/name;row=dict(path=name,status='FAIL',runtimePhysicalFiles=True,noInstalledJava=shutil.which('java',path=env['PATH']) is None,actions=[])
  try:
   clone(dest)
   def action(a,r=''):
    args=['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(dest/'scripts/RUN.ps1'),'-Action',a]
    if r:args+=['-Role',r]
    run(args,'unicode-'+str(i)+'.log',cwd=dest,env=env,timeout=80);row['actions'].append(a)
   action('check');action('start','A')
   row['http']=requests.get('http://127.0.0.1:32631',timeout=5).status_code;assert row['http']==200
   for port in [42631,52631]:
    with socket.create_connection(('127.0.0.1',port),timeout=3):pass
   assert (dest/'data/A').is_dir();(dest/'data/A/write-test.txt').write_text('Kiểm thử Unicode',encoding='utf8')
   assert (dest/'data/A/write-test.txt').read_text(encoding='utf8')=='Kiểm thử Unicode'
   action('stop','A');action('start','A');assert requests.get('http://127.0.0.1:32631',timeout=5).status_code==200
   row['status']='PASS'
  except Exception:row['trace']=traceback.format_exc()
  finally:
   if dest.exists():
    try:action('stop-all')
    except Exception:row['cleanupError']=traceback.format_exc()
   # Remove only aliases that point to this exact run's known target, never follow them.
   aliases=[]
   for private in Path(os.environ['TEMP']).glob('LANTransferProRuntime-*'):
    if private.is_symlink():continue
    for p in private.iterdir():
     try:
      if p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and p.resolve()==dest.resolve():
       os.rmdir(p);aliases.append(str(p))
     except OSError:pass
   row['removedAliases']=aliases
   # All runtime bytes hardlinked to existing copy, never changed. Preserve receipts not generated identities.
   if dest.exists() and not row.get('cleanupError'):
    try:shutil.rmtree(dest)
    except PermissionError:row['cleanupDeferred']='Windows image-mapped hardlinks in concurrent test; retry after soak exits'
   rows.append(row);c.save('unicode.json',rows);print(name,row['status'],flush=True)
 c.checkpoint('unicode','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',cases=len(rows))
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='unicode':unicode()
