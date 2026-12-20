"""Serialize desktop, controlled benchmark and 30m final soak, preserving partial receipts."""
from ck0736fix_common import *
import sys,traceback
while load('progress.json').get('unicode',{}).get('status') not in ['PASS','FAIL'] or load('progress.json').get('unicode-immediate',{}).get('status') not in ['PASS','FAIL'] or not (V/'web-regression.json').exists() or len(load('web-regression.json'))<6:
 print('Waiting for Unicode and final web regression',flush=True);time.sleep(20)
results=[]
for script,timeout in [('ck0736fix_robot.py',1400),('ck0736fix_benchmark.py',2400),('ck0736fix_soak.py',2200)]:
 try:
  c.command([sys.executable,'-X','utf8',R/'scripts'/script],script+'.log',timeout=timeout);status='PASS'
 except Exception:
  status='FAIL';save(script+'-failure.json',{'trace':traceback.format_exc()})
 results.append({'script':script,'status':status});save('chain.json',results);print(script,status,flush=True)
checkpoint('chain','PASS' if all(x['status']=='PASS' for x in results) else 'FAIL')
