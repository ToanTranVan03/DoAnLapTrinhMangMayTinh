import ck0736_run as c
from ck0736_launcher import clone
import os,subprocess,time,json,shutil,traceback
from pathlib import Path
p=c.S/'unicode-sameport-sameport'/'Đồ án lập trình mạng';clone(p)
env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='32630',JAVA_HOME='C:/NoInstalledJava',PATH=os.environ['WINDIR']+'/System32;'+os.environ['WINDIR']+'/System32/WindowsPowerShell/v1.0')
rows=[]
try:
 for i in range(100):
  row={'cycle':i,'steps':[],'status':'PASS'}
  for action in ['start','stop']:
   with (c.V/'unicode-sameport.log').open('ab') as log:
    q=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',p/'scripts/RUN.ps1','-Action',action,'-Role','A'],cwd=p,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=80)
   row['steps'].append({'action':action,'exit':q.returncode})
   if q.returncode:row['status']='FAIL'
   folder=c.V/'unicode-sameport-logs'/str(i);folder.mkdir(parents=True,exist_ok=True)
   if (p/'logs').exists():shutil.copytree(p/'logs',folder,dirs_exist_ok=True)
   if (p/'state/A/error.txt').exists():shutil.copy2(p/'state/A/error.txt',folder/'error.txt')
  rows.append(row);c.save('unicode-sameport.json',rows);print('FOCUS',i,row['status'],flush=True)
finally:
 subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',p/'scripts/RUN.ps1','-Action','stop-all'],cwd=p,env=env,stdout=subprocess.DEVNULL,timeout=90)
c.checkpoint('unicode-sameport','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',cycles=len(rows))
