"""Run inherited CK06 suites unchanged in behavior, redirecting only output paths/test adapters."""
from pathlib import Path
import sys,runpy,subprocess
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'CUOI_KY/CK06_4/evidence/regression';OUT.mkdir(parents=True,exist_ok=True)
names=['ck062_ck061_regression','ck062_acceptance','ck062_sse_lifecycle','ck062_faults','ck062_restart_audit','ck062_tab_lifecycle']
if '--from-suite' in sys.argv:names=names[names.index(sys.argv[sys.argv.index('--from-suite')+1]):]
for name in names:
 code=(ROOT/'scripts'/(name+'.py')).read_text(encoding='utf-8')
 code=code.replace('import ck062_helpers as t','import ck064_helpers as t').replace('import ck061_helpers as t','import ck064_helpers as t')
 code=code.replace('ck062-live-','ck064-live-')
 code=code.replace('CUOI_KY/CK06_2/evidence','CUOI_KY/CK06_4/evidence/regression').replace('CUOI_KY/CK06_1/evidence','CUOI_KY/CK06_4/evidence/regression')
 code=code.replace('import ck064_helpers as t','import ck064_helpers as t\nt.OUT=t.ROOT/"CUOI_KY/CK06_4/evidence/regression";t.OUT.mkdir(parents=True,exist_ok=True)')
 print('RUN',name,flush=True)
 result=subprocess.run([sys.executable,'-X','utf8','-c',code],cwd=ROOT/'scripts',capture_output=True)
 (OUT/(name+'.log')).write_bytes(result.stdout+result.stderr)
 print(name,result.returncode,flush=True)
 if result.returncode:print((result.stdout+result.stderr).decode('utf-8',errors='replace')[-4000:],flush=True);raise SystemExit(result.returncode)
code=(ROOT/'scripts/ck062_animation_unit.cjs').read_text().replace('LanCharts:{','LanReplay:{activate(){},render(){}},LanCharts:{').replace('CUOI_KY/CK06_2/evidence','CUOI_KY/CK06_4/evidence/regression')
result=subprocess.run(['node','-e',code.replace('path.resolve(__dirname,"..")','process.cwd()')],cwd=ROOT,capture_output=True);(OUT/'animation-unit.log').write_bytes(result.stdout+result.stderr)
print('animation-unit',result.returncode,flush=True)
if result.returncode:print(result.stderr.decode(),flush=True);raise SystemExit(result.returncode)

# Installed JDK junction only; not a Portable package or runtime copy.
probe=ROOT/'target/ck064-probe'
prep=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/portable/Prepare-TestProbe.ps1'),'-OutputDirectory','target/ck064-probe','-JavaHome','C:/Program Files/Java/jdk-22'],cwd=ROOT,capture_output=True)
(OUT/'prepare-probe.log').write_bytes(prep.stdout+prep.stderr)
if prep.returncode:raise SystemExit(prep.returncode)
code=(ROOT/'scripts/ck062_secure_smoke.py').read_text().replace('CUOI_KY/CK06_2/evidence','CUOI_KY/CK06_4/evidence/regression')
needle='  t.api("R","pairing/revoke",'
idx=code.index(needle)
code=code[:idx]+'''  archive=t.api("R","replay/start",{"job":id})["id"];time.sleep(1.3);t.api("R","replay/stop",{})
  check("secure gateway recording API",any(r["id"]==archive for r in t.api("R","replay")["sessions"]))
  check("secure gateway replay frames read only",t.api("R","replay/frames?id="+archive)["readOnly"])
'''+code[idx:]
result=subprocess.run([sys.executable,'-X','utf8','-c',code,'--probe',str(probe)],cwd=ROOT/'scripts',capture_output=True);(OUT/'secure.log').write_bytes(result.stdout+result.stderr)
print('secure',result.returncode,flush=True)
if result.returncode:print((result.stdout+result.stderr).decode('utf-8',errors='replace')[-4000:],flush=True);raise SystemExit(result.returncode)
