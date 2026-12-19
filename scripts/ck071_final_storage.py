from pathlib import Path
import subprocess,tempfile,shutil,json,hashlib,os
from java_tools import java_tool
r=Path(__file__).resolve().parents[1];out=r/'CUOI_KY/CK07_1/evidence/final';out.mkdir(parents=True,exist_ok=True);work=Path(tempfile.mkdtemp(prefix='ck071-final-storage-',dir=r/'target'));receipt={'scope':'test-only custom filesystem throws ENOSPC for assembled.tmp; no actual disk filling','freeBefore':shutil.disk_usage(r).free}
try:
 classes=work/'classes';classes.mkdir();cp=str(r/'target/classes')+os.pathsep+str(r/'target/lib/*')
 cmd=[str(java_tool('javac')),'--release','21','-encoding','UTF-8','-cp',cp,'-d',str(classes),str(r/'src/test/java/vn/doan/laptrinhmang/StorageFaultInjectionTest.java')];p=subprocess.run(cmd,capture_output=True,timeout=60);(out/'storage-compile.log').write_bytes(p.stdout+p.stderr);assert p.returncode==0,p.stderr.decode(errors='replace')
 p=subprocess.run([str(java_tool()),'-cp',str(classes)+os.pathsep+cp,'vn.doan.laptrinhmang.StorageFaultInjectionTest',str(work)],capture_output=True,timeout=60);(out/'storage-test.log').write_bytes(p.stdout+p.stderr);receipt['exitCode']=p.returncode
 if p.returncode==0:
  text=p.stdout.decode();paths={line.split('=',1)[0]:Path(line.split('=',1)[1]) for line in text.splitlines() if line.startswith(('SOURCE=','OUTPUT='))}
  def digest(p):
   with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
  receipt['independentSHA256']={k:digest(v) for k,v in paths.items()};assert len(set(receipt['independentSHA256'].values()))==1;receipt['status']='PASS'
 else:receipt['status']='FAIL'
except Exception as exc:receipt['status']='FAIL';receipt['error']=repr(exc);raise
finally:
 assert work.resolve().parent==(r/'target').resolve();shutil.rmtree(work);receipt['sandboxRemoved']=not work.exists();receipt['freeAfter']=shutil.disk_usage(r).free;(out/'storage.json').write_text(json.dumps(receipt,indent=2));print(receipt)
