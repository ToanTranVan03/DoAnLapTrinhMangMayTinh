import ck0736_run as c
import requests,time,traceback,psutil
h=c.harness('udp-security',33430);rows=[]
def check(id,ok,actual):
 row=dict(id=id,status='PASS' if ok else 'FAIL',actual=actual,unit='defensive-functional');rows.append(row);c.save('udp-security.json',rows);assert ok,(id,actual)
try:
 h.init();ids={r:h.api(r,'device-info') for r in 'ABR'}
 check('distinct-device-ids',len({v['deviceId'] for v in ids.values()})==3,'Three independent data directories')
 for i in range(30):
  start=time.monotonic();data=h.api('R','discover-peers',{'ports':','.join(str(h.BASE+10000+j) for j in [1,2,3])});peers=data['peers']
  check('UDP-'+str(i+1),set(peers)=={h.PEER['A'],h.PEER['B']},{'peers':peers,'seconds':time.monotonic()-start})
 h.down('A');h.up('A');after=h.api('A','device-info')
 check('identity-restart',after['deviceId']==ids['A']['deviceId'] and after['instanceId']!=ids['A']['instanceId'],'deviceId stable, instanceId rotated')
 for endpoint in ['status','dashboard','events','devices','queue','history','replay','performance']:
  q=requests.get(h.U['R']+'/api/'+endpoint,timeout=4,stream=True);status=q.status_code;q.close();check('auth-'+endpoint,status in [401,403],status)
 for name,data in [('empty', ''),('negative','-1'),('non-numeric','abc'),('over-limit','1048577')]:
  q=requests.post(h.U['R']+'/api/settings',headers={'X-Lan-Token':h.TOKENS['R'],'Origin':h.U['R']},data={'scheduler':'adaptive','downloadLimitKiB':data},timeout=5)
  check('setting-'+name,q.status_code==400,q.status_code)
 q=requests.post(h.U['R']+'/api/settings',headers={'X-Lan-Token':h.TOKENS['R'],'Origin':'http://example.invalid'},data={'scheduler':'adaptive','downloadLimitKiB':'0'},timeout=5)
 check('cross-origin-settings',q.status_code==403,q.status_code)
 q=requests.post(h.U['R']+'/api/pick-file',headers={'X-Lan-Token':h.TOKENS['R'],'Origin':h.U['R'],'Sec-Fetch-Site':'cross-site'},data={},timeout=5)
 check('cross-site-picker-no-dialog',q.status_code==403,q.status_code)
 addresses=[]
 for conn in psutil.Process(h.proc['R'].pid).net_connections(kind='tcp'):
  if conn.status=='LISTEN' and conn.laddr.port==h.BASE+3:addresses.append(conn.laddr.ip)
 check('admin-loopback-listener',bool(addresses) and all(x in ['127.0.0.1','::1'] for x in addresses),addresses)
 c.checkpoint('udp-and-defensive-api','PASS',checks=len(rows))
finally:h.finish()
