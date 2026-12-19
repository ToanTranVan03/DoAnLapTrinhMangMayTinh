"""Focused real-browser regression: a new fast job must replace the completed selected job.
Default 20 independent child runs. --runs 1 is a small smoke; no video is created.
"""
from pathlib import Path
import argparse,subprocess,sys,json,os,time,shutil
parser=argparse.ArgumentParser();parser.add_argument('--runs',type=int,default=20);parser.add_argument('--case',action='store_true');args=parser.parse_args()
R=Path(__file__).resolve().parents[1];O=R/'CUOI_KY/CK07_1/evidence/selection-public';O.mkdir(parents=True,exist_ok=True)
if not args.case:
 results=[]
 for i in range(args.runs):
  with (O/(str(i)+'.log')).open('wb') as log:q=subprocess.run([sys.executable,'-X','utf8',__file__,'--case'],cwd=R,stdout=log,stderr=subprocess.STDOUT)
  results.append({'run':i+1,'exitCode':q.returncode});(O/'results.json').write_text(json.dumps(results,indent=2));print(i+1,q.returncode,flush=True)
  if q.returncode:raise SystemExit(q.returncode)
 raise SystemExit(0)
import ck071_final_helpers as t
import requests
from websockets.sync.client import connect
chrome=ws=None;seq=0
try:
 for role in 'ABR':t.start(role)
 t.api('R','peers',{'peers':t.URL['A']+'\n'+t.URL['B']})
 profile=t.WORK/'chrome';chromePath=os.environ.get('CHROME_BINARY') or str(Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe')
 chrome=subprocess.Popen([chromePath,'--headless=new','--disable-gpu','--disable-background-networking','--disable-component-update','--disable-features=OptimizationGuideModelDownloading,OptimizationHints,MediaRouter','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),t.URL['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 t.until(lambda:(profile/'DevToolsActivePort').exists());port=(profile/'DevToolsActivePort').read_text().splitlines()[0];tab=t.until(lambda:next((x for x in requests.get('http://127.0.0.1:'+port+'/json').json() if x['type']=='page'),None));ws=connect(tab['webSocketDebuggerUrl'],max_size=16000000,ping_interval=None)
 def command(method,params=None):
  global seq
  seq+=1;ws.send(json.dumps({'id':seq,'method':method,'params':params or {}}))
  while True:
   msg=json.loads(ws.recv(timeout=30))
   if msg.get('id')==seq:return msg.get('result',{})
 def js(code):return command('Runtime.evaluate',{'expression':code,'returnByValue':True,'awaitPromise':True}).get('result',{}).get('value')
 t.until(lambda:js('!!window.LanLive&&!!window.LanNetwork'));js('go(10)');t.until(lambda:js('LanLive.healthy'))
 for i in range(2):
  id=t.addfile('Selection-fast-'+str(i)+'.bin',1048576,'CK071_SELECTION_'+str(i));t.enqueue(id);t.until(lambda:t.completed([id]));t.until(lambda:js('LanNetwork.selected()')==id);assert t.digest(t.job(id)['output'])==id;print('PASS selected new completed job',i+1,flush=True)
finally:
 if ws:
  try:command('Browser.close');ws.close()
  except Exception:pass
 if chrome:
  try:chrome.wait(timeout=12)
  except subprocess.TimeoutExpired:chrome.terminate();chrome.wait(timeout=10)
 t.cleanup();assert t.WORK.resolve().parent==(R/'target').resolve() and not t.WORK.is_junction() and not t.WORK.is_symlink();shutil.rmtree(t.WORK)
