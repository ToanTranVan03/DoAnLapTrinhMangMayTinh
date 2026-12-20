from pathlib import Path
import os,subprocess,time,json,socket,psutil,traceback
R=Path(__file__).resolve().parents[1];S=R/'target/netbeans-validation';V=R/'CUOI_KY/CK07_3_6_NETBEANS/evidence';J=Path('C:/Program Files/Java/jdk-21/bin');CP=str(S/'maven-final/classes')+';'+str(R/'target/desktop-classes')+';'+str(S)+';'+str(S/'maven-final/lib/*');env=dict(os.environ,LAN_TRANSFER_TEST_BASE='32380',LAN_TRANSFER_NO_BROWSER='1');results=[]
def save():(V/'ownership.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
def wait(fn,n=20):
 end=time.monotonic()+n
 while time.monotonic()<end:
  if fn():return
  time.sleep(.1)
 raise TimeoutError('ownership condition')
def connected(port):
 with socket.socket() as s:return s.connect_ex(('127.0.0.1',port))==0
root=S/'rapid-run';root.mkdir(exist_ok=True);processes=[];logs=[]
try:
 for i in range(8):
  log=(V/f'rapid-run-{i}.log').open('wb');logs.append(log)
  p=subprocess.Popen([J/'java.exe','-Dlan.transfer.dev.root='+str(root),'-cp',CP,'vn.doan.laptrinhmang.DesktopMain'],cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT);processes.append(p)
 wait(lambda:sum(p.poll() is None for p in processes)==1,35)
 assert all(p.returncode in [0,None] for p in processes),[(i,p.poll()) for i,p in enumerate(processes)]
 assert not any(connected(p) for p in [32381,32382,32383])
 results.append({'id':'RAPID-RUN','status':'PASS','requests':8,'survivingLauncher':1,'duplicateExitCodes':[p.returncode for p in processes if p.poll() is not None],'automaticNodes':0});save()
finally:
 for p in processes:
  if p.poll() is None:p.terminate();p.wait(10)
 for log in logs:log.close()
# Actual running UI starts one node; terminating its VM simulates Stop Project/crash.
root=S/'cancel-with-node';root.mkdir(exist_ok=True)
log=(V/'cancel-with-node.log').open('wb');p=subprocess.Popen([J/'java.exe','-Dlan.transfer.dev.root='+str(root),'-cp',CP,'ComponentLifecycle',str(V/'cancel-images'),'crash'],cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
try:
 wait(lambda:'CRASH_READY' in (V/'cancel-with-node.log').read_text(encoding='utf8',errors='replace'),40)
 assert connected(32381);p.terminate();p.wait(10);t=time.monotonic();wait(lambda:not connected(32381),12)
 time.sleep(.5)
 remaining=[]
 for q in psutil.process_iter(['cmdline','cwd']):
  try:
   if q.info['cwd'] and Path(q.info['cwd']).resolve()==root.resolve() and (q.info['cmdline'] or []):remaining.append(q.pid)
  except psutil.Error:pass
 assert not remaining,remaining
 results.append({'id':'CANCEL-OWNING-UI','status':'PASS','portClosedSeconds':time.monotonic()-t,'remainingOwnedProcesses':remaining});save()
finally:
 if p.poll() is None:p.terminate();p.wait(10)
 log.close()
print('Ownership validation PASS')
