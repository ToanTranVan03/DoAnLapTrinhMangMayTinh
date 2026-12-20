from ck0736fix_common import *
import psutil,zipfile,subprocess,traceback
assert load('build.json')['status']=='PASS'
for p in psutil.process_iter(['cwd','name']):
 if p.info['cwd'] and Path(p.info['cwd']).resolve()==c.D.resolve() and (p.info['name'] or '').lower() in ['java.exe','javaw.exe']:raise RuntimeError('Trial root already in use')
shutil.copy2(S/'maven/lan-transfer.jar',c.D/'app/lan-transfer.jar');shutil.copy2(S/'maven/lan-transfer.jar',R/'target/lan-transfer.jar')
c.updateManifest()
save('final-source.json',dict(source=c.source(),jar=c.sha(c.D/'app/lan-transfer.jar'),launcher=c.sha(c.D/'app/launcher.jar')))
os.environ['CK0736_PHASE']='final'
results=[]
for case in ['functional','fast','audit','tour','boundary','dense']:
 try:
  c.command([__import__('sys').executable,'-X','utf8',R/'scripts/ck0736fix_web.py',case],'web-'+case+'-console.log',timeout=360);status='PASS'
 except Exception:status='FAIL'
 results.append(dict(case=case,status=status));save('web-regression.json',results)
checkpoint('web-regression','PASS' if all(x['status']=='PASS' for x in results) else 'FAIL')
