import psutil,time,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from java_tools import java_tool
out=Path(__file__).resolve().parents[1]/'CUOI_KY/CK07_1/evidence/resume';rows=[]
while not (out/'soak-result.json').exists():
 roots=[]
 for p in psutil.process_iter(['pid','name','cmdline']):
  try:
   if p.info['name'].lower()=='python.exe' and any(x.endswith('ck071_resume_soak.py') for x in (p.info['cmdline'] or [])):roots.append(p)
  except psutil.Error:pass
 for root in roots:
  for p in root.children(recursive=True):
   try:
    if p.name().lower()=='java.exe':
     res=subprocess.run([str(java_tool('jstat')),'-gcutil',str(p.pid)],capture_output=True,text=True,timeout=10);rows.append({'timestamp':time.time(),'pid':p.pid,'exitCode':res.returncode,'gcutil':res.stdout.strip(),'error':res.stderr.strip()})
   except (psutil.Error,subprocess.TimeoutExpired):pass
 (out/'jvm-gc.json').write_text(json.dumps(rows,indent=2));time.sleep(30)
