"""Repeat the exact failing TLS/UDP class and retain socket ownership only for failed ports."""
import ck0736_run as c
import subprocess,time,threading,psutil,json,re,shutil,os,stat
from pathlib import Path
rows=[];cp=str(c.S/'maven-final/classes')+';'+str(c.S/'maven-final/test-classes')+';'+str(c.S/'maven-final/lib/*')
for i in range(20):
 log=c.V/('udp-repeat-%02d.log'%i);observations=[];stop=threading.Event();begin=time.monotonic()
 with log.open('wb') as out:
  p=subprocess.Popen([c.J/'java.exe','-cp',cp,'vn.doan.laptrinhmang.SecurityLifecycleTest'],cwd=c.R,env=c.ENV,stdout=out,stderr=subprocess.STDOUT)
  def sample():
   while not stop.wait(.15):
    try:observations.append((time.monotonic()-begin,[(x.laddr.port,x.pid) for x in psutil.net_connections(kind='udp4')]))
    except psutil.Error:pass
  thread=threading.Thread(target=sample);thread.start()
  try:code=p.wait(150)
  finally:stop.set();thread.join(3)
 text=log.read_text(encoding='utf8',errors='replace');ports=[int(x) for x in re.findall(r'https://127\.0\.0\.1:(\d+)',text)]
 row=dict(cycle=i,status='PASS' if code==0 else 'FAIL',exit=code,seconds=time.monotonic()-begin,javaPid=p.pid,log=log.name)
 if code:
  row['socketOwnership']=[{'sec':t,'port':port,'ownerPid':pid} for t,entries in observations for port,pid in entries if port in ports]
  row['assertion']=[line for line in text.splitlines() if 'AssertionError' in line]
 roots=re.findall(r'Security and lifecycle data: (.+)',text)
 for value in roots:
  root=Path(value.strip());assert root.resolve().parent==(c.R/'target').resolve() and root.name.startswith('security-lifecycle-')
  assert not any((Path(dp)/n).lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT for dp,dn,fn in os.walk(root,followlinks=False) for n in dn)
  shutil.rmtree(root);row['sandboxRemoved']=True
 rows.append(row);c.save('udp-repeat.json',rows);print('UDP EXACT CLASS',i,row['status'],flush=True)
c.checkpoint('udp-exact-repeat','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',cycles=len(rows),originalFailuresRetained=True)
