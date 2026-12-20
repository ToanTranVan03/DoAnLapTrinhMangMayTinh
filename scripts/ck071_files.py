"""Actual format and boundary transfers, owned HTTP loopback JVMs only."""
import ck071_helpers as t
from pathlib import Path
import os,json,hashlib,shutil,time,zipfile
from PIL import Image
from docx import Document
from openpyxl import Workbook,load_workbook
from pptx import Presentation
from reportlab.pdfgen.canvas import Canvas
OUT=t.ROOT/'CUOI_KY/CK07_1/evidence';rows=[]
def trial(f,validate=lambda p:None):
 begin=time.monotonic();row={'name':f.name,'bytes':f.stat().st_size,'expected':'COMPLETED, independent SHA-256 and format validation','status':'FAIL'}
 try:
  id=t.api('A','share',{'path':str(f)})['id'];b=t.WORK/'B/shared'/f.name
  os.link(f,b);assert t.api('B','share',{'path':str(b)})['id']==id
  t.enqueue(id);t.until(lambda:t.job(id)['state'] in ['COMPLETED','FAILED'],120)
  job=t.job(id);assert job['state']=='COMPLETED',job['state'];out=Path(job['output']);assert t.digest(out)==t.digest(f);validate(out)
  row.update(status='PASS',actual='COMPLETED, SHA-256 matches, parser succeeded',chunks=job['completedChunks'])
  t.api('R','remove',{'id':id});out.unlink();b.unlink();f.unlink()
 except Exception as e:row['actual']=repr(e)
 row['seconds']=time.monotonic()-begin;rows.append(row);(OUT/'files.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));print(row['name'],row['status'],flush=True)
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']})
 root=t.WORK/'A/shared'
 f=root/'Nội dung tiếng Việt có khoảng trắng.txt';f.write_text('LAN Transfer Pro – Nhóm 6',encoding='utf-8');trial(f,lambda p:p.read_text(encoding='utf-8'))
 f=root/'Mẫu.pdf';c=Canvas(str(f));c.drawString(40,750,'LAN Transfer Pro');c.save();trial(f,lambda p:__import__('pypdf').PdfReader(str(p)))
 f=root/'Mẫu.docx';d=Document();d.add_paragraph('LAN Transfer');d.save(f);trial(f,lambda p:Document(p))
 f=root/'Mẫu.xlsx';w=Workbook();w.active['A1']='LAN Transfer';w.save(f);w.close();trial(f,lambda p:load_workbook(p).close())
 f=root/'Mẫu.pptx';w=Presentation();w.slides.add_slide(w.slide_layouts[6]);w.save(f);trial(f,lambda p:Presentation(p))
 for ext in ['jpg','png']:
  f=root/('Hình ảnh.'+ext);Image.new('RGB',(64,64),'navy').save(f);trial(f,lambda p:Image.open(p).verify())
 f=root/'Mẫu.zip'
 with zipfile.ZipFile(f,'w') as z:z.writestr('readme.txt','LAN Transfer')
 trial(f,lambda p:zipfile.ZipFile(p).testzip())
 for size in [0,1,1048575,1048576,1048577,10*1048576,128*1048576,512*1048576,1024*1048576]:
  assert shutil.disk_usage(t.ROOT).free-size*3>8*2**30,'Insufficient disk guard'
  f=root/('Biên kích thước '+str(size)+'.bin')
  with f.open('wb') as stream:
   remaining=size;block=hashlib.shake_256(str(size).encode()).digest(1048576)
   while remaining:n=min(len(block),remaining);stream.write(block[:n]);remaining-=n
  trial(f)
finally:
 t.cleanup();(OUT/'files-work.txt').write_text(str(t.WORK))
