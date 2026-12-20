"""Secure loopback: new real formats, boundaries, algorithms and repeated recovery."""
import ck0736_run as c
import os,sys,time,json,shutil,hashlib,subprocess,traceback,zipfile,wave,math,struct,base64
from pathlib import Path
RETEST=os.getenv('CK0736_RETEST')=='1'
h=c.harness('data-retest' if RETEST else 'data',32430);rows=[]
def receipt(row):
 rows.append(row);c.save('data-retest.json' if RETEST else 'data-tests.json',rows);print(row['id'],row['status'],flush=True)
def get(k):return next(x for x in h.api('R','status')['jobs'] if x['id']==k)
def wait(k,state='COMPLETED',seconds=180):return h.until(lambda:(j if (j:=get(k))['state']==state else None),seconds)
def generate(path,n):
 block=hashlib.shake_256(path.name.encode()).digest(1048576)
 with path.open('wb') as f:
  for i in range(n//len(block)):f.write(block)
  f.write(block[:n%len(block)])
def shared(p,roles='AB'):
 for r in roles:
  q=h.W/r/'shared'/p.name
  if q!=p:os.link(p,q)
  assert h.api(r,'share',{'path':str(q)})['id']==h.digest(p)
 return h.digest(p)
def clean(p,k):
 j=get(k);out=Path(j['output']);assert out.resolve().is_relative_to((h.W/'R/downloads').resolve())
 h.api('R','remove',{'id':k})
 for q in [p,h.W/'B/shared'/p.name,out]:
  if q.exists():q.unlink()
def transfer(p,validate=None,roles='AB',scheduler='round-robin',label=None):
 row=dict(id=label or p.name,status='FAIL',size=p.stat().st_size,algorithm=scheduler,scope='HTTPS/mTLS loopback',unit='transfer')
 try:
  h.api('R','settings',{'scheduler':scheduler,'downloadLimitKiB':'0'});h.api('R','peers',{'peers':'\n'.join(h.PEER[r] for r in roles)})
  k=shared(p,roles);start=time.monotonic();h.api('R','queue/add',{'id':k,'workers':'4'});j=wait(k)
  hashes=[h.digest(h.W/r/'shared'/p.name) for r in roles]+[h.digest(j['output'])];assert all(x==k for x in hashes)
  assert j['completedChunks']==j['chunks'] and j['size']==p.stat().st_size
  if validate:validate(Path(j['output']))
  if p.stat().st_size>=4*1048576 and roles=='AB':assert sum(v>0 for v in j['sources'].values())==2,j['sources']
  row.update(status='PASS',hashes=hashes,chunks=j['chunks'],sources=j['sources'],seconds=time.monotonic()-start)
  receipt(row);clean(p,k)
 except Exception:row['trace']=traceback.format_exc();receipt(row)
def decodeMedia(p,kind):
 h.cdp('Page.navigate',{'url':'data:text/html,<meta charset=utf-8><title>CK0736 Media Decoder</title>'});time.sleep(.2)
 raw=base64.b64encode(p.read_bytes()).decode('ascii');mime='audio/mpeg' if kind=='audio' else 'video/mp4'
 expr="(async()=>{const raw=atob(DATA),b=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)b[i]=raw.charCodeAt(i);const el=document.createElement(KIND),url=URL.createObjectURL(new Blob([b],{type:MIME}));el.muted=true;el.src=url;document.body.append(el);await new Promise((ok,bad)=>{el.onloadedmetadata=ok;el.onerror=bad});await el.play();await new Promise(ok=>setTimeout(ok,600));const result={duration:el.duration,time:el.currentTime,error:el.error};el.pause();el.remove();URL.revokeObjectURL(url);return result})()".replace('DATA',json.dumps(raw)).replace('KIND',json.dumps(kind)).replace('MIME',json.dumps(mime))
 result=h.js(expr);assert result['duration']>0 and result['time']>0 and not result['error'],result;c.save('decode-'+kind+'.json',result)
 h.cdp('Page.navigate',{'url':h.U['R']});h.until(lambda:h.js('!!window.LanLive?.healthy'),12)
def formats():
 from PIL import Image
 from docx import Document
 from openpyxl import Workbook,load_workbook
 from pptx import Presentation
 from reportlab.pdfgen.canvas import Canvas
 root=h.W/'A/shared'
 for ext,content in [('txt','Dữ liệu Nhóm 6'),('csv','ten,gia_tri\nNhóm 6,123'),('json',json.dumps({'nhom':6,'noiDung':'Tiếng Việt'},ensure_ascii=False)),('', 'Không có phần mở rộng')]:
  p=root/('Tiếng Việt # & (kiểm thử)..'+('.'+ext if ext else ''));p.write_text(content,encoding='utf8');transfer(p,lambda q:q.read_text(encoding='utf8'))
 p=root/'Học thuật.pdf';a=Canvas(str(p));a.drawString(36,750,'Synthetic CK0736 test');a.save();transfer(p,lambda q:__import__('pypdf').PdfReader(str(q)))
 p=root/'Nội dung.docx';a=Document();a.add_paragraph('Dữ liệu tổng hợp CK0736');a.save(p);transfer(p,lambda q:Document(q))
 p=root/'Bảng tính.xlsx';a=Workbook();a.active['A1']='CK0736';a.save(p);a.close();transfer(p,lambda q:load_workbook(q).close())
 p=root/'Trình chiếu.pptx';a=Presentation();a.slides.add_slide(a.slide_layouts[6]);a.save(p);transfer(p,lambda q:Presentation(q))
 for ext in ['jpg','png','gif']:
  p=root/('Hình ảnh.'+ext);Image.new('RGB',(100,100),'navy').save(p);transfer(p,lambda q:Image.open(q).verify())
 p=root/'Gói tổng hợp.zip'
 with zipfile.ZipFile(p,'w') as z:z.writestr('Du lieu.txt','CK0736 synthetic')
 transfer(p,lambda q:zipfile.ZipFile(q).testzip())
 p=root/'Tín hiệu tổng hợp.wav'
 with wave.open(str(p),'wb') as w:w.setparams((1,2,16000,16000,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',int(10000*math.sin(i*2*math.pi*440/16000))) for i in range(16000)))
 transfer(p,lambda q:wave.open(str(q)).close())
 try:
  encoder=c.S/'encoder';c.command([sys.executable,'-m','pip','install','--disable-pip-version-check','--no-cache-dir','--only-binary=:all:','--target',encoder,'lameenc==1.9.0','--retries','1'],'mp3-encoder.log',timeout=180)
  sys.path.insert(0,str(encoder));import lameenc,numpy as np
  enc=lameenc.Encoder();enc.set_in_sample_rate(44100);enc.set_channels(1);enc.set_bit_rate(192);p=root/'Âm thanh tổng hợp.mp3'
  with p.open('wb') as f:
   signal=(np.sin(2*np.pi*440*np.arange(44100)/44100)*8000).astype('<i2').tobytes()
   for i in range(180):f.write(enc.encode(signal))
   f.write(enc.flush())
  transfer(p,lambda q:decodeMedia(q,'audio'))
 except Exception:receipt(dict(id='MP3',status='BLOCKED',unit='format',trace=traceback.format_exc()))
 p=root/'Video thử nghiệm đã có.mp4';existing=c.R/'DEMO_VIDEO_NHOM_6/Demo_LAN_Nhom_6.mp4'
 if existing.exists():shutil.copyfile(existing,p);transfer(p,lambda q:decodeMedia(q,'video'))
 else:receipt(dict(id='MP4',status='BLOCKED',unit='format',reason='No permitted fixture; no new video generated'))
def boundaries():
 for n in [0,1,1024,102400,1048575,1048576,1048577,2097152,5<<20,16<<20,32<<20,64<<20,128<<20,256<<20,512<<20,1<<30]:
  if shutil.disk_usage(c.R).free<8*2**30+3*n:receipt(dict(id='size-'+str(n),status='BLOCKED',reason='8 GiB guard',unit='boundary'));continue
  p=h.W/'A/shared'/('Kích thước '+str(n)+'.bin');generate(p,n);transfer(p,label='size-'+str(n))
def algorithms():
 for algo in ['round-robin','rarest-first','adaptive']:
  for roles in ['A','B','AB']:
   p=h.W/'A/shared'/(algo+'-'+roles+'.bin');generate(p,16<<20);transfer(p,scheduler=algo,roles=roles,label=algo+'-'+roles)
 h.api('R','peers',{'peers':'\n'.join(h.PEER[r] for r in 'AB')})
def recovery():
 for progress in [.10,.25,.50,.75,.95]:
  row=dict(id='recovery-'+str(progress),unit='recovery',status='FAIL')
  try:
   h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'2048'});p=h.W/'A/shared'/('Phục hồi '+str(progress)+'.bin');generate(p,32<<20);k=shared(p);h.fileid=k
   h.api('R','queue/add',{'id':k});h.until(lambda:get(k)['completedChunks']>=max(1,int(32*progress)),90)
   before=get(k);h.restart();after=get(k);c.save('recovery-observed-'+str(progress)+'.json',dict(before=before,after=after))
   assert after['state']=='RECOVERY' and after['completedChunks']>=before['completedChunks']
   h.api('R','resume',{'id':k});j=wait(k);assert h.digest(j['output'])==k
   row.update(status='PASS',before=before['completedChunks'],restored=after['completedChunks'],final=j['completedChunks'],sources=j['sources'],sha256=k);receipt(row);clean(p,k)
  except Exception:row['trace']=traceback.format_exc();receipt(row)
def queue():
 h.api('R','settings',{'scheduler':'adaptive','downloadLimitKiB':'0'})
 for count in [1,2,5,10,20,50]:
  row=dict(id='queue-'+str(count),unit='queue-batch',status='FAIL');ids=[]
  try:
   h.api('R','queue/settings',{'maxConcurrent':'2'})
   for i in range(count):
    p=h.W/'A/shared'/('Hàng đợi '+str(count)+' '+str(i)+'.bin');generate(p,32768+i);k=shared(p);h.api('R','queue/add',{'id':k});ids.append((p,k))
   h.until(lambda:all(get(k)['state']=='COMPLETED' for p,k in ids),120)
   for p,k in ids:assert h.digest(get(k)['output'])==k
   row.update(status='PASS',completed=len(ids),integrity=h.api('R','database')['integrity']);receipt(row)
   for p,k in ids:clean(p,k)
  except Exception:row['trace']=traceback.format_exc();receipt(row)
try:
 h.init();h.openui()
 if RETEST:
  import requests
  c.save('media-app-csp.json',{'policy':requests.get(h.U['R']).headers.get('Content-Security-Policy'),'reason':'Decode fixture in dedicated test document, not app CSP; app has no media preview feature'})
  for name,kind in [('Âm thanh tổng hợp.mp3','audio'),('Video thử nghiệm đã có.mp4','video')]:
   old=c.V/'owner-data.json';owner=json.loads(old.read_text(encoding='utf8'));original=Path(owner['sandbox'])/'A/shared'/name
   p=h.W/'A/shared'/name;shutil.copy2(original,p);transfer(p,lambda q:decodeMedia(q,kind))
  recovery()
 else:formats();boundaries();algorithms();recovery();queue()
 c.save('database-health.json',h.api('R','database'))
 c.checkpoint('data-retest' if RETEST else 'data-tests','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',counts={s:sum(r['status']==s for r in rows) for s in ['PASS','FAIL','BLOCKED']})
finally:h.finish()
