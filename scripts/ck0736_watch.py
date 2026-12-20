"""Read-only process/disk checkpoint for exactly the current validation sandboxes."""
import ck0736_run as c
import psutil,time,json,shutil,os
from pathlib import Path
while True:
 roots=[c.D,c.S]
 for f in c.V.glob('owner-*.json'):
  try:
   p=Path(json.loads(f.read_text(encoding='utf8'))['sandbox'])
   if p.exists():roots.append(p)
  except (OSError,ValueError):pass
 values=[]
 for p in psutil.process_iter(['name','cwd','cmdline','create_time','ppid']):
  try:
   args=p.info['cmdline'] or [];cwd=p.info['cwd'] or '';own=False
   if cwd:
    actual=Path(cwd).resolve();own=any(actual==r.resolve() or actual.is_relative_to(r.resolve()) for r in roots)
   if not own:own=any(any(str(r).lower() in str(a).lower() for r in roots) for a in args)
   if not own:continue
   kind='backend' if 'app/lan-transfer.jar' in args else 'supervisor' if 'serve' in args else 'launcher' if any(a in ['menu','CK0736Menu'] for a in args) else 'sandbox-helper'
   values.append(dict(pid=p.pid,parent=p.info['ppid'],created=p.info['create_time'],name=p.info['name'],kind=kind))
  except (psutil.Error,OSError):pass
 c.save('active-processes.json',dict(epoch=time.time(),freeD=shutil.disk_usage(c.R).free,processes=values,roots=[str(r) for r in roots if r.exists()]))
 if (c.V/'stop-watch.flag').exists():break
 time.sleep(15)
