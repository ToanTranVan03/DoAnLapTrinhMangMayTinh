"""Additional real backend/recording QA; native UI never substituted with Chrome directories."""
import ck0736_final_fix as q
from ck0736_final_fix import *
import zipfile,msvcrt,xml.etree.ElementTree as ET

def request(h,role,path,form):
 import requests
 return requests.post(h.U[role]+'/api/'+path,headers={'Origin':h.U[role],'X-Lan-Token':h.TOKENS[role]},data=form,timeout=15)
def get(h,k,role='R'):return next((x for x in h.api(role,'status')['jobs'] if x['id']==k),None)
def completed(h,k,role='R'):
 row=h.until(lambda:(j if (j:=get(h,k,role)) and j['state']=='COMPLETED' and not j['running'] else None),90);assert sha(row['output'])==k;return row

def discovery():
 h=q.harness('discovery-cases',34600);q.checkpoint('discovery-cases','RUNNING');rows=[]
 def collect(name,files,online):
  d=h.api('R','discover',{});assert len(d['files'])==files and sum(bool(x['online']) for x in d['health'])==online;rows.append({'case':name,'result':d});h.save('cases.json',rows)
 try:
  h.init();h.api('R','peers',{'peers':''});collect('no-source',0,0);h.api('R','peers',{'peers':h.PEER['A']});collect('one-empty',0,1)
  h.api('R','peers',{'peers':h.PEER['A']+'\n'+h.PEER['B']});collect('both-empty',0,2);k=h.fixture('discovery-known.txt',2049,'A');collect('one-full-one-empty',1,2);h.fixture('discovery-known.txt',2049);collect('both-full',1,2)
  h.down('A');collect('paired-offline',1,1);h.up('A');collect('just-started',1,2)
  h.proc['B'].terminate();h.proc['B'].wait(10);collect('abrupt-source-stop',1,1);h.up('B');collect('source-returned',1,2)
  b=h.api('B','device-info')['deviceId'];h.api('R','pairing/revoke',{'device':b});collect('untrusted-revoked',1,1)
  h.api('B','pairing/request',{'endpoint':h.PEER['R']});r=h.api('B','pairing')['requests'][-1];h.api('R','pairing/decide',{'id':r['id'],'code':r['code'],'accept':'true'});collect('paired-again',1,2)
  h.api('R','peers',{'peers':'\n'.join([h.PEER['A'],h.PEER['A'],h.PEER['B'],h.PEER['B']])});d=h.api('R','discover',{});assert len(d['health'])==2;collect('duplicates-normalized',1,2)
  # Deliberately incomplete test TLS handshake: not a valid/empty peer.
  listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen();done=threading.Event();port=listener.getsockname()[1]
  def stalled():
   try:
    c,_=listener.accept()
    with c:done.wait(4)
   except OSError:pass
  t=threading.Thread(target=stalled,daemon=True);t.start()
  try:h.api('R','peers',{'peers':h.PEER['A']+'\nhttps://127.0.0.1:'+str(port)});collect('slow-incomplete-TLS-peer',1,1)
  finally:done.set();listener.close();t.join(5)
  q.checkpoint('discovery-cases','PASS',cases=len(rows),cyclesInJava=112)
 except Exception:q.checkpoint('discovery-cases','FAIL',trace=traceback.format_exc());raise
 finally:h.finish()

def formats():
 from PIL import Image,ImageDraw,ImageFont
 h=q.harness('file-formats',34620);q.checkpoint('file-formats','RUNNING');rows=[]
 try:
  h.init();folder=h.W/'A/shared/Thư mục có dấu & khoảng trắng';folder.mkdir();im=Image.new('RGB',(1000,700),'#f6faff');draw=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',40);draw.rounded_rectangle((40,40,960,660),radius=24,fill='#112b49');draw.text((80,110),'LAN Transfer Pro — Nhóm 6',font=font,fill='white');draw.text((80,220),'Tệp kiểm thử truyền thật',font=font,fill='#39dfc0');draw.rectangle((80,350,900,550),fill='#167ca9');draw.text((110,410),'PNG / JPG — HUTECH',font=font,fill='white');im.save(folder/'Ảnh kiểm thử.png');im.convert('RGB').save(folder/'Ảnh kiểm thử.jpg',quality=92)
  (folder/'Văn bản tiếng Việt.txt').write_text('LAN Transfer Pro – Nhóm 6\nKiểm tra nội dung, UTF-8 và SHA-256.\n',encoding='utf8');(folder/'Tệp rỗng.bin').write_bytes(b'')
  for name in ['fixture.zip','Tài liệu.docx']:
   with zipfile.ZipFile(folder/name,'w',zipfile.ZIP_DEFLATED) as z:
    if name.endswith('.zip'):z.writestr('README.txt','LAN Transfer Pro test archive')
    else:
     z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>');z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>');z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>LAN Transfer Pro – Nhóm 6 – Tài liệu kiểm thử</w:t></w:r></w:p></w:body></w:document>')
  # A real minimal PDF with xref offsets, not a renamed text file.
  content=b'BT /F1 24 Tf 60 740 Td (LAN Transfer Pro - Group 6 - test PDF) Tj ET';objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(content)).encode()+b' >>\nstream\n'+content+b'\nendstream'];data=bytearray(b'%PDF-1.4\n');offsets=[0]
  for i,obj in enumerate(objs,1):offsets.append(len(data));data.extend(f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n')
  at=len(data);data.extend(b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{x:010d} 00000 n \n'.encode() for x in offsets[1:])+f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{at}\n%%EOF\n'.encode());(folder/'Tài liệu PDF.pdf').write_bytes(data)
  ff=Path(os.environ.get('LAN_QA_FFMPEG') or shutil.which('ffmpeg') or '');assert ff.is_file(), 'Set LAN_QA_FFMPEG or install FFmpeg on PATH for optional format fixtures'
  # These are tiny format fixtures, not application/demo recordings.
  for name,args in [('Âm thanh tổng hợp.mp3',['-f','lavfi','-i','sine=frequency=440:sample_rate=44100','-t','2','-c:a','libmp3lame']),('Mẫu định dạng.mp4',['-f','lavfi','-i','testsrc2=size=160x90:rate=15','-t','1','-an','-c:v','libx264','-pix_fmt','yuv420p'])]:subprocess.run([str(ff),'-v','error','-y',*args,str(folder/name)],check=True)
  h.openui();h.cdp('Page.navigate',{'url':h.U['A']});h.until(lambda:h.js('!!window.LanLive?.healthy'));h.nav(3);png=folder/'Ảnh kiểm thử.png';h.value('#path',str(png));h.click('#publishFile');key=sha(png);h.until(lambda:any(x['id']==key for x in h.api('R','discover',{})['files']));h.cdp('Page.navigate',{'url':h.U['R']});h.until(lambda:h.js('!!window.LanLive?.healthy'));h.nav(1);h.click('#discover');h.until(lambda:h.js('document.querySelectorAll("[data-download]").length')==1);h.click('[data-download="'+key+'"]');row=completed(h,key);assert sha(row['output'])==key;rows.append({'file':png.name,'id':key,'size':png.stat().st_size,'state':row['state'],'uiManualShare':True})
  h.fixture('Biên 1 MiB.bin',1048576);h.fixture('Khối cuối thiếu.bin',1048576+37);h.fixture('Tệp lớn 256 MiB.bin',256<<20)
  files=[x for x in folder.iterdir() if x!=png]+[h.W/'A/shared'/n for n in ['Biên 1 MiB.bin','Khối cuối thiếu.bin','Tệp lớn 256 MiB.bin']]
  for f in files:
   q.resources('format-'+f.suffix[1:]);key=sha(f)
   for role in 'AB':assert h.api(role,'share',{'path':str(f)})['id']==key
   h.api('R','queue/add',{'id':key});j=completed(h,key);assert sha(j['output'])==key
   if f.suffix in ['.png','.jpg']:Image.open(j['output']).verify()
   if f.suffix in ['.zip','.docx']:
    with zipfile.ZipFile(j['output']) as z:assert z.testzip() is None
   if f.suffix in ['.mp3','.mp4']:subprocess.run([str(ff),'-v','error','-i',j['output'],'-f','null','-'],check=True)
   rows.append({'file':f.name,'id':key,'size':f.stat().st_size,'state':j['state'],'receivedSha256':sha(j['output']),'sources':j['sources']});h.save('formats.json',rows)
  bad=request(h,'A','share',{'path':str(folder/'không tồn tại.bin')});assert bad.status_code==400;rows.append({'case':'missing-manual-path','status':bad.status_code})
  # Test-owned Win32 byte-range lock, without changing ACL or system configuration.
  lock=folder/'Đang khóa.bin';lock.write_bytes(b'locked source file')
  with lock.open('r+b') as f:
   msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
   try:response=request(h,'A','share',{'path':str(lock)});assert response.status_code==400 and 'khóa' in response.json()['error'];rows.append({'case':'locked-file','status':response.status_code,'message':response.json()['error']})
   finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
  assert h.api('A','share',{'path':str(lock)})['id']==sha(lock)
  h.save('formats.json',rows);q.checkpoint('file-formats','PASS',cases=len(rows),native='BLOCKED-NATIVE',multipleSelection='NOT SUPPORTED: FileDialog.setMultipleMode(false)',folderSelection='NOT SUPPORTED: file LOAD dialog',unwritableDirectory='Actual ACL not changed; simulated storage failure covered separately')
 except Exception:q.checkpoint('file-formats','FAIL',trace=traceback.format_exc());raise
 finally:h.finish()

def replay():
 h=q.harness('replay20',34640);q.checkpoint('replay20','RUNNING');rows=[]
 try:
  h.init();h.openui();h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'2048'})
  for i in range(20):
   key=h.fixture('Recording-normal-'+str(i)+'.bin',2<<20,'A' if i==0 else 'AB');h.api('R','peers',{'peers':h.PEER['A'] if i==0 else h.PEER['A']+'\n'+h.PEER['B']});h.api('R','queue/add',{'id':key});sid=h.api('R','replay/start',{'job':key})['id'];j=completed(h,key);h.api('R','replay/stop',{});meta=next(x for x in h.api('R','replay')['sessions'] if x['id']==sid);frames=h.api('R','replay/frames?id='+sid)['frames'];assert meta['gaps']==0 and meta['frames']==len(frames)
   assert [f['seq'] for f in frames]==list(range(1,len(frames)+1));assert all(frames[n]['time']<=frames[n+1]['time'] for n in range(len(frames)-1));assert any(f['event']['type']=='COMPLETED' for f in frames)
   h.nav(10);h.mode('replay');h.js('LanReplay.refresh()');h.js('LanReplay.load('+json.dumps(sid)+')');assert h.js('LanReplay.stats().frames')==len(frames);before=get(h,key)['performance']['networkBytes'];h.click('#nrPlay');time.sleep(.15);h.click('#nrPause');h.value('#nrSpeed',1.5);h.js('LanReplay.seek(LanReplay.stats().duration)');assert h.js('nvProgress.textContent').startswith('2/2');assert not h.js('nrWarning.textContent');h.click('#nrReset');assert h.js('LanReplay.stats().time')==0;assert get(h,key)['performance']['networkBytes']==before
   rows.append({'index':i,'session':sid,'frames':len(frames),'gaps':0,'sha256':sha(j['output']),'sourceSha256':key,'sources':j['sources'],'noPayloadIncreaseDuringReplay':True});h.save('normal20.json',rows);print('record/replay',i+1,'PASS',flush=True)
  h.api('R','replay/delete',{'id':rows[0]['session']});assert all(x['id']!=rows[0]['session'] for x in h.api('R','replay')['sessions']);q.checkpoint('replay20','PASS',normalSessions=20,deletedOwnedTestSession=True,frames=[r['frames'] for r in rows])
 except Exception:
  try:h.save('failure-ui.json',{'warning':h.js('nrWarning.textContent'),'projection':h.js('nvAccessible.textContent'),'stats':h.js('LanReplay.stats()')});h.snap('failure-replay')
  except Exception:pass
  q.checkpoint('replay20','FAIL',trace=traceback.format_exc());raise
 finally:h.finish()

def soak():
 while (S/'visual-review.gate').exists():time.sleep(1)
 q.resources('soak30');q.checkpoint('soak30','RUNNING');h=q.harness('soak30',34660)
 try:
  h.init();h.openui();import inspect
  txt=inspect.getsource(h.stable).replace("if m['sec']>=900:break","if m['sec']>=1800:break")
  txt=txt.replace("  page=routes[i%11];nav(page)","  page=routes[i%11];nav(page)\n  if i%30==0:\n   discovery=api('R','discover',{});assert discovery['files'];actions.add('periodic discovery')\n   with (E/'discovery.jsonl').open('a',encoding='utf8') as out:out.write(json.dumps({'sec':sec,'files':len(discovery['files']),'online':sum(bool(x['online']) for x in discovery['health'])})+'\\n')")
  txt=txt.replace("  if i==26:\n", "  if i==26:\n   before=job();previous=before['completedChunks'];restart();after=job();assert after['state']=='RECOVERY' and after['completedChunks']>=previous;save('restart-checkpoint.json',{'before':{k:before.get(k) for k in ['state','completedChunks','sources','performance','chunkBins','recoveryCount']},'after':{k:after.get(k) for k in ['state','completedChunks','sources','performance','chunkBins','recoveryCount']}});api('R','resume',{'id':fileid});actions.add('Receiver restart/recovery')\n")
  txt=txt.replace("  samples.append(m)","  owner=psutil.Process(proc['R'].pid);m['threads']=owner.num_threads();m['handles']=owner.num_handles();m['sockets']=len(owner.net_connections(kind='tcp'));m['jvmPid']=owner.pid;m['jvmCpuSeconds']=owner.cpu_times().user+owner.cpu_times().system;m['sqliteFiles']={f.name:f.stat().st_size for f in (W/'R').iterdir() if f.is_file() and (f.name.endswith('.db') or f.name.endswith('-wal') or f.name.endswith('-shm'))};m['freeC']=shutil.disk_usage('C:/').free\n  save('running-receipt.json',{'status':'RUNNING','seconds':m['sec'],'hashes':hashes,'samples':len(samples)+1})\n  samples.append(m)")
  exec(compile(txt,'existing-soak-extended-30min','exec'),h.__dict__);h.stable();h.api('R','replay/stop',{});final=h.api('R','status')['jobs'];details=[]
  for job in final:
   assert job['state']=='COMPLETED' and sum(job['sources'].values())==job['chunks']
   hashes={r:sha(h.W/r/'shared'/job['name']) for r in 'AB'};hashes['R']=sha(job['output']);assert len(set(hashes.values()))==1 and hashes['R']==job['id'];details.append({'job':job,'independentHashes':hashes})
  h.save('completed-job-detail.json',details);receipt=json.loads((h.E/'receipt.json').read_text(encoding='utf8'));assert receipt['seconds']>=1800 and receipt['errors']==0;q.checkpoint('soak30','PASS',**receipt)
 except Exception:q.checkpoint('soak30','FAIL',trace=traceback.format_exc());raise
 finally:h.finish()
if __name__=='__main__':globals()[sys.argv[1]]()
