"""Immediate same-JVM method call stop→start, avoiding diagnostic overhead in the gap."""
from ck0736fix_common import *
import subprocess,traceback
while load('progress.json').get('unicode',{}).get('status') not in ['PASS','FAIL']:time.sleep(3)
roots=sorted({Path(r['path']) for r in load('unicode.json')})
code='''public class FixImmediateRestart {
 public static void main(String[] a)throws Exception{
  Launcher.environment();for(int i=0;i<2;i++){
   try{
    Launcher.start("A","127.0.0.1");Launcher.stop("A");long stop=System.nanoTime();
    long start=System.nanoTime();Launcher.start("A","127.0.0.1");
    System.out.println("RESULT "+i+" PASS gapNanos="+(start-stop)+" readyNanos="+(System.nanoTime()-start));
   }finally{Launcher.stop("A");}
  }
 }
}'''
source=S/'FixImmediateRestart.java';source.write_text(code,encoding='utf8');rows=[]
if (V/'unicode-immediate.json').exists():
 previous=load('unicode-immediate.json');save('unicode-immediate-initial.json',previous);rows=[r for r in previous if r['status']=='PASS']
compiled=S/'immediate-classes';compiled.mkdir(exist_ok=True)
with (V/'immediate-compile-fixed.log').open('wb') as out:
 q=subprocess.run([c.J/'javac.exe','--release','21','-encoding','UTF-8','-cp',c.D/'classes','-d',compiled,source],cwd=R,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
assert q.returncode==0
checkpoint('unicode-immediate','RUNNING',preservedValidGroups=len(rows))
for i,p in enumerate(roots):
 if any(r['path']==str(p) and r['status']=='PASS' for r in rows):continue
 row={'path':str(p),'status':'FAIL'}
 try:
  shutil.copy2(compiled/'FixImmediateRestart.class',p/'classes/FixImmediateRestart.class')
  env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='34690',JAVA_HOME='C:/NoInstalledJava',PATH=os.environ['WINDIR']+'/System32;'+os.environ['WINDIR']+'/System32/WindowsPowerShell/v1.0')
  with (V/'immediate-bootstrap-check.log').open('ab') as out:
   q=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',p/'scripts/RUN.ps1','-Action','check'],cwd=p,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=40,creationflags=subprocess.CREATE_NO_WINDOW)
  assert q.returncode==0
  alias=p
  if any(ord(x)>127 for x in str(p)):
   choices=[x for parent in Path(os.environ['TEMP']).glob('LANTransferProRuntime-*') for x in parent.iterdir() if x.is_junction() and x.resolve()==p.resolve()]
   assert len(choices)==1;alias=choices[0]
  assert alias.resolve()==p.resolve()
  log=V/('immediate-%02d.log'%i)
  with log.open('wb') as out:q=subprocess.run([alias/'runtime/bin/java.exe','-cp','classes','FixImmediateRestart'],cwd=alias,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
  text=log.read_text(encoding='utf8',errors='replace');row.update(exit=q.returncode,results=[x for x in text.splitlines() if x.startswith('RESULT ')],runtime=str(alias/'runtime/bin/java.exe'))
  for name in (p/'logs').glob('*.log'):
   dest=V/'immediate-service-logs'/str(i)/name.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(cleanlog(name.read_text(encoding='utf8',errors='replace')),encoding='utf8')
  assert q.returncode==0 and len(row['results'])==2
  row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc()
 rows.append(row);save('unicode-immediate.json',rows)
checkpoint('unicode-immediate','PASS' if len(rows)==6 and all(r['status']=='PASS' for r in rows) else 'FAIL',cycles=sum(len(r.get('results',[])) for r in rows))
