from pathlib import Path
import time,subprocess,sys,json
r=Path(__file__).resolve().parents[1]
while not (r/'CUOI_KY/CK07_2/evidence/benchmark/results.json').exists():time.sleep(5)
rows=[]
for name in ['load','security']:
 with (r/('target/ck072-'+name+'.log')).open('wb') as log:p=subprocess.run([sys.executable,'-X','utf8',str(r/('scripts/ck072_'+name+'.py'))],cwd=r,stdout=log,stderr=subprocess.STDOUT)
 rows.append({'group':name,'exitCode':p.returncode});(r/'CUOI_KY/CK07_2/evidence/groups.json').write_text(json.dumps(rows));print(name,p.returncode,flush=True)
