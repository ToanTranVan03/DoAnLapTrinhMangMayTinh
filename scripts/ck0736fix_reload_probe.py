"""Targeted reload reproduction; preserve every browser error before clearing events."""
from ck0736fix_common import *
import inspect,textwrap,traceback
h=c.harness('fix-reload-probe',34770);rows=[];errors=[]
def collect(stage):
 for m in h.EVENTS:
  if m.get('method')=='Runtime.exceptionThrown' or m.get('method')=='Runtime.consoleAPICalled' and m['params'].get('type')=='error':errors.append({'stage':stage,'event':m})
 save('reload-probe-errors.json',errors);h.EVENTS.clear()
try:
 h.init();h.openui()
 # Use the same diagnostic timer/RAF instrumentation and readiness as the completed soak.
 text=inspect.getsource(h.stable);start=text.index(" cdp('Page.enable')");end=text.index(' begin=time.monotonic()')
 exec(compile(textwrap.dedent(text[start:end]),'original-soak-browser-instrumentation','exec'),h.__dict__)
 first=h.fixture('Reload-completed-16MiB.bin',16<<20);h.api('R','queue/add',{'id':first,'workers':'4'})
 h.until(lambda:next((j for j in h.api('R','status')['jobs'] if j['id']==first and j['state']=='COMPLETED'),None),60)
 second=h.fixture('Reload-active-16MiB.bin',16<<20);h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'512'});h.api('R','queue/add',{'id':second,'workers':'4'});h.api('R','replay/start',{'job':second})
 collect('setup')
 for i in range(20):
  page=3 if i<10 else [0,10,3][i%3];h.nav(page)
  if page==10:
   h.mode('replay');sessions=h.api('R','replay')['sessions']
   if sessions:h.js('LanReplay.load('+json.dumps(sessions[0]['id'])+')')
  h.js('window.reloading=true');h.cdp('Page.reload');h.until(lambda:h.js('!window.reloading&&window.LanLive?.healthy&&!!window.timerStats'),15)
  state=h.js('({page:Number(document.body.dataset.page),healthy:LanLive.healthy,timers:timerStats()})');collect('reload-'+str(i))
  rows.append({'cycle':i,'status':'PASS','pageBefore':page,'after':state,'errorsTotal':len(errors)});save('reload-probe.json',rows)
 h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'});h.until(lambda:all(j['state']=='COMPLETED' for j in h.api('R','status')['jobs']),60)
 proof=[]
 for j in h.api('R','status')['jobs']:
  hashes=[h.digest(h.W/r/'shared'/j['name']) for r in 'AB']+[h.digest(j['output'])];assert len(set(hashes))==1 and hashes[0]==j['id'];proof.append({'size':j['size'],'hashes':hashes,'sources':j['sources']})
 save('reload-probe-hashes.json',proof);collect('completion');checkpoint('reload-probe','PASS',cycles=len(rows),browserErrorEvents=len(errors))
except Exception:collect('failure');checkpoint('reload-probe','FAIL',trace=traceback.format_exc());raise
finally:h.finish()
