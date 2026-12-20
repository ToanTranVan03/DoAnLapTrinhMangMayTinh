"""Wait for own soak, then clean regression build and refresh factual reports."""
from pathlib import Path
import time,subprocess,sys,json,shutil
r=Path(__file__).resolve().parents[1];e=r/'CUOI_KY/CK07_1/evidence'
while not (e/'soak-result.json').exists():time.sleep(15)
# All short browser runs should have finished before the 30-minute soak.
maven=Path('C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd')
with (r/'target/ck071-clean-build.log').open('wb') as f:p=subprocess.run([str(maven),'clean','package'],cwd=r,stdout=f,stderr=subprocess.STDOUT)
(e/'clean-build.json').write_text(json.dumps({'exitCode':p.returncode,'freeBytes':shutil.disk_usage(r).free}))
subprocess.run([sys.executable,'-X','utf8',str(r/'scripts/ck071_report.py')],cwd=r,check=True)
print('CK071 soak/build receipts saved. Remaining UI defect and NOT RUN cases still require investigation.',flush=True)
