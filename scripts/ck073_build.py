from build_tools import maven_tool
from pathlib import Path
import os,json,subprocess,shutil,tempfile,re
r=Path(__file__).resolve().parents[1];out=Path(os.environ.get('CK07_BUILD_EVIDENCE',str(r/'CUOI_KY/CK07_3/evidence')));out.mkdir(parents=True,exist_ok=True);(r/'target').mkdir(exist_ok=True);before={p.name for p in (r/'target').iterdir() if p.is_dir()};work=Path(tempfile.mkdtemp(prefix='ck073-build-',dir=r/'target'));env=os.environ.copy();env['JDK_JAVA_OPTIONS']=env.get('JDK_JAVA_OPTIONS','')+' -Djava.io.tmpdir="'+str(work)+'"';free=shutil.disk_usage(r).free;receipt={'freeBefore':free};assert free>8*2**30
try:
 with (out/'clean-build.log').open('wb') as log:p=subprocess.run([maven_tool(),'clean','package'],cwd=r,env=env,stdout=log,stderr=subprocess.STDOUT)
 receipt['exitCode']=p.returncode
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
