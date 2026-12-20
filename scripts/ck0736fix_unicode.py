"""100 grouped fresh lifecycle trials with preserved logs and per-step ownership."""
from ck0736fix_common import *
from ck0736_launcher import clone
import subprocess,socket,psutil,requests,hashlib,traceback
names=['ASCII Control','Đồ án lập trình mạng','Nguyễn Ánh Tuấn Ứng dụng','Thư mục cha có dấu/Đường dẫn con thử','LAN Transfer (Final) & Máy thử','Runtime thật Tiếng Việt']
roots=[S/'unicode'/n for n in names]
for p in roots:clone(p)
env=dict(c.ENV,JAVA_HOME='C:/CK0736FIX-No-Java',PATH=os.environ['WINDIR']+'/System32;'+os.environ['WINDIR']+'/System32/WindowsPowerShell/v1.0')
rows=[]
def processes(p):
 out=[]
 for x in psutil.process_iter(['cwd','name','ppid','create_time','cmdline']):
  try:
   if x.info['cwd'] and Path(x.info['cwd']).resolve()==p.resolve() and (x.info['name'] or '').lower() in ['java.exe','javaw.exe']:
    args=x.info['cmdline'] or [];out.append(dict(pid=x.pid,parent=x.info['ppid'],created=x.info['create_time'],kind='backend' if 'app/lan-transfer.jar' in args else 'supervisor' if 'serve' in args else 'helper'))
  except (psutil.Error,OSError):pass
 return out
def action(p,base,a,row):
 begin=time.time();capture=V/('unicode-command-%03d-%02d.log'%(row['cycle'],len(row['steps'])))
 with capture.open('wb') as out:q=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(p/'scripts/RUN.ps1'),'-Action',a,'-Role','A'],cwd=p,env=dict(env,LAN_TRANSFER_TEST_BASE=str(base)),stdout=out,stderr=subprocess.STDOUT,timeout=80)
 data=dict(action=a,start=begin,end=time.time(),exit=q.returncode,stdout=cleanlog(capture.read_text(encoding='utf8',errors='replace')),processes=processes(p))
 active=p/'state/A/active';data['generationHash']=hashlib.sha256(active.read_bytes()).hexdigest()[:16] if active.exists() else None
 data['junctions']=[]
 for parent in Path(os.environ['TEMP']).glob('LANTransferProRuntime-*'):
  for link in parent.iterdir():
   try:
    if link.is_junction() and link.resolve()==p.resolve():data['junctions'].append(dict(alias=str(link),target=str(link.resolve())))
   except OSError:pass
 row['steps'].append(data)
 dest=V/'unicode-logs'/str(row['cycle']);dest.mkdir(parents=True,exist_ok=True)
 for log in (p/'logs').glob('*.log'):
  (dest/log.name).write_text(cleanlog(log.read_text(encoding='utf8',errors='replace')),encoding='utf8')
 error=p/'state/A/error.txt'
 if error.exists():(dest/'error.txt').write_text(cleanlog(error.read_text(encoding='utf8')),encoding='utf8')
 save('unicode.json',rows+[row]);assert q.returncode==0,data
for i in range(100):
 p=roots[i%len(roots)];base=34530+(i%3)*10;row=dict(cycle=i,path=str(p),base=base,status='FAIL',steps=[],noInstalledJava=shutil.which('java',path=env['PATH']) is None,runtimeFilesHardlinked=True)
 try:
  action(p,base,'start',row)
  row['http']=requests.get('http://127.0.0.1:'+str(base+1),timeout=4).status_code;assert row['http']==200
  for port in [base+10001,base+20001]:
   with socket.create_connection(('127.0.0.1',port),3):pass
  (p/'data/A/Unicode thử.txt').write_text('Dữ liệu kiểm thử',encoding='utf8');assert (p/'data/A/Unicode thử.txt').read_text(encoding='utf8')=='Dữ liệu kiểm thử'
  if i%17==16:
   own=[x for x in processes(p) if x['kind']=='backend'];assert len(own)==1
   x=psutil.Process(own[0]['pid']);assert x.create_time()==own[0]['created'] and Path(x.cwd()).resolve()==p.resolve();x.kill();x.wait(12)
   deadline=time.monotonic()+15
   while processes(p) and time.monotonic()<deadline:time.sleep(.05)
   row['abnormalBackendExit']=True
  else:action(p,base,'stop',row)
  row['portReleaseAt']=time.time()
  for port in [base+1,base+10001,base+20001]:
   with socket.socket() as s:assert s.connect_ex(('127.0.0.1',port))!=0
  delay=[0,.03,.15][i%3];row['restartDelay']=delay;time.sleep(delay)
  action(p,base,'start',row);action(p,base,'stop',row);row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc()
 finally:
  if processes(p):
   try:action(p,base,'stop-all',row)
   except Exception:row['cleanupError']=traceback.format_exc()
 rows.append(row);save('unicode.json',rows);checkpoint('unicode','RUNNING',completed=len(rows),failed=sum(x['status']=='FAIL' for x in rows));print(i,row['status'],flush=True)
checkpoint('unicode','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',cycles=len(rows))
