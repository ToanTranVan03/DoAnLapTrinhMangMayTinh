"""One isolated synthetic MP3 acceptance. No voice/video; always save receipt and clean own sandbox."""
import ck071_final_helpers as t
from pathlib import Path
import os,sys,time,json,hashlib,subprocess,shutil,threading,http.server,base64,urllib.parse
import requests,psutil
from websockets.sync.client import connect
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence/final/mp3';OUT.mkdir(parents=True,exist_ok=True)
receipt={'status':'FAIL','scope':'three owned JVMs, HTTP IPv4 loopback and real headless Chrome; not physical LAN or speaker listening','freeBefore':shutil.disk_usage(t.ROOT).free,'generator':'LAME lameenc1.9.0; stereo440/660Hz sine,44100Hz,192kbps,180seconds; no voice or personal recording','encoderReference':'https://github.com/chrisstaite/lameenc'}
chrome=ws=server=None
try:
 assert receipt['freeBefore']>8*2**30
 enc=t.WORK/'encoder';p=subprocess.run([sys.executable,'-m','pip','install','--no-cache-dir','--only-binary=:all:','--target',str(enc),'lameenc==1.9.0'],capture_output=True,timeout=180);(OUT/'encoder-install.log').write_bytes(p.stdout+p.stderr);assert p.returncode==0,'encoder installation failed'
 for role in 'ABR':t.start(role)
 source=t.WORK/'A/shared/CK071-Tin-hieu-tong-hop-180s.mp3'
 generator="""import sys,numpy as np,lameenc
print('lameenc1.9.0, sine only, no voice')
e=lameenc.Encoder();e.set_bit_rate(192);e.set_in_sample_rate(44100);e.set_channels(2);e.set_quality(2)
x=np.arange(44100,dtype=np.float64)/44100;pcm=np.column_stack((np.sin(2*np.pi*440*x),np.sin(2*np.pi*660*x)));pcm=(pcm*8191).astype('<i2').tobytes()
with open(sys.argv[1],'wb') as out:
 for _ in range(180):out.write(e.encode(pcm))
 out.write(e.flush())
"""
 env=os.environ.copy();env['PYTHONPATH']=str(enc);p=subprocess.run([sys.executable,'-c',generator,str(source)],capture_output=True,env=env,timeout=60);(OUT/'encoder.log').write_bytes(p.stdout+p.stderr);assert p.returncode==0,p.stderr.decode(errors='replace')
 receipt['bytes']=source.stat().st_size;assert 3*2**20<=receipt['bytes']<=5*2**20
 with source.open('rb') as f:header=int.from_bytes(f.read(4),'big')
 assert (header>>21)&2047==2047 and (header>>19)&3==3 and (header>>17)&3==1
 rate=[44100,48000,32000,0][(header>>10)&3];bitrate=[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320,0][(header>>12)&15]
 receipt['mpegHeader']={'version':1,'layer':3,'sampleRate':rate,'bitrateKbps':bitrate};assert rate==44100 and bitrate==192
 b=t.WORK/'B/shared'/source.name;shutil.copyfile(source,b)
 id=t.api('A','share',{'path':str(source)})['id'];assert t.api('B','share',{'path':str(b)})['id']==id
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']});t.api('R','settings',{'downloadLimitKiB':'2048','scheduler':'round-robin'});t.enqueue(id,workers='4');t.until(lambda:t.completed([id]),45);job=t.job(id);output=Path(job['output'])
 receipt['sourceContributions']=job['sources'];assert len([n for n in job['sources'].values() if n>0])==2
 def sha(path):
  with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 receipt['SHA256']={'A':sha(source),'B':sha(b),'R':sha(output)};assert len(set(receipt['SHA256'].values()))==1 and receipt['SHA256']['R']==id
 receipt['backend']={'state':job['state'],'completedChunks':job['completedChunks'],'chunks':job['chunks'],'bytes':job['size']};assert sum(job['sources'].values())==job['chunks']
 class Handler(http.server.SimpleHTTPRequestHandler):
  def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(t.WORK/'R/downloads'),**kwargs)
  def log_message(self,fmt,*args):
   with (OUT/'http.log').open('a',encoding='utf-8') as log:log.write((fmt%args)+'\n')
  def do_GET(self):
   if self.path=='/favicon.ico':self.send_response(204);self.end_headers();return
   if self.path=='/':
    body='<meta charset="utf-8"><title>MP3 sandbox</title><h1>Kiểm thử MP3 tín hiệu tổng hợp</h1><p>Máy nhận R — chỉ thử nghiệm loopback</p><audio id="player" controls></audio><pre id="stats"></pre>';data=body.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
   super().do_GET()
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();url='http://127.0.0.1:'+str(server.server_port)
 profile=t.WORK/'chrome';chrome=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--autoplay-policy=no-user-gesture-required','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),t.URL['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 t.until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];entry=t.until(lambda:next((x for x in requests.get('http://127.0.0.1:'+port+'/json').json() if x['type']=='page'),None));ws=connect(entry['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None);seq=0
 def cmd(method,params=None):
  global seq
  seq+=1;ws.send(json.dumps({'id':seq,'method':method,'params':params or {}}))
  while True:
   result=json.loads(ws.recv(timeout=30))
   if result.get('id')==seq:
    if 'error' in result:raise RuntimeError(result['error'])
    return result.get('result',{})
 def js(expression):
  result=cmd('Runtime.evaluate',{'expression':expression,'returnByValue':True,'awaitPromise':True})
  if result.get('exceptionDetails'):raise RuntimeError(result['exceptionDetails'])
  return result.get('result',{}).get('value')
 cmd('Emulation.setDeviceMetricsOverride',{'width':1366,'height':768,'deviceScaleFactor':1,'mobile':False});t.until(lambda:js('!!window.LanLive?.healthy&&!!window.LanDashboard?.state()?.jobs?.length'));js('go(0)');time.sleep(.3);(OUT/'MP3_Receiver.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']))
 cmd('Page.navigate',{'url':url});t.until(lambda:js("document.querySelector('#player')!==null"));fileURL=url+'/'+urllib.parse.quote(output.name)
 expression="""(async()=>{const u=URLVALUE;const ctx=new AudioContext();const raw=await(await fetch(u)).arrayBuffer();const decoded=await ctx.decodeAudioData(raw);const a=document.querySelector('#player');a.src=u;a.muted=true;await a.play();await new Promise(r=>setTimeout(r,1200));const head=a.currentTime;a.pause();a.currentTime=a.duration-3;await new Promise((ok,bad)=>{a.addEventListener('seeked',ok,{once:true});a.addEventListener('error',bad,{once:true})});const start=a.currentTime;await a.play();await new Promise(r=>setTimeout(r,1000));const result={decodedSeconds:decoded.duration,decodedSamples:decoded.length,sampleRate:decoded.sampleRate,contextSampleRate:ctx.sampleRate,channels:decoded.numberOfChannels,headPlayedSeconds:head,tailStart:start,tailPlayedTo:a.currentTime,mediaDuration:a.duration,ready:a.readyState,muted:a.muted,error:a.error?.message};a.pause();await ctx.close();document.querySelector('#stats').textContent=JSON.stringify(result,null,2);return result})()""".replace('URLVALUE',json.dumps(fileURL))
 receipt['browserDecodePlayback']=js(expression);decoded=receipt['browserDecodePlayback'];assert decoded['channels']==2 and decoded['sampleRate']==decoded['contextSampleRate'] and decoded['sampleRate']>0 and 179<decoded['decodedSeconds']<182 and decoded['headPlayedSeconds']>0 and decoded['tailPlayedTo']>decoded['tailStart'] and not decoded.get('error')
 (OUT/'MP3_Decode_Playback.png').write_bytes(base64.b64decode(cmd('Page.captureScreenshot',{'format':'png'})['data']));receipt['status']='PASS';receipt['scratchBytes']=sum(f.stat().st_size for f in t.WORK.rglob('*') if f.is_file());assert receipt['scratchBytes']<3*2**30
except Exception as exc:receipt['error']=repr(exc);raise
finally:
 if ws:
  try:ws.close()
  except Exception:pass
 if chrome and chrome.poll() is None:
  for p in psutil.Process(chrome.pid).children(recursive=True):
   try:p.kill()
   except psutil.NoSuchProcess:pass
  chrome.kill();chrome.wait(timeout=15)
 if server:server.shutdown();server.server_close()
 t.cleanup()
 for f in t.WORK.glob('*.log'):shutil.copyfile(f,OUT/(f.name+'.txt'))
 assert t.WORK.resolve().parent==(t.ROOT/'target').resolve() and t.WORK.name.startswith('ck071-final-live-')
 shutil.rmtree(t.WORK);receipt['sandboxRemoved']=not t.WORK.exists();receipt['freeAfter']=shutil.disk_usage(t.ROOT).free;(OUT/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
