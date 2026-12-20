from pathlib import Path
import time,subprocess,sys,json
r=Path(__file__).resolve().parents[1];e=r/'CUOI_KY/CK07_1/evidence/resume'
while not (e/'soak-result.json').exists():time.sleep(10)
results=[]
commands=[('clean-build',['C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd','clean','package']),('selection-unit',['node','scripts/ck071_selection_unit.cjs']),('ui-regression',[sys.executable,'-X','utf8','scripts/ck071_ui.py'])]
for name,cmd in commands:
 with (r/('target/ck071-resume-'+name+'.log')).open('wb') as f:p=subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT)
 results.append({'check':name,'exitCode':p.returncode});(e/'final-checks.json').write_text(json.dumps(results,indent=2));print(name,p.returncode,flush=True)
 if p.returncode:break
