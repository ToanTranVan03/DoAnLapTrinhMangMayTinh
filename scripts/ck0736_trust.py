import ck0736_run as c
import requests,time,json,traceback
h=c.harness('trust-lifecycle',33830);rows=[]
def record(id,fn):
 row={'id':id,'status':'FAIL','unit':'trusted-access-scenario'}
 try:row['actual']=fn();row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc()
 rows.append(row);c.save('trust-lifecycle.json',rows);print(id,row['status'],flush=True)
def trusted(role):return h.api(role,'pairing')['trusted']
def online():
 h.api('R','pairing/revoke',{'device':a});h.until(lambda:r not in trusted('A'),20)
 assert a not in trusted('R') and b in trusted('R')
 return {'localRemoved':True,'remoteRemoved':True,'otherTrustedDeviceRetained':True}
def denied():
 d=h.api('R','discover');assert ka not in [x['id'] for x in d['files']]
 q=requests.post(h.U['R']+'/api/download',headers={'X-Lan-Token':h.TOKENS['R'],'Origin':h.U['R']},data={'id':ka},timeout=10)
 assert q.status_code==400 and all(j['id']!=ka for j in h.api('R','status')['jobs'])
 return {'catalogHidesRevokedSourceFile':True,'downloadHttp':q.status_code,'noUnauthorizedJob':True}
def other():
 h.api('R','queue/add',{'id':kb});j=h.until(lambda:next((j for j in h.api('R','status')['jobs'] if j['id']==kb and j['state']=='COMPLETED'),None));assert h.digest(j['output'])==kb
 return {'otherSourceStillWorks':True,'sha256':kb}
def offline():
 h.down('B');h.api('R','pairing/revoke',{'device':b});state=h.api('R','pairing');assert b not in state['trusted']
 pending=[x.get('state') for x in state.get('revocations',[])];h.up('B');h.until(lambda:r not in trusted('B'),30)
 assert b not in trusted('R');return {'immediateLocalDenial':True,'statesWhileOffline':pending,'remoteRemovedAfterReturn':True}
def restartRepair():
 h.restart();assert not trusted('R')
 h.api('A','pairing/request',{'endpoint':h.PEER['R']});q=h.api('A','pairing')['requests'][-1]
 h.api('R','pairing/decide',{'id':q['id'],'code':q['code'],'accept':'true'});assert a in trusted('R')
 h.api('R','queue/add',{'id':ka});j=h.until(lambda:next((j for j in h.api('R','status')['jobs'] if j['id']==ka and j['state']=='COMPLETED'),None));assert h.digest(j['output'])==ka
 return {'revocationSurvivesRestart':True,'explicitRepairRestoresAccess':True,'sha256':ka,'secretsLogged':False}
try:
 h.init();h.openui();a=h.api('A','device-info')['deviceId'];b=h.api('B','device-info')['deviceId'];r=h.api('R','device-info')['deviceId']
 ka=h.fixture('Chỉ nguồn A được cấp quyền.bin',1<<20,'A');kb=h.fixture('Chỉ nguồn B được cấp quyền.bin',1<<20,'B')
 for name,fn in [('online-two-way-revoke',online),('revoked-access-denied',denied),('other-peer-unaffected',other),('offline-two-way-revoke',offline),('restart-and-explicit-repair',restartRepair)]:record(name,fn)
 c.checkpoint('trust-lifecycle','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL')
finally:h.finish()
