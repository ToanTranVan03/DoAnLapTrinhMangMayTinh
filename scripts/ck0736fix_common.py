"""Isolated CK0736-FIX receipts. Never change Git or historical evidence."""
import ck0736_run as c
from pathlib import Path
import json,time,shutil,os,re
c.E=c.R/'CUOI_KY/CK07_3_6_FIX';c.E.mkdir(exist_ok=True)
c.V=c.E/'evidence';c.V.mkdir(exist_ok=True)
c.S=c.R/'target/ck0736fix';c.S.mkdir(exist_ok=True)
E,V,S,R=c.E,c.V,c.S,c.R
def save(name,value):c.save(name,value)
def load(name):return json.loads((V/name).read_text(encoding='utf-8-sig'))
def cleanlog(text):
 text=re.sub(r'(?im)(token|password|secret|X-Lan-Token)(\s*[=:]\s*|\s+)[^\s"<>]+',r'\1=[REDACTED]',text)
 return re.sub(r'(?i)(#token=)[^\s]+',r'\1[REDACTED]',text)
def checkpoint(name,status,**kw):
 p=V/'progress.json';data=json.loads(p.read_text()) if p.exists() else {}
 data[name]=dict(status=status,at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),**kw);save('progress.json',data)
 (E/'CK07_3_6_FIX_PROGRESS.md').write_text('# CK07.3.6-FIX — Tiến độ kỹ thuật\n\n'+'\n'.join('- **'+k+'**: '+v['status']+'; '+v['at'] for k,v in data.items())+'\n\nChỉ kết luận từ receipt. Không đóng gói, commit hoặc push.\n',encoding='utf8')
if not (V/'baseline.json').exists():
 assert c.git('branch','--show-current')=='feature/final-project'
 save('baseline.json',dict(epoch=time.time(),free=shutil.disk_usage(R).free,head=c.git('rev-parse','HEAD'),main=c.git('rev-parse','main'),tag=c.git('rev-parse','midterm-group6-v1'),status=c.git('status','--porcelain=v1','--untracked-files=all'),source=c.source(),jar=c.sha(c.D/'app/lan-transfer.jar')))
assert shutil.disk_usage(R).free>8*2**30
c.checkpoint=checkpoint
