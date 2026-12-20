import ck0736_run as c
import time,json,traceback
h=c.harness('fault-extra',33130);rows=[]
def get(k):return next(j for j in h.api('R','status')['jobs'] if j['id']==k)
def wait(k,s,sec=90):return h.until(lambda:(j if (j:=get(k))['state']==s else None),sec)
def record(id,fn):
 row={'id':id,'unit':'fault-scenario','status':'FAIL'}
 try:row['actual']=fn();row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc()
 rows.append(row);c.save('fault-extra.json',rows);print(id,row['status'],flush=True)
def almost():
 h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'});k=h.fixture('Gần hoàn tất 16 MiB.bin',16<<20);h.fileid=k
 h.api('R','queue/add',{'id':k,'workers':'1','limitKiB':'512'})
 h.until(lambda:get(k)['completedChunks']>=15,90);before=get(k);assert before['completedChunks']==15,before['completedChunks']
 h.restart();after=get(k);assert after['state']=='RECOVERY' and after['completedChunks']==15
 h.api('R','resume',{'id':k});j=wait(k,'COMPLETED');assert h.digest(j['output'])==k
 return {'before':15,'after':after['completedChunks'],'final':j['completedChunks'],'sha256':k,'workers':1,'reason':'One worker avoids final four chunks arriving in one batch; no timeout change'}
def abrupt():
 k=h.fixture('Nhiều gián đoạn và dừng bất thường.bin',16<<20);h.fileid=k
 h.api('R','queue/add',{'id':k,'workers':'2','limitKiB':'512'});h.until(lambda:get(k)['completedChunks']>=2,60)
 h.down('B');n=get(k)['completedChunks'];h.until(lambda:get(k)['completedChunks']>n,40)
 h.down('A');waiting=wait(k,'WAITING');h.up('A');h.until(lambda:get(k)['completedChunks']>waiting['completedChunks'],40)
 h.down('A');wait(k,'WAITING');h.up('B');h.until(lambda:get(k)['state']=='DOWNLOADING',40)
 before=get(k);p=h.proc['R'];assert p.pid and p.poll() is None
 p.kill();p.wait(10);h.up('R');after=get(k)
 assert after['state']=='RECOVERY' and after['completedChunks']>=before['completedChunks']
 h.cdp('Page.reload');h.until(lambda:h.js('!!window.LanLive?.healthy'),12);h.api('R','resume',{'id':k});j=wait(k,'COMPLETED')
 hashes=[h.digest(h.W/r/'shared'/j['name']) for r in 'AB']+[h.digest(j['output'])];assert len(set(hashes))==1 and hashes[0]==k
 return {'BStopAContinues':True,'bothStopWaiting':waiting['completedChunks'],'ABack':True,'BBack':True,'abruptReceiverPid':p.pid,'before':before['completedChunks'],'restored':after['completedChunks'],'final':j['completedChunks'],'hashes':hashes,'sources':j['sources']}
try:
 h.init();h.openui();record('near-complete-recovery',almost);record('B-failover-both-waiting-abrupt-receiver',abrupt)
 c.checkpoint('fault-extra','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL')
finally:h.finish()
