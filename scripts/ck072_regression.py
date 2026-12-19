from build_tools import maven_tool
from pathlib import Path
import os,json,subprocess,shutil,tempfile,re
r=Path(__file__).resolve().parents[1];out=r/'CUOI_KY/CK07_2/evidence/regression';out.mkdir(parents=True,exist_ok=True);before={p.name for p in (r/'target').iterdir() if p.is_dir()};work=Path(tempfile.mkdtemp(prefix='ck072-regression-',dir=r/'target'));env=os.environ.copy();env['JDK_JAVA_OPTIONS']=env.get('JDK_JAVA_OPTIONS','')+' -Djava.io.tmpdir="'+str(work)+'"';free=shutil.disk_usage(r).free;receipt={'freeBefore':free};assert free>8*2**30
import time
while any(p.is_dir() for pattern in ['ck072-load-*','ck072-ui-*','ck072-security-*'] for p in (r/'target').glob(pattern)):time.sleep(2)
try:
 with (out/'clean-build.log').open('wb') as log:p=subprocess.run([maven_tool(),'clean','package','-DskipTests'],cwd=r,env=env,stdout=log,stderr=subprocess.STDOUT)
 receipt['exitCode']=p.returncode
 assert p.returncode==0,'clean compilation failed'
 import sys,re
 sys.path.insert(0,str(r/'scripts'));from java_tools import java_tool
 classes=['DeviceRegistryTest','PairingTest','Pairing32Test','SecurityLifecycleTest','RealtimeEventsTest','SessionArchiveTest','ReplayIdentityTest','RecorderConnectionTest','QueueStoreTest','AdaptiveSchedulingTest'];results=[]
 for name in classes:
  test=subprocess.run([str(java_tool('jlink').with_name('java.exe')),'-cp',str(r/'target/classes')+os.pathsep+str(r/'target/test-classes')+os.pathsep+str(r/'target/lib/*'),'vn.doan.laptrinhmang.'+name],cwd=r,env=env,capture_output=True,timeout=90);(out/(name+'.log')).write_bytes(test.stdout+test.stderr);text=test.stdout.decode('utf-8',errors='replace');found=re.findall(r'(\d+) assertions',text,re.I);count=int(found[-1]) if found else sum(line.startswith('PASS ') for line in text.splitlines());results.append({'class':name,'exitCode':test.returncode,'assertions':count});(out/'results.json').write_text(json.dumps(results,indent=2));print(name,test.returncode,count,flush=True);assert test.returncode==0,name
 receipt['regressionAssertions']=sum(x['assertions'] for x in results)

finally:
 text='\n'.join(p.read_text(encoding='utf-8',errors='ignore') for p in (r/'src/test').rglob('*.java'));prefixes=[]
 for match in re.finditer(r'createTempDirectory\([^;]+',text):
  quoted=re.findall(r'"([^"]+)"',match.group(0))
  if quoted:prefixes.append(quoted[-1])
 removed=[];kept=[]
 for p in (r/'target').iterdir():
  if not p.is_dir() or p.name in before:continue
  if p==work or any(p.name.startswith(x) for x in prefixes):
   assert p.resolve().parent==(r/'target').resolve() and not p.is_symlink() and not os.path.isjunction(p)
   if any(os.path.isjunction(q) or q.is_symlink() for q in p.rglob('*')):kept.append(p.name);continue
   shutil.rmtree(p);removed.append(p.name)
 receipt.update(removed=removed,keptForReview=kept,freeAfter=shutil.disk_usage(r).free);(out/'build-cleanup.json').write_text(json.dumps(receipt,indent=2));print(receipt)
