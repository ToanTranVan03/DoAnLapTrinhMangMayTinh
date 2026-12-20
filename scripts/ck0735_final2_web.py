from pathlib import Path
import os,sys,json,traceback
os.environ['CK734_FIX']='1'
import ck0734 as h
root=Path(__file__).resolve().parents[1]
base=root/'target/ck0735-final2-evidence'
h.E=base/('web-'+h.case);h.E.mkdir(exist_ok=True)
h.OUT=h.E;(h.E/'screenshots').mkdir(exist_ok=True)
h.save('run-owner.json',{'sandbox':str(h.W),'run':h.run,'case':h.case})
try:
 if h.case in ('after','dense'):
  source=Path(__file__).with_name('ck0734fix.py').read_text(encoding='utf8')
  source=source.rsplit("\ntry:\n if case in",1)[0] if "\ntry:\n if case in" in source else source.rsplit(chr(10)+'try:'+chr(10)+' if case in',1)[0]
  exec(compile(source,'ck0734fix.py','exec'),h.__dict__)
  if h.case=='after':h.boundary()
  else:h.real()
 else:
  h.init();h.openui();getattr(h,h.case)()
  if h.case=='functional':
   matrix=json.loads((h.E/'matrix.json').read_text())
   assert len(matrix)==352 and all(row[5] for row in matrix)
  if h.case=='fast':
   rows=json.loads((h.E/'fast.json').read_text())
   assert len(rows)==20 and all(row[1]==row[2]==row[3] for row in rows)
 h.save('receipt.json',{'status':'PASS','checks':h.CHECKS})
except Exception:
 h.save('receipt.json',{'status':'FAIL','trace':traceback.format_exc(),'checks':h.CHECKS});raise
finally:h.finish()
