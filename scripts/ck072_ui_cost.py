"""Paired feature cost, real HTTP JVM sources/receiver, same32MiB payload. No video."""
import ck072_helpers as t
from pathlib import Path
import os,json,time,threading,subprocess,shutil,base64
import requests,psutil
from websockets.sync.client import connect
OUT=t.OUT;rows=[];chrome=ws=None;cpuKnown={};statsLock=threading.Lock()
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']});t.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'0'});id=t.addfile('CK07232MiB.bin',32*1048576,'CK072_UI_COST')
 profile=t.WORK/'chrome';chrome=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--remote-debugging-port=0','--user-data-dir='+str(profile),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 t.until(lambda:(profile/'DevToolsActivePort').exists());debug=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=t.until(lambda:next((x for x in requests.get('http://127.0.0.1:'+debug+'/json').json() if x['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);seq=0
 def cmd(method,params=None):
  global seq
  seq+=1;ws.send(json.dumps({'id':seq,'method':method,'params':params or {}}))
  while True:
   m=json.loads(ws.recv(timeout=30))
   if m.get('id')==seq:
    if m.get('error'):raise RuntimeError(m['error'])
    return m.get('result',{})
 def js(code):return cmd('Runtime.evaluate',{'expression':code,'returnByValue':True}).get('result',{}).get('value')
 def browserStats():
  with statsLock:
   rss=0
   for p in [psutil.Process(chrome.pid)]+psutil.Process(chrome.pid).children(recursive=True):
    try:cpuKnown[(p.pid,p.create_time())]=sum(p.cpu_times()[:2]);rss+=p.memory_info().rss
    except psutil.Error:pass
   return sum(cpuKnown.values()),rss
 def trial(feature,on,pair,warm):
  cmd('Page.navigate',{'url':t.URL['R'] if on or feature=='animation' else 'about:blank'})
  if on or feature=='animation':
   t.until(lambda:js('!!window.LanLive?.healthy&&!!window.LanNetwork'))
   js('go('+('10' if feature=='animation' else '0')+')')
   if feature=='animation':js("document.querySelector('#nvMotion').value='"+('normal' if on else 'off')+"';document.querySelector('#nvMotion').dispatchEvent(new Event('change'))")
  else:t.until(lambda:t.api('R','dashboard')['events']['clients']==0)
  proc=psutil.Process(t.PROCS['R'].pid);cpu0=sum(proc.cpu_times()[:2]);bc0,br0=browserStats();peak=[proc.memory_info().rss,br0];done=threading.Event()
  def sample():
   while not done.wait(.02):
    peak[0]=max(peak[0],proc.memory_info().rss);peak[1]=max(peak[1],browserStats()[1])
  th=threading.Thread(target=sample);th.start();begin=time.perf_counter();t.enqueue(id);t.until(lambda:t.job(id)['state']=='COMPLETED' and not t.job(id)['running'],35);seconds=time.perf_counter()-begin;done.set();th.join();job=t.job(id);assert t.digest(job['output'])==id
  row={'feature':feature,'on':on,'pair':pair,'warmup':warm,'seconds':seconds,'goodputMiBps':32/seconds,'receiverCPUSeconds':sum(proc.cpu_times()[:2])-cpu0,'browserCPUSecondsSampled':browserStats()[0]-bc0,'peakReceiverRSS':peak[0],'peakBrowserRSS':peak[1],'sha256Valid':True,'animationStats':js('LanNetwork.stats()') if feature=='animation' else None};rows.append(row);(OUT/'results.json').write_text(json.dumps({'scope':'same32MiB,realJavaA/B/R,HTTP,RR4workers,recordingOFF,Chromeprocessrunninginbothconditions;Dashboardclosed=aboutblank;client/navigationwarmupbeforeclock;notphysicalLAN','rows':rows},indent=2));print(feature,on,pair,round(seconds,3),flush=True)
  output=Path(job['output']);t.api('R','remove',{'id':id});assert output.resolve().parent==(t.WORK/'R/downloads').resolve();output.unlink()
 for feature in ['dashboard','animation']:
  for on in [False,True]:trial(feature,on,-1,True)
  for pair in range(5):
   for on in ([False,True] if pair%2==0 else [True,False]):trial(feature,on,pair,False)
finally:
 if ws:
  try:ws.close()
  except Exception:pass
 if chrome and chrome.poll() is None:
  for c in psutil.Process(chrome.pid).children(recursive=True):
   try:c.kill()
   except psutil.NoSuchProcess:pass
  chrome.kill();chrome.wait()
 t.cleanup()
 for f in t.WORK.glob('*.log'):shutil.copyfile(f,OUT/(f.name+'.txt'))
 assert t.WORK.resolve().parent==(t.ROOT/'target').resolve();shutil.rmtree(t.WORK);(OUT/'cleanup.json').write_text(json.dumps({'removed':True,'freeAfter':shutil.disk_usage(t.ROOT).free}))
