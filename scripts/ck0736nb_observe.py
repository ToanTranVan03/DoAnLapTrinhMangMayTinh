from pathlib import Path
import psutil,time,json,subprocess,shutil,os
R=Path(__file__).resolve().parents[1];V=R/'CUOI_KY/CK07_3_6_NETBEANS/evidence';scope=os.getenv('LAN_NB_SCOPE','stable');root=R/'target/netbeans-validation'/scope;J=Path('C:/Program Files/Java/jdk-21/bin');start=time.monotonic();i=0
while not (V/scope/'status.json').exists():
 rows=[]
 for p in psutil.process_iter(['cmdline','cwd','name']):
  try:
   args=p.info['cmdline'] or [];cwd=p.info['cwd'] or ''
   role=None
   if (p.info['name'] or '').lower() not in ['java.exe','javaw.exe']:continue
   if 'vn.doan.laptrinhmang.DesktopMain' in args and '-Dlan.transfer.dev.root='+str(root) in args:role='Launcher'
   elif Path(cwd).resolve()==root.resolve() and 'vn.doan.laptrinhmang.Main' in args:role=next((a.split('/')[1] for a in args if a in ['data/A','data/B','data/R']),None)
   if not role:continue
   t=p.cpu_times();row={'role':role,'pid':p.pid,'created':p.create_time(),'rss':p.memory_info().rss,'cpuSeconds':t.user+t.system,'threads':p.num_threads(),'handles':p.num_handles(),'connections':len(p.net_connections())}
   if i%4==0:
    row['gc']=subprocess.run([str(J/'jstat.exe'),'-gc',str(p.pid)],capture_output=True,text=True,timeout=8).stdout
    if role=='Launcher':
     dump=subprocess.run([str(J/'jcmd.exe'),str(p.pid),'Thread.print'],capture_output=True,text=True,timeout=8).stdout
     path=V/scope/('launcher-threads-'+str(i)+'.txt');path.write_text(dump,encoding='utf8');row['edtPresent']='AWT-EventQueue' in dump;row['threadDump']=path.name
   rows.append(row)
  except (psutil.Error,OSError,subprocess.TimeoutExpired) as e:rows.append({'pid':p.pid,'error':type(e).__name__})
 with (V/scope/'resources.jsonl').open('a',encoding='utf8') as out:out.write(json.dumps({'elapsedFromObserver':time.monotonic()-start,'wall':time.time(),'free':shutil.disk_usage(R).free,'processes':rows})+'\n')
 i+=1;time.sleep(15)
print('Resource observer completed',i)
