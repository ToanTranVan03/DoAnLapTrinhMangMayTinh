"""Additional interactive browser controls; effects checked against backend or rendered output."""
import ck0736_run as c
import os,json,time,traceback
from pathlib import Path
RETEST=os.getenv('CK0736_UI_ONLY','')
h=c.harness('controls-deep-retest' if RETEST else 'controls-deep',33730 if RETEST else 33630);rows=[];dialogs=[]
def cdp(method,params=None):
 h.seq+=1;rid=h.seq;h.ws.send(json.dumps({'id':rid,'method':method,'params':params or {}}))
 while True:
  m=json.loads(h.ws.recv(timeout=30))
  if 'method' in m:
   h.EVENTS.append(m)
   if m['method']=='Page.javascriptDialogOpening':
    assert dialogs,'Unexpected dialog: refuse test operation'
    expected=dialogs.pop(0);assert expected.pop('type')==m['params']['type']
    h.seq+=1;h.ws.send(json.dumps({'id':h.seq,'method':'Page.handleJavaScriptDialog','params':expected}))
  if m.get('id')==rid:
   if 'error' in m:raise RuntimeError(m['error'])
   return m.get('result',{})
h.cdp=cdp
baseClick=h.click
def clickReady(selector):
 h.until(lambda:h.js('!!document.querySelector('+json.dumps(selector)+')&&!document.querySelector('+json.dumps(selector)+').disabled'),10)
 baseClick(selector)
h.click=clickReady
def test(id,fn):
 r=dict(id=id,status='FAIL',unit='UI-scenario')
 try:r['actual']=fn();r['status']='PASS'
 except Exception:r['trace']=traceback.format_exc()
 rows.append(r);c.save('ui-controls-deep-retest.json' if RETEST else 'ui-controls-deep.json',rows);print(id,r['status'],flush=True)
def equal(a,b):assert a==b,(a,b)
def get(k):return next(j for j in h.api('R','status')['jobs'] if j['id']==k)
def submit(form):h.click(form+' button')
def settings():
 h.nav(5);h.value('#scheduler','adaptive');h.value('#downloadLimit','512');submit('#settingsForm')
 h.until(lambda:h.api('R','status')['settings']=={'scheduler':'adaptive','downloadLimitKiB':512})
 h.cdp('Page.reload');h.until(lambda:h.js('!!window.LanLive?.healthy'));h.nav(5)
 equal(h.js('[document.querySelector("#scheduler").value,document.querySelector("#downloadLimit").value]'),['adaptive','512']);h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'})
 return 'UI submit -> API -> browser reload values identical'
def localDisplay():
 h.nav(5);a=h.js('document.body.classList.contains("dark")');h.click('#localTheme');equal(h.js('document.body.classList.contains("dark")'),not a)
 a=h.js('LanSidebar.state().compact');h.click('#localNav');equal(h.js('LanSidebar.state().compact'),not a)
 return 'Theme/sidebar changed through local controls'
def sources():
 h.nav(2);h.value('#discoveryPorts',','.join(str(h.BASE+10000+i) for i in [1,2]));h.value('#peers','');h.click('#findPeers')
 h.until(lambda:all(x in h.js('peers.value') for x in h.PEER.values() if x!=h.PEER['R']),10);submit('#peersForm')
 h.until(lambda:set(h.api('R','status')['peers'])=={h.PEER['A'],h.PEER['B']});return 'Find -> textarea -> Save -> exact backend peers'
def devices():
 h.nav(6);h.value('#devicePorts',','.join(str(h.BASE+10000+i) for i in [1,2]));h.click('#scanDevices');h.until(lambda:h.js('deviceList.querySelectorAll("article").length')>=2,10)
 h.value('#deviceName','Máy nhận thử CK0736');h.click('#renameDevice');h.until(lambda:h.api('R','device-info')['name']=='Máy nhận thử CK0736')
 h.value('#deviceQuery','KHONGCO-CK0736');h.until(lambda:h.js('deviceList.querySelectorAll("article").length')==0)
 h.value('#deviceQuery','');h.until(lambda:h.js('deviceList.querySelectorAll("article").length')>=2)
 h.value('#deviceFilter','EXPIRED');h.until(lambda:h.js('deviceList.querySelectorAll("article").length')==0);h.value('#deviceFilter','')
 h.click('#autoDevices');h.until(lambda:h.api('R','devices')['auto']);h.click('#autoDevices');h.until(lambda:not h.api('R','devices')['auto'])
 return 'UDP scan, rename, query, status filter and auto scan persisted via API'
def share():
 h.nav(3);p=h.W/'R/shared/Công bố thủ công có dấu.txt';p.write_text('CK0736 synthetic source',encoding='utf8');before=len(h.api('R','status')['shared'])
 h.value('#path',str(p));equal(len(h.api('R','status')['shared']),before);h.click('#publishFile');h.until(lambda:len(h.api('R','status')['shared'])==before+1)
 k=h.digest(p);h.value('#shareQuery','NO-MATCH-CK736');equal(h.js('[...shared.querySelectorAll(".file")].filter(x=>!x.hidden).length'),0);h.value('#shareQuery','')
 h.click('[data-sharing="'+k+'"][data-enabled="false"]');h.until(lambda:not next(x for x in h.api('R','status')['shared'] if x['id']==k)['sharingEnabled'])
 h.click('[data-sharing="'+k+'"][data-enabled="true"]');h.until(lambda:next(x for x in h.api('R','status')['shared'] if x['id']==k)['sharingEnabled']);equal(h.digest(p),k)
 return 'Manual select not published until submit; filter, stop/start sharing, original bytes unchanged'
def saveas():
 h.nav(1);h.click('#discover');h.until(lambda:h.js('!!document.querySelector("[data-saveas]")'))
 dialogs.append(dict(type='prompt',accept=True,promptText='Tên nhận mới CK0736.bin'))
 h.click('[data-saveas="'+tiny+'"]');h.until(lambda:any(j['id']==tiny and j['state']=='COMPLETED' for j in h.api('R','status')['jobs']))
 j=get(tiny);equal(Path(j['output']).name,'Tên nhận mới CK0736.bin');equal(h.digest(j['output']),tiny);return {'name':Path(j['output']).name,'sha256':tiny}
def queueConfigure():
 h.api('R','queue/add',{'id':slow,'workers':'2','limitKiB':'256'});h.until(lambda:get(slow)['completedChunks']>=2,50);h.nav(7)
 selector='[data-id="'+slow+'"]';h.until(lambda:h.js('!!document.querySelector('+json.dumps(selector)+')'))
 h.click(selector+' [data-qact="pause"]');h.until(lambda:get(slow)['state']=='PAUSED')
 if h.js('!!document.querySelector('+json.dumps(selector+' summary')+')'):h.click(selector+' summary')
 h.js('document.querySelector('+json.dumps(selector+' [data-qfield="limitKiB"]')+').focus()')
 for key,value in [('workers','1'),('priority','0'),('limitKiB','512')]:h.value(selector+' [data-qfield="'+key+'"]',value)
 time.sleep(1.2);equal(h.js('document.querySelector('+json.dumps(selector+' [data-qfield="limitKiB"]')+').value'),'512')
 h.click(selector+' [data-qact="configure"]')
 h.until(lambda:any(j['id']==slow and j['workers']==1 and j['priority']==0 and j['limitKiB']==512 for j in h.api('R','queue')['items']))
 h.click(selector+' [data-qact="resume"]');h.until(lambda:get(slow)['state']=='DOWNLOADING')
 h.click('[data-queue-bulk="pause"]');h.until(lambda:get(slow)['state']=='PAUSED');h.click('[data-queue-bulk="resume"]');h.until(lambda:get(slow)['state']=='DOWNLOADING')
 h.value('#queueConcurrency','1');h.until(lambda:h.api('R','queue')['maxConcurrent']==1)
 return 'Pause/configure/resume/bulk/concurrency have backend effects; edited input survives SSE'
def history():
 h.nav(8);h.value('#historyName','ZZZ-NoSuch-CK736');submit('#historyFilter');h.until(lambda:h.js('historyItems.querySelectorAll("article").length')==0)
 h.value('#historyName','');h.value('#historyState','COMPLETED');submit('#historyFilter');h.until(lambda:h.js('historyItems.querySelectorAll("article").length')>=1)
 assert all(s=='COMPLETED' for s in h.js('[...historyItems.querySelectorAll("article")].map(x=>x.dataset.state)'))
 h.click('[data-hact="detail"]');h.until(lambda:h.js('historyDialog.open'));assert h.js('historyStructured.textContent.length')>100;h.click('#closeHistoryDetail');assert not h.js('historyDialog.open')
 h.cdp('Browser.setDownloadBehavior',{'behavior':'allow','downloadPath':str(h.W/'exports')});(h.W/'exports').mkdir(exist_ok=True)
 for ext in ['Csv','Json']:
  h.click('#exportHistory'+ext);p=h.W/'exports'/('LAN-Transfer-history.'+ext.lower());h.until(p.exists,8)
  assert 'CK0736' in p.read_text(encoding='utf-8-sig')
 return 'Name/state filtering, real detail dialog, CSV and JSON downloaded from UI'
def logControls():
 h.nav(4)
 for i in range(10):h.api('R','discover-peers',{'ports':','.join(str(h.BASE+10000+j) for j in [1,2])})
 h.until(lambda:h.js('activityLog.scrollHeight>activityLog.clientHeight'))
 h.click('#auto');assert not h.js('auto.checked');h.js('activityLog.scrollTop=70');top=h.js('activityLog.scrollTop');old=h.js('activityLog.textContent')
 h.api('R','discover-peers',{'ports':str(h.BASE+10001)});h.until(lambda:h.js('activityLog.textContent')!=old,8);equal(h.js('activityLog.scrollTop'),top)
 h.click('#auto');h.until(lambda:h.js('activityLog.scrollTop')==0,8)
 h.click('#freeze');old=h.js('activityLog.textContent');h.api('R','discover-peers',{'ports':str(h.BASE+10001)});time.sleep(1.2);equal(h.js('activityLog.textContent'),old)
 h.click('#freeze');h.until(lambda:h.js('activityLog.textContent')!=old,8)
 h.value('#eventFilter','NO-MATCH-CK736');assert 'UDP' not in h.js('activityLog.textContent');h.value('#eventFilter','');h.value('#kind','UDP');assert all('UDP' in x for x in h.js('[...activityLog.children].map(x=>x.textContent)'))
 return 'Real log updates, reading position preserved, auto newest/top, freeze/resume and filters'
def benchmarkControls():
 h.nav(9);h.cdp('DOM.enable');node=h.cdp('DOM.querySelector',{'nodeId':h.cdp('DOM.getDocument')['root']['nodeId'],'selector':'#benchmarkImport'})['nodeId'];h.cdp('DOM.setFileInputFiles',{'nodeId':node,'files':[str(c.R/'CUOI_KY/CK05/ket-qua/summary.json')]});h.until(lambda:h.js('benchmarkCase.options.length')>1)
 scenarios=h.js('[...benchmarkCase.options].map(x=>x.value)');h.value('#benchmarkCase',scenarios[1]);assert all(x==scenarios[1] for x in h.js('[...benchmarkDetails.querySelectorAll("tbody tr")].map(x=>x.cells[0].textContent)'))
 before=h.js('benchmarkChart.innerHTML');h.value('#benchmarkMetric','meanGoodput');assert h.js('benchmarkChart.innerHTML')!=before
 return 'Imported existing benchmark data labelled imported; scenario and metric change actual chart'
try:
 h.init();h.openui();h.cdp('Page.enable');tiny=h.fixture('Đổi tên CK0736.bin',1<<20);slow=h.fixture('Điều khiển chậm CK0736.bin',16<<20)
 for name,fn in [('settings-submit-reload',settings),('local-display-buttons',localDisplay),('source-discovery-save',sources),('device-controls',devices),('share-controls',share),('save-as-prompt',saveas),('queue-controls',queueConfigure),('history-controls',history),('log-controls',logControls),('benchmark-controls',benchmarkControls)]:
  if not RETEST or name in RETEST.split(','):test(name,fn)
 c.checkpoint('ui-controls-deep-retest' if RETEST else 'ui-controls-deep','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',scenarios=len(rows))
finally:h.finish()
