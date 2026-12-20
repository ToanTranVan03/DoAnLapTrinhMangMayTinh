from ck0736fix_common import *
import traceback
h=c.harness('fix-udp-api',34630);rows=[]
def record(id,fn):
 row={'id':id,'status':'FAIL'}
 try:row['actual']=fn();row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc();raise
 finally:rows.append(row);save('udp-api.json',rows)
ports=','.join(str(44630+i) for i in [1,2,3])
def scan():
 data=h.api('R','discover-peers',{'ports':ports});assert set(data['peers'])=={h.PEER['A'],h.PEER['B']};return data['peers']
def automatic():
 h.api('R','devices/auto',{'enabled':'true','ports':ports});before=time.time()*1000
 data=h.until(lambda:next((d for d in h.api('R','devices')['devices'] if d['endpoint']==h.PEER['A'] and d['last']>before),None),22)
 return {'beforeMillis':before,'observed':data}
try:
 h.init()
 for i in range(5):record('manual-'+str(i),scan)
 record('auto-real-tick',automatic)
 old=h.api('A','device-info');h.down('A');h.up('A');new=h.api('A','device-info');assert old['deviceId']==new['deviceId'] and old['instanceId']!=new['instanceId']
 record('auto-after-restart',automatic)
 h.api('R','devices/auto',{'enabled':'false'});record('manual-after-restart',scan)
 checkpoint('udp-api','PASS',cases=len(rows))
finally:h.finish()
