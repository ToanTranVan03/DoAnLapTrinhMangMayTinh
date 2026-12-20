import ck0736_run as c
import json,base64,time,traceback
from pathlib import Path
h=c.harness('mp3-decoder',32930)
owner=json.loads((c.V/'owner-data-retest.json').read_text(encoding='utf8'));root=Path(owner['sandbox'])
paths=[next((root/r/'shared').glob('*.mp3')) for r in 'AB']+[next((root/'R/downloads').glob('*.mp3'))]
hashes=[h.digest(p) for p in paths];assert len(set(hashes))==1
try:
 h.browser();h.cdp('Runtime.enable');h.cdp('Page.navigate',{'url':'data:text/html,<meta charset=utf-8><title>CK0736 Audio Decoder</title>'});time.sleep(.3)
 expr="""(async()=>{const raw=atob(DATA), b=Uint8Array.from(raw,x=>x.charCodeAt(0));const ctx=new AudioContext();const buffer=await ctx.decodeAudioData(b.buffer.slice(0));const a=new Audio();a.muted=true;a.src=URL.createObjectURL(new Blob([b],{type:'audio/mpeg'}));document.body.append(a);let playback;try{await a.play();await new Promise(r=>setTimeout(r,700));playback={time:a.currentTime,duration:a.duration,error:a.error};}catch(e){playback={name:e.name,message:e.message,code:e.code,error:a.error};}a.pause();await ctx.close();return {decoded:{duration:buffer.duration,channels:buffer.numberOfChannels,sampleRate:buffer.sampleRate},playback};})().catch(e=>({error:{name:e.name,message:e.message,code:e.code}}))""".replace('DATA',json.dumps(base64.b64encode(paths[-1].read_bytes()).decode()))
 result=h.cdp('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True,'userGesture':True})
 c.save('mp3-decoder-detail.json',dict(hashes=hashes,result=result))
 print(json.dumps(result,ensure_ascii=True),flush=True)
finally:h.close()
