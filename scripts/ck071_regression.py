"""CK06 full functional regression. Explicitly never records or exports video."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'CUOI_KY/CK07_1/evidence/regression';OUT.mkdir(parents=True,exist_ok=True)
def run(name,code,args=()):
 print('RUN',name,flush=True);result=subprocess.run([sys.executable,'-X','utf8','-c',code,*args],cwd=ROOT/'scripts',capture_output=True)
 (OUT/(name+'.log')).write_bytes(result.stdout+result.stderr);print(name,result.returncode,flush=True)
 if result.returncode:print((result.stdout+result.stderr).decode('utf-8',errors='replace')[-5000:],flush=True);raise SystemExit(result.returncode)
def adapt(name):
 code=(ROOT/'scripts'/(name+'.py')).read_text(encoding='utf-8')
 for old in ['ck061_helpers','ck062_helpers','ck063_helpers','ck064_helpers']:code=code.replace('import '+old+' as t','import ck071_helpers as t')
 code=code.replace('import ck071_helpers as t','import ck071_helpers as t\nt.OUT=t.ROOT/"CUOI_KY/CK07_1/evidence/regression";t.OUT.mkdir(parents=True,exist_ok=True)')
 for old in ['ck062-live-','ck063-live-','ck064-live-']:code=code.replace(old,'ck071-live-')
 for old in ['CK06_1','CK06_2','CK06_3','CK06_4']:code=code.replace('CUOI_KY/'+old+'/evidence','CUOI_KY/CK07_1/evidence/regression')
 # Save only necessary state screenshots. Assertions and live application behavior remain.
 needle='def shot(name): (t.OUT/(name+".png")).write_bytes'
 if needle in code:code=code.replace(needle,'def shot(name): name in ["01_Network_Light","01_Dashboard_Light","05_WAITING","06_RECOVERY","07_COMPLETED_SHA256","Presentation_1366_Dark","Guide_04","Guide_19"] and (t.OUT/(name+".png")).write_bytes')
 if name in ['ck064_acceptance','ck064_guided']:code=code.replace('evidence/regression"','evidence/regression/ck064-root"')
 if name=='ck062_acceptance':
  old="  def wait(code,timeout=35):return t.until(lambda:js(code),timeout)"
  diagnostic="  def wait(code,timeout=35):\n   try:return t.until(lambda:js(code),timeout)\n   except TimeoutError:\n    detail={'expression':code,'client':js('({selected:LanNetwork.selected(),network:LanNetwork.stats(),live:LanLive})'),'backendJobs':[{'id':j['id'],'state':j['state'],'chunks':j['completedChunks']} for j in t.api('R','status')['jobs']],'events':t.api('R','dashboard').get('events')}\n    (t.OUT/'failed-wait-diagnostics.json').write_text(json.dumps(detail,indent=2),encoding='utf-8');raise"
  code=code.replace(old,diagnostic)
  start=code.index('  video=js(');end=code.index('  duration=time.monotonic()-begin;',start)
  code=code[:start]+'  js("document.querySelector(\'#nvPlay\').click()");time.sleep(1.5)\n'+code[end:]
 if name=='ck064_guided':
  code=code.replace("  for dark in [False,True]:","  js('LanGuided.seek(25000)')\n  for dark in [False,True]:")
  code='\n'.join(line for line in code.splitlines() if "'guided-chapters.json'" not in line)+'\n'
  code='\n'.join(line+";js('LanGuided.seek(25000)')" if 'js(\"document.body.classList.\"' in line else line for line in code.splitlines())+'\n'
  # This is an in-app motion check, not a shortened/hidden video export.
  start=code.index('  supported=js(');end=code.index('  #',start) if '  #' in code[start:] else -1
  tail=code.index("  js('LanGuided.close()')",start)
  code=code[:start]+"  js('LanGuided.seek(25000);LanGuided.play()');time.sleep(1.2);motion=js('LanGuided.stats()');check('guided motion advances inside application',motion['time']>500 and motion['renderFrames']>10)\n  js('LanGuided.seek(148000);LanGuided.play()');time.sleep(2.4);stats=js('LanGuided.stats()');check('guided autoplay reaches conclusion from final chapter',stats['chapter']==19 and not stats['playing'])\n  check('guidance sends no POST controls',not [x for x in network[mark:] if x['method']=='POST' and '/api/' in x['url']])\n"+code[tail:]
  start=code.index("  (t.OUT/'guided.json').write_text(");end=code.index("if __name__",start)
  code=code[:start]+"  (t.OUT/'guided-functional.json').write_text(json.dumps({'scope':'in-app functional and motion checks only, no video generation','checks':checks,'jarSha256':t.digest(t.JAR),'unexpectedErrors':unexpected,'motion':motion},ensure_ascii=False,indent=2),encoding='utf-8')\n  print('GUIDED FUNCTIONAL PASS',len(checks),flush=True)\n"+code[end:]
 if "new MediaRecorder" in code:raise RuntimeError("Video export prohibited in FINAL functional runner")
 if name=='ck062_acceptance':
  code=code.replace('  fast=t.addfile(', '  js("window.__trace=[];window.__originalEvent=LanNetwork.event;LanNetwork.event=e=>{let b=LanNetwork.selected();window.__originalEvent(e);window.__trace.push({type:e.type,job:e.jobId,age:Date.now()-e.timestamp,before:b,after:LanNetwork.selected()});if(window.__trace.length>200)window.__trace.shift()}")\n  fast=t.addfile(')
  code=code.replace("'client':js(","'trace':js('window.__trace'),'client':js(")
 return code.replace("shutil.rmtree(root)","None # retain test directory under latest ZIP-only cleanup instruction").replace("max_size=16000000)","max_size=16000000,ping_interval=None)").replace("educational lab actual Canvas MediaRecorder","Protocol Lab in-app motion only; no recording")
names=['ck064_acceptance','ck062_ck061_regression','ck062_acceptance','ck062_sse_lifecycle','ck062_faults','ck062_restart_audit','ck062_tab_lifecycle','ck064_guided']
if '--from-suite' in sys.argv:names=names[names.index(sys.argv[sys.argv.index('--from-suite')+1]):]
if '--only-suite' in sys.argv:names=[sys.argv[sys.argv.index('--only-suite')+1]]
for name in names:run(name,adapt(name))
if '--only-suite' in sys.argv:raise SystemExit(0)
for name in ['ck062_animation_unit.cjs','ck064_protocol_unit.cjs']:
 code=(ROOT/'scripts'/name).read_text().replace('LanCharts:{','LanReplay:{activate(){},render(){}},LanCharts:{').replace('path.resolve(__dirname,"..")','process.cwd()')
 for old in ['CK06_2','CK06_4']:code=code.replace('CUOI_KY/'+old+'/evidence','CUOI_KY/CK07_1/evidence/regression')
 result=subprocess.run(['node','-e',code],cwd=ROOT,capture_output=True);(OUT/(name+'.log')).write_bytes(result.stdout+result.stderr);print(name,result.returncode,flush=True)
 if result.returncode:print(result.stderr.decode(),flush=True);raise SystemExit(result.returncode)
probe=ROOT/'target/ck071-probe'
prep=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/portable/Prepare-TestProbe.ps1'),'-OutputDirectory','target/ck071-probe','-JavaHome',str(__import__('java_tools').java_tool('jlink').resolve().parent.parent)],cwd=ROOT,capture_output=True);(OUT/'prepare-probe.log').write_bytes(prep.stdout+prep.stderr)
if prep.returncode:raise SystemExit(prep.returncode)
code=(ROOT/'scripts/ck062_secure_smoke.py').read_text().replace('CUOI_KY/CK06_2/evidence','CUOI_KY/CK07_1/evidence/regression')
idx=code.index('  t.api("R","pairing/revoke",');code=code[:idx]+"  archive=t.api('R','replay/start',{'job':id})['id'];time.sleep(1.3);t.api('R','replay/stop',{})\n  check('secure gateway recording API',any(r['id']==archive for r in t.api('R','replay')['sessions']))\n  check('secure gateway replay frames read only',t.api('R','replay/frames?id='+archive)['readOnly'])\n"+code[idx:]
run('secure',code,['--probe',str(probe)])
print('ALL FUNCTIONAL REGRESSIONS COMPLETE; no video exported',flush=True)
