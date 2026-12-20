import ck071_helpers as t
from pathlib import Path
import json,os,time,hashlib
out=t.ROOT/'CUOI_KY/CK07_1/evidence/resume';rows=[]
def check(name,ok,detail=''):
 rows.append({'name':name,'status':'PASS' if ok else 'FAIL','actual':detail});(out/'names-and-mutation.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));assert ok,name
try:
 for r in 'ABR':t.start(r)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']})
 a=t.WORK/'A/shared';b=t.WORK/'B/shared'
 f=a/'Trùng tên có dấu.bin';f.write_bytes(b'first contents');id1=t.api('A','share',{'path':str(f)})['id']
 g=b/f.name;g.write_bytes(b'different contents');id2=t.api('B','share',{'path':str(g)})['id'];check('same filename different bytes has distinct identity',id1!=id2)
 g=b/('Tên dài '+'x'*140+'.bin');g.write_bytes(f.read_bytes());id3=t.api('B','share',{'path':str(g)})['id'];check('different filename same bytes has same identity',id1==id3)
 t.enqueue(id1);t.until(lambda:t.completed([id1]),30);check('Vietnamese and long source filename transfer hash',t.digest(t.job(id1)['output'])==id1)
 t.enqueue(id2);t.until(lambda:t.completed([id2]),30);check('same filename independent identities both preserved',t.digest(t.job(id2)['output'])==id2 and t.digest(t.job(id1)['output'])==id1)
 data=hashlib.shake_256(b'CK071_MUTATION').digest(3*1048576)
 f=a/'Nguồn thay đổi.bin';g=b/f.name;f.write_bytes(data);g.write_bytes(data);id=t.api('A','share',{'path':str(f)})['id'];assert t.api('B','share',{'path':str(g)})['id']==id
 t.api('R','settings',{'downloadLimitKiB':'256','scheduler':'round-robin'});t.enqueue(id,workers='1');t.until(lambda:t.job(id)['completedChunks']>=1,30)
 with f.open('r+b') as stream:stream.seek(2*1048576);stream.write(b'changed while downloading')
 t.until(lambda:t.completed([id]),60);j=t.job(id);check('source changed mid-transfer never corrupts final output',t.digest(j['output'])==id and t.digest(f)!=id,'sourceB remains original; output hash matches original')
finally:t.cleanup()
