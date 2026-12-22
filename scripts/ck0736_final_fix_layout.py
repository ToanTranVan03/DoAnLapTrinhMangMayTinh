"""Additional CDP layout coverage; explicitly not native Windows DPI/Chrome zoom acceptance."""
import ck0736_final_fix as q
from ck0736_final_fix import *

def visual_precheck():
 h=q.harness('benchmark-visual-precheck',34940)
 try:
  h.init();h.openui();h.size(1920,1080);h.nav(9);h.cdp('DOM.enable');node=h.cdp('DOM.querySelector',{'nodeId':h.cdp('DOM.getDocument')['root']['nodeId'],'selector':'#benchmarkImport'})['nodeId'];h.cdp('DOM.setFileInputFiles',{'nodeId':node,'files':[str(V/'benchmark-summary.json')]});h.until(lambda:h.js('document.querySelectorAll("#benchmarkChart rect").length')==len(json.loads((V/'benchmark-summary.json').read_text(encoding='utf8'))['summary']));h.js('document.querySelector("#benchmarkChart").scrollIntoView({block:"center"})');h.snap('all-cases-before-review');h.save('labels.json',h.js('[...document.querySelectorAll("#benchmarkChart svg text")].map(x=>({text:x.textContent,box:{x:x.getBBox().x,y:x.getBBox().y,width:x.getBBox().width,height:x.getBBox().height}}))'))
 finally:h.finish()
 (V/'benchmark-visual-precheck'/'ready.txt').write_text('Native-free actual UI screenshot ready for review')

def layout():
 while (S/'benchmark-return-review.gate').exists():time.sleep(1)
 if (S/'previsual-review.gate').exists() and not (V/'benchmark-visual-precheck/ready.txt').exists():visual_precheck()
 while (S/'previsual-review.gate').exists():time.sleep(1)
 q.resources('layout2112');q.checkpoint('layout2112','RUNNING');h=q.harness('layout2112',34900);rows=[]
 try:
  h.init();key=h.fixture('Layout-real-4MiB.bin',4<<20);h.api('R','queue/add',{'id':key});j=h.until(lambda:next((j for j in h.api('R','status')['jobs'] if j['id']==key and j['state']=='COMPLETED'),None));assert sha(j['output'])==key;h.openui();h.nav(9);h.cdp('DOM.enable');node=h.cdp('DOM.querySelector',{'nodeId':h.cdp('DOM.getDocument')['root']['nodeId'],'selector':'#benchmarkImport'})['nodeId'];h.cdp('DOM.setFileInputFiles',{'nodeId':node,'files':[str(V/'benchmark-summary.json')]});h.until(lambda:h.js('document.querySelectorAll("#benchmarkChart rect").length')==len(json.loads((V/'benchmark-summary.json').read_text(encoding='utf8'))['summary']));h.nav(0)
  for width,height in [(1280,720),(1366,768),(1440,900),(1536,864),(1600,900),(1920,1080),(2560,1440),(3840,2160)]:
   for zoom in [.8,.9,1,1.1,1.25,1.5]:
    h.cdp('Emulation.setDeviceMetricsOverride',{'width':round(width/zoom),'height':round(height/zoom),'deviceScaleFactor':zoom,'mobile':False})
    for dark in [False,True]:
     if h.js('document.body.classList.contains("dark")')!=dark:h.click('#theme')
     for compact in [False,True]:
      if h.js('LanSidebar.state().compact')!=compact:h.click('#fold')
      time.sleep(.3)
      for page in h.routes:
       h.nav(page);time.sleep(.07)
       info=h.js("""(()=>{const n=document.querySelector('#nav [aria-current="page"]');n.scrollIntoView({block:'nearest'});const r=n.getBoundingClientRect();return {overflow:document.documentElement.scrollWidth-innerWidth,nav:n.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),tools:[...document.querySelectorAll('main button')].filter(b=>b.offsetWidth&&b.getBoundingClientRect().right>innerWidth+2).map(b=>b.id||b.textContent.slice(0,18)),bad:/\\b(undefined|NaN|Infinity)\\b|\\[object Object\\]/.test(document.body.innerText),content:document.querySelector('main .wrap').innerText.trim().length,theme:document.body.classList.contains('dark'),compact:LanSidebar.state().compact}})()""")
       ok=info['nav'] and info['overflow']<=1 and not info['tools'] and not info['bad'] and info['content']>15 and info['theme']==dark and info['compact']==compact
       rows.append({'resolution':[width,height],'scale':zoom,'dark':dark,'compact':compact,'page':page,'pass':ok,'observations':info})
       if not ok and sum(not r['pass'] for r in rows)<=8:h.snap('failure-'+str(len(rows)))
      h.save('matrix2112.json',rows)
    print('LAYOUT',width,height,zoom,len(rows),sum(not r['pass'] for r in rows),flush=True)
  errors=[e for e in h.EVENTS if e['method']=='Runtime.exceptionThrown'];h.save('exceptions.json',errors);assert len(rows)==2112 and all(r['pass'] for r in rows) and not errors
  h.size(1366,768)
  for dark in [False,True]:
   if h.js('document.body.classList.contains("dark")')!=dark:h.click('#theme')
   if h.js('LanSidebar.state().compact'):h.click('#fold')
   h.nav(0);h.snap('dashboard1366-'+str(dark));h.nav(10);h.snap('network1366-'+str(dark))
  q.checkpoint('layout2112','PASS',cases=len(rows),nativeDpi=False,scope='Emulated CSS viewport/DPR, not native browser zoom or Windows DPI')
 except Exception:q.checkpoint('layout2112','FAIL',cases=len(rows),failed=sum(not r['pass'] for r in rows),trace=traceback.format_exc());raise
 finally:h.finish()

def benchmark_ui():
 q.resources('benchmark-ui');q.checkpoint('benchmark-ui','RUNNING');h=q.harness('benchmark-ui',34920);summary=V/'benchmark-summary.json';data=json.loads(summary.read_text(encoding='utf8'));checks=[]
 try:
  h.init();key=h.fixture('Benchmark-UI-real.bin',1<<20);h.api('R','queue/add',{'id':key});h.until(lambda:any(j['id']==key and j['state']=='COMPLETED' for j in h.api('R','status')['jobs']));h.openui();h.size(1920,1080);h.nav(9);h.cdp('DOM.enable');node=h.cdp('DOM.querySelector',{'nodeId':h.cdp('DOM.getDocument')['root']['nodeId'],'selector':'#benchmarkImport'})['nodeId'];h.cdp('DOM.setFileInputFiles',{'nodeId':node,'files':[str(summary)]});h.until(lambda:h.js('benchmarkContext.textContent.includes('+json.dumps(data['jarSha256'])+')'))
  h.js('document.querySelector("#benchmarkChart").scrollIntoView({block:"center"})');h.snap('import-all-current-summary');labels=h.js('[...document.querySelectorAll("#benchmarkChart svg text")].filter(x=>x.getAttribute("y")==="262").map(x=>({text:x.textContent,x:x.getBBox().x,width:x.getBBox().width}))');h.save('labels-all.json',labels);assert all(a['x']+a['width']<=b['x'] for a,b in zip(labels,labels[1:]));assert h.js('document.querySelectorAll("#benchmarkDetails tbody tr").length')==len(data['summary']);cases=sorted(set(r['scenario'] for r in data['summary']));assert h.js('benchmarkCase.options.length')==len(cases)+1
  table=h.js('[...document.querySelectorAll("#benchmarkDetails tbody tr")].map(r=>[...r.cells].map(c=>c.textContent))');order=list(dict.fromkeys(r['scenario'] for r in data['summary']))
  for row,cells in zip(data['summary'],table):
   assert cells[0]==str(order.index(row['scenario'])+1)+'. '+row['scenario'] and cells[1]==row['algorithm'] and int(cells[2])==row['runs']
   assert abs(float(cells[3])-row['meanSeconds'])<=.00051 and abs(float(cells[4])-row['medianSeconds'])<=.00051
  h.save('table-values.json',table)
  for case in cases:
   h.value('#benchmarkCase',case);expected=[r for r in data['summary'] if r['scenario']==case];assert h.js('document.querySelectorAll("#benchmarkDetails tbody tr").length')==len(expected)
   for metric in ['medianSeconds','meanSeconds','meanGoodput','retryRequests','failoverAttempts','cpu','rss']:
    h.value('#benchmarkMetric',metric);actual=h.js('[...document.querySelectorAll("#benchmarkChart rect")].map(r=>({title:r.querySelector("title").textContent,height:Number(r.getAttribute("height"))}))');measured=[r for alg in ['round-robin','rarest-first','adaptive'] for r in expected if r['algorithm']==alg and isinstance(r.get(metric),(int,float))];assert len(actual)==len(measured)
    maximum=max([1]+[r[metric] for r in measured])
    for row,bar in zip(measured,actual):assert row['algorithm'] in bar['title'] and abs(float(bar['title'].split(metric+': ')[1].split(' ')[0])-row[metric])<.0001 and abs(bar['height']-max(1,200*row[metric]/maximum))<.001
    checks.append({'scenario':case,'metric':metric,'rows':len(expected),'measuredBars':len(actual),'pass':True})
  h.value('#benchmarkCase',cases[0]);h.value('#benchmarkMetric','medianSeconds');h.js('document.querySelector("#benchmarkChart").scrollIntoView({block:"center"})');h.snap('import-current-summary');h.save('checks.json',checks);q.checkpoint('benchmark-ui','PASS',checks=len(checks),groups=len(data['summary']),missingCpuRss='Shown as unavailable when absent; never fabricated zero')
 except Exception:q.checkpoint('benchmark-ui','FAIL',trace=traceback.format_exc());raise
 finally:h.finish()
if __name__=='__main__':globals()[sys.argv[1]]()
