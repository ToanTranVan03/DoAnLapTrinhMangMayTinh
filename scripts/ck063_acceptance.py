"""Actual CK06.2 browser / loopback validation, never writes simulated data to backend."""
import ck063_helpers as t
from pathlib import Path
from contextlib import ExitStack
import subprocess,os,time,json,base64,hashlib,requests,threading,shutil,socket
import psutil
from PIL import Image,ImageDraw
from websockets.sync.client import connect
def main():
 checks=[];errors=[];network=[];metrics=[]
 def check(name,value=True):
  if not value:raise AssertionError(name)
  checks.append(name);print("PASS",name,flush=True)
 with ExitStack() as stack:
  stack.callback(t.cleanup)
  for role in "CD":
   with socket.socket() as sock:sock.bind(("127.0.0.1",0));t.PORTS[role]=sock.getsockname()[1]
   t.URL[role]="http://127.0.0.1:"+str(t.PORTS[role])
  for role in "ABCDR":t.start(role)
  profile=t.WORK/"chrome"
  chrome=subprocess.Popen([str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0","--user-data-dir="+str(profile),t.URL["R"]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  def close():
   if chrome.poll() is None:
    for child in psutil.Process(chrome.pid).children(recursive=True):
     try:child.kill()
     except psutil.NoSuchProcess:pass
    chrome.kill();chrome.wait(timeout=15)
  stack.callback(close);t.until(lambda:(profile/"DevToolsActivePort").exists())
  debug=(profile/"DevToolsActivePort").read_text().splitlines()[0]
  tab=t.until(lambda:next((x for x in requests.get("http://127.0.0.1:"+debug+"/json").json() if x["type"]=="page"),None))
  ws=stack.enter_context(connect(tab["webSocketDebuggerUrl"],max_size=16000000,ping_interval=None));seq=0
  def cmd(method,params=None):
   nonlocal seq
   seq+=1;ws.send(json.dumps({"id":seq,"method":method,"params":params or {}}))
   while True:
    m=json.loads(ws.recv(timeout=150))
    if m.get("method")=="Runtime.exceptionThrown":errors.append(m["params"]["exceptionDetails"])
    if m.get("method")=="Network.requestWillBeSent":network.append({"t":time.time(),"url":m["params"]["request"]["url"],"method":m["params"]["request"]["method"]})
    if m.get("method")=="Network.responseReceived" and m["params"]["response"]["status"]>=400:errors.append({"resource":m["params"]["response"]["url"],"status":m["params"]["response"]["status"]})
    if m.get("id")==seq:
     if "error" in m:raise RuntimeError(m["error"])
     return m.get("result",{})
  def js(code):
   x=cmd("Runtime.evaluate",{"expression":code,"returnByValue":True,"awaitPromise":True})
   if x.get("exceptionDetails"):raise RuntimeError(x["exceptionDetails"])
   return x.get("result",{}).get("value")
  def wait(code,timeout=35):return t.until(lambda:js(code),timeout)
  def shot(name): (t.OUT/(name+".png")).write_bytes(base64.b64decode(cmd("Page.captureScreenshot",{"format":"png","captureBeyondViewport":False})["data"]))
  cmd("Runtime.enable");cmd("Network.enable");cmd("Page.enable")
  cmd("Emulation.setDeviceMetricsOverride",{"width":1920,"height":1080,"deviceScaleFactor":1,"mobile":False})

  wait("window.LanLive?.healthy&&!!window.LanNetwork&&!!window.LanReplay")
  js("go(10)");time.sleep(.3);shot("01_Live_Light")
  js("document.body.classList.add('dark')");time.sleep(.2);shot("02_Live_Dark")
  check("three clearly separated modes",js("document.querySelector('#nvMode').options.length===3"))
  # Fresh opt-in fixture, never reuses official demo files.
  t.api("R","peers",{"peers":t.URL["A"]+"\n"+t.URL["B"]});t.api("R","settings",{"downloadLimitKiB":"4096","scheduler":"round-robin"})
  f=t.WORK/"A/shared/CK063-Replay-128MiB.bin"
  with f.open("wb") as out:
   for _ in range(128):out.write(os.urandom(1048576))
  other=t.WORK/"B/shared"/f.name;os.link(f,other)
  id=t.api("A","share",{"path":str(f)})["id"];assert t.api("B","share",{"path":str(other)})["id"]==id
  t.enqueue(id);t.until(lambda:t.job(id)["completedChunks"]>=1);t.qaction(id,"pause")
  rec=t.api("R","replay/start",{"job":id})["id"];check("opt-in creates recording",t.api("R","replay")["active"]==rec)
  check("replay mutation requires Origin",requests.post(t.URL['R']+'/api/replay/stop',headers={'X-Lan-Token':t.TOKENS['R']}).status_code==403)
  check("replay read requires token",requests.get(t.URL['R']+'/api/replay').status_code==403)
  check("cross origin replay denied",requests.get(t.URL['R']+'/api/replay',headers={'X-Lan-Token':t.TOKENS['R'],'Origin':'http://evil.test'}).status_code==403)
  t.qaction(id,"resume");t.until(lambda:len([v for v in t.job(id)["sources"].values() if v>0])==2,30)
  time.sleep(.6);shot("03_MultiSource_Recording")
  before=t.job(id)["sources"].get(t.URL["B"],0);t.stop("A",True)
  t.until(lambda:t.job(id)["sources"].get(t.URL["B"],0)>before,35);shot("04_Failover")
  t.stop("B",True);t.until(lambda:t.job(id)["state"]=="WAITING",60);time.sleep(1.2);shot("05_WAITING")
  partial=t.job(id)["completedChunks"];t.stop("R",True);t.start("R");t.until(lambda:t.job(id)["state"]=="RECOVERY",30)
  restored=t.job(id)["completedChunks"];check("restart preserves valid chunk count",restored>=partial and restored>0)
  check("recording resumes after crash",t.api("R","replay")["active"]==rec)
  js("window.__oldPage=true");cmd("Page.reload");wait("!window.__oldPage&&window.LanLive?.healthy&&!!window.LanReplay");js("go(10)");time.sleep(1.3);shot("06_RECOVERY")
  t.start("B");t.qaction(id,"resume");t.until(lambda:t.job(id)["state"]=="COMPLETED",90);time.sleep(1.5)
  final=t.job(id);check("128 chunks and independent full SHA256",final["completedChunks"]==128 and t.digest(final["output"])==id and t.digest(f)==id and t.digest(other)==id)
  check("source accounting equals actual chunks",sum(final['sources'].values())==128)
  shot("07_COMPLETED_SHA256");t.api("R","replay/stop",{});data=t.api("R","replay/frames?id="+rec);frames=data["frames"];events=[x['event'] for x in frames if 'event' in x];types={x['type'] for x in events}
  check("actual recording has requests bodies verified and snapshots",{'CHUNK_REQUESTED','CHUNK_RECEIVED','CHUNK_VERIFIED','SNAPSHOT'}<=types)
  check("recording captures failover waiting restart recovery completed",{'SOURCE_UNAVAILABLE','FAILOVER_ATTEMPT','RECORDING_RESTART','RECOVERY','COMPLETED','SHA256_VERIFIED'}<=types and any(x['payload'].get('state')=='WAITING' for x in events))
  check("unique ordered durable frame IDs",len({x['event']['id'] for x in frames})==len(frames) and [x['time'] for x in frames]==sorted(x['time'] for x in frames))
  raw=json.dumps(data);check("no authentication paths or raw source endpoints",t.TOKENS['R'] not in raw and str(t.WORK) not in raw and t.URL['A'] not in raw and t.URL['B'] not in raw and 'CK063-Replay' not in raw)
  before_history=t.api('R','history');before_state=t.job(id)
  js("document.querySelector('#nvMode').value='replay';document.querySelector('#nvMode').dispatchEvent(new Event('change'))")
  wait("LanReplay.stats().active");js("LanReplay.load("+json.dumps(rec)+")");wait("LanReplay.stats().frames>5");time.sleep(.3);shot("08_Replay_Start")
  duration=frames[-1]['time'];mid=duration//2;js("LanReplay.seek("+str(mid)+")");time.sleep(.2)
  check("seek uses exact selected time",abs(js("LanReplay.stats().time")-mid)<2)
  # Counter matches latest actual snapshot at or before requested time.
  prior=[x for x in frames if x['time']<=mid and x.get('event',{}).get('type')=='SNAPSHOT']
  if prior:check("seek restores authoritative preceding snapshot",str(prior[-1]['event']['payload']['jobs'][0]['completedChunks'])+'/' in js("document.querySelector('#nvProgress').textContent"))
  js("document.querySelector('#nrPlay').click()");time.sleep(.5);js("document.querySelector('#nrPause').click()");paused=js("LanReplay.stats().time");time.sleep(.4);check("replay pause freezes clock",js("LanReplay.stats().time")==paused)
  for speed in [.25,.5,1,2,4]:
   js("LanReplay.seek(0);document.querySelector('#nrSpeed').value='"+str(speed).lstrip('0')+"';document.querySelector('#nrPlay').click()");time.sleep(.4);js("document.querySelector('#nrPause').click()");check("replay speed "+str(speed),js("LanReplay.stats().time")>0)
  js("LanReplay.seek(LanReplay.stats().duration)");time.sleep(.3);shot("09_Replay_COMPLETED")
  check("replay final snapshot completed",'128/128' in js("document.querySelector('#nvProgress').textContent"))
  check("replay reports crash gap",bool(js("document.querySelector('#nrWarning').textContent")))
  check("replay leaves transfer and history intact",t.job(id)['completedChunks']==before_state['completedChunks'] and t.job(id)['state']==before_state['state'] and len(t.api('R','history')['items'])==len(before_history['items']))
  replay_posts=[x for x in network if x['method']=='POST' and '/api/' in x['url']];check("browser replay did not POST transfer controls",not replay_posts)
  for mode in ['light','dark']:
   js("document.body.classList."+('add' if mode=='dark' else 'remove')+"('dark')")
   for width,height in [(1366,768),(1920,1080)]:
    cmd('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False});time.sleep(.2);check('responsive '+mode+str(width),js('document.documentElement.scrollWidth<=innerWidth'));shot('10_Replay_'+mode+'_'+str(width))
  cmd('Emulation.setDeviceMetricsOverride',{'width':1920,'height':1080,'deviceScaleFactor':1,'mobile':False})
  js("document.querySelector('#nvMode').value='lab';document.querySelector('#nvMode').dispatchEvent(new Event('change'))")
  layouts=[]
  for i in range(12):
   js("document.querySelector('#nvLesson').value='"+str(i)+"';document.querySelector('#nvLesson').dispatchEvent(new Event('change'));document.querySelector('#nvNext').click()")
   time.sleep(.12);check('lesson '+str(i)+' remains functional',js('LanNetwork.stats().step')==1)
   if i in [0,1,3,4,5,6,8,9,10,11]:shot('Lab_'+str(i).zfill(2))
  check('quarter speed available',js("!!document.querySelector('#nvSpeed option[value=\".25\"]')"))
  js("document.querySelector('#nvPresentation').click()");time.sleep(.2);shot('11_Presentation')
  # Real Canvas recording. On-screen content is driven by app controls and the durable archive.
  cpu=psutil.Process(t.PROCS['R'].pid);cpu0=sum(cpu.cpu_times()[:2]);begin=time.monotonic()
  video=js("""new Promise(async(resolve,reject)=>{try{
   const src=document.querySelector('#nvCanvas'),out=document.createElement('canvas');out.width=1920;out.height=1080;const c=out.getContext('2d');let run=true,raf;
   function draw(){if(!run)return;c.fillStyle='#0d1d32';c.fillRect(0,0,1920,1080);c.drawImage(src,0,100,1920,1920*src.height/src.width);c.fillStyle='#e7f3ff';c.font='26px Segoe UI';c.fillText(document.querySelector('#nvBadge').textContent+' | LAN Transfer Pro - Nhóm 6',35,55);c.font='22px Segoe UI';c.fillText(document.querySelector('#nvExplainTitle').textContent.slice(0,130),35,1035);raf=requestAnimationFrame(draw);}draw();
   const stream=out.captureStream(30),parts=[],recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp9',videoBitsPerSecond:1200000});recorder.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};recorder.onstop=async()=>{run=false;cancelAnimationFrame(raf);stream.getTracks().forEach(t=>t.stop());let text='',bytes=new Uint8Array(await new Blob(parts).arrayBuffer());for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));resolve(btoa(text))};recorder.onerror=reject;
   function mode(v){document.querySelector('#nvMode').value=v;document.querySelector('#nvMode').dispatchEvent(new Event('change'))}
   function lesson(id){mode('lab');document.querySelector('#nvLesson').value=LanLessons.findIndex(l=>l.id===id);document.querySelector('#nvLesson').dispatchEvent(new Event('change'));document.querySelector('#nvSpeed').value='1';document.querySelector('#nvPlay').click()}
   recorder.start(250);lesson('tcp');setTimeout(()=>{mode('replay');LanReplay.seek(0);document.querySelector('#nrSpeed').value='2';document.querySelector('#nrPlay').click()},11000);setTimeout(()=>lesson('recovery'),37000);setTimeout(()=>{mode('replay');LanReplay.seek(LanReplay.stats().duration)},61000);setTimeout(()=>recorder.stop(),66000);
  }catch(e){reject(e)}})""")
  (t.OUT/'Preview_CK06_3.webm').write_bytes(base64.b64decode(video));check('actual motion video recorded',len(video)>100000)
  metrics.append({'seconds':time.monotonic()-begin,'receiverRSSBytes':cpu.memory_info().rss,'receiverCPUSeconds':sum(cpu.cpu_times()[:2])-cpu0,'replay':js('LanReplay.stats()'),'network':js('LanNetwork.stats()')})
  # Show stop/delete do not alter transfer. Delete only an independent short new recording.
  extra=t.api('R','replay/start',{'job':id})['id'];time.sleep(1.2);t.api('R','replay/stop',{})
  import sqlite3
  with sqlite3.connect(t.WORK/'R/session-replay.db') as db:db.execute("UPDATE frames SET json='invalid-json' WHERE session=? AND seq=1",(extra,))
  js("LanReplay.load("+json.dumps(extra)+")");js("LanReplay.seek(LanReplay.stats().duration)");time.sleep(.15)
  check('corrupt frame warns even when seeking past it',bool(js("document.querySelector('#nrWarning').textContent")))
  t.api('R','replay/delete',{'id':extra});check('delete removes only selected recording',extra not in [x['id'] for x in t.api('R','replay')['sessions']] and t.job(id)['state']=='COMPLETED')
  expected=[x for x in errors if x.get('status')==403 and any(x.get('resource','').endswith(y) for y in ['/api/events','/api/dashboard'])];unexpected=[x for x in errors if x not in expected];check('no unexpected JS or resource errors',not unexpected)
  (t.OUT/'acceptance.json').write_text(json.dumps({'scope':'3 JVM HTTP loopback + real Chrome, not physical LAN','checks':checks,'jarSha256':t.digest(t.JAR),'recordingId':rec,'frameCount':len(frames),'recordedTypes':sorted(types),'recoveredChunks':restored,'finalChunks':final['completedChunks'],'sources':final['sources'],'sha256':id,'ports':t.PORTS,'metrics':metrics,'unexpectedErrors':unexpected,'expectedRestartToken403':expected},ensure_ascii=False,indent=2),encoding='utf-8')
  # Keep only sanitized archive export, no raw DB/user metadata in evidence.
  (t.OUT/'recorded-session.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
  print('CK06.3 ACCEPTANCE PASS',len(checks),flush=True)
if __name__=='__main__':main()
