"""Reproduce current Windows build acceptance from this source tree only.
Requires an already built Maven target, JDK21+, Python QA requirements, Node and Chrome.
Creates only isolated test data under target/git-source-verify. No Git mutation.
"""
from pathlib import Path
import argparse,os,sys,subprocess,time,json,types,hashlib,re,socket,shutil
A=argparse.ArgumentParser();A.add_argument('--mode',choices=['full','smoke'],default='smoke');A.add_argument('--base',type=int,default=30220);A.add_argument('--cases',default='');a=A.parse_args()
R=Path(__file__).resolve().parents[1];os.chdir(R);S=R/'target/git-source-verify';S.mkdir(parents=True,exist_ok=True);V=S/'evidence';V.mkdir(exist_ok=True)
J=Path(os.environ['JAVA_HOME'])/'bin';CP=str(R/'target/classes')+';'+str(R/'target/lib/*');tmp=S/'temp';tmp.mkdir(exist_ok=True)
os.environ.update(TEMP=str(tmp),TMP=str(tmp),CK734_FIX='1',LAN_TRANSFER_NO_BROWSER='1',PYTHONIOENCODING='utf-8')
os.environ['JAVA_TOOL_OPTIONS']='-Xms16m -Xmx256m -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -Djava.io.tmpdir='+str(tmp)+' -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8'
results=json.loads((V/'receipt.json').read_text(encoding='utf8')) if a.cases and (V/'receipt.json').exists() else []
def save(): (V/'receipt.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
def cmd(name,args,env=None,timeout=600):
 start=time.monotonic()
 with (V/(name+'.log')).open('wb') as out:q=subprocess.run([str(x) for x in args],env=env,stdout=out,stderr=subprocess.STDOUT,timeout=timeout,cwd=R)
 results.append({'case':name,'status':'PASS' if q.returncode==0 else 'FAIL','seconds':time.monotonic()-start});save();assert q.returncode==0,name

def harness(case):
 root=S/(case+'-'+str(time.time_ns()));root.mkdir(exist_ok=True);(root/'evidence').mkdir(exist_ok=True)
 sys.argv=['ck0734.py',case,str(a.base)];h=types.ModuleType('ck0734');h.__file__=str(R/'scripts/ck0734.py');sys.modules['ck0734']=h
 text=(R/'scripts/ck0734.py').read_text(encoding='utf8');lines=text.splitlines()
 for i,line in enumerate(lines):
  if line.startswith('R=Path(__file__)'):lines[i]='R=Path('+repr(str(R))+');E=Path('+repr(str(root/'evidence'))+')';break
 text='\n'.join(lines).replace("W=R/'target'/'ck734'/run",'W=Path('+repr(str(root/'data'))+')')
 exec(compile(text,h.__file__,'exec'),h.__dict__);h.OUT=h.E;(h.OUT/'screenshots').mkdir(exist_ok=True)
 def start(role):
  with (h.W/(role+'.err')).open('ab') as out:p=subprocess.Popen([str(J/'java.exe'),'-cp',CP,'vn.doan.laptrinhmang.Main','--auto-secure','true','--bind','127.0.0.1','--port',h.U[role].rsplit(':',1)[1],'--data',str(h.W/role)],cwd=R,stdout=out,stderr=subprocess.STDOUT)
  try:h.ready(role);return p
  except Exception:
   if p.poll() is None:p.terminate();p.wait(10)
   raise
 h.start=start
 originalApi=h.api
 def api(role,path,form=None):
  value=originalApi(role,path,form)
  if path=='discover':h.save('catalog-last.json',value)
  return value
 h.api=api
 return h

def web(case):
 h=harness(case);start=time.monotonic()
 try:
  if case in ['boundary','dense']:
   text=(R/'scripts/ck0734fix.py').read_text(encoding='utf8').rsplit('\ntry:\n if case in',1)[0].replace('1700000000000',str(int(time.time()*1000)-2000000))
   exec(compile(text,'ck0734fix.py','exec'),h.__dict__);getattr(h,case)()
  else:
   h.init();h.openui()
   if case=='functional':
    h.functional();matrix=json.loads((h.E/'matrix.json').read_text(encoding='utf8'));assert len(matrix)==352 and all(x[5] for x in matrix)
   elif case=='audit':h.audit()
   elif case=='catalog':
    ids=[]
    for role in 'AB':
     path=h.W/role/'shared'/'Same name.bin';path.write_bytes(role.encode()*1024);ids.append(h.api(role,'share',{'path':str(path)})['id'])
    observations=[]
    for _ in range(20):
     data=h.api('R','discover',{});observations.append(data)
     assert all(x['online'] for x in data['health']) and set(ids)=={x['id'] for x in data['files'] if x['name']=='Same name.bin'}
    h.save('catalog20.json',observations)
   else:
    h.fileid=h.fixture('Git clone \u2013 t\u1ec7p m\u1edbi.bin',4<<20);h.api('R','settings',{'scheduler':'round-robin','downloadLimitKiB':'1024'});h.api('R','queue/add',{'id':h.fileid,'workers':'4'});h.api('R','replay/start',{'job':h.fileid});job=h.waitstate('COMPLETED')
    assert h.digest(job['output'])==h.fileid and sum(n>0 for n in job['sources'].values())==2
    assert all(h.digest(h.W/r/'shared'/job['name'])==h.fileid for r in 'AB')
    h.api('R','replay/stop',{});session=h.api('R','replay')['sessions'][0];h.nav(10);h.mode('replay');h.js('LanReplay.load('+json.dumps(session['id'])+')');assert h.js('LanReplay.stats().frames')>0
    h.mode('lab');assert h.js('LanNetwork.lessons().length')==12;h.click('#gdOpen');assert h.js('LanGuided.chapters().length')==20;h.click('#gdClose')
  results.append({'case':case,'status':'PASS','seconds':time.monotonic()-start,'checks':h.CHECKS});save()
 except Exception:
  results.append({'case':case,'status':'FAIL','seconds':time.monotonic()-start});save();raise
 finally:h.finish()

def launcher():
 cp=CP+';'+str(R/'target/desktop-classes');out=S/'component';out.mkdir(exist_ok=True)
 cmd('component-compile',[J/'javac.exe','-encoding','UTF-8','-cp',cp,'-d',out,R/'tools/portable-final/tests/ComponentLifecycle.java'])
 env=dict(os.environ,LAN_TRANSFER_TEST_BASE=str(a.base+100))
 cmd('launcher74',[J/'java.exe','-Dlan.transfer.test=true','-Dlan.transfer.test.hidden=true','-Dlan.transfer.dev.root='+str(S/'launcher'),'-Dlan.transfer.dev.bind=127.0.0.1','-cp',cp+';'+str(out),'ComponentLifecycle',V/'launcher-images'],env,900)
 names=['ASCII','CK0735 Launcher','CK0735 M\u00e1y th\u1eed','\u0110\u1ed3 \u00e1n l\u1eadp tr\u00ecnh m\u1ea1ng','Nh\u00f3m 6 HUTECH','LAN Transfer Pro (Final)','L\u1ed3ng nhau/Th\u01b0 m\u1ee5c c\u00f3 d\u1ea5u']
 for index,name in enumerate(names):
  root=S/'unicode'/name;root.mkdir(parents=True,exist_ok=True);env=dict(os.environ,LAN_TRANSFER_TEST_BASE=str(a.base+200+index*10))
  args=['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(R/'tools/portable-final/RUN.ps1'),'-Development','-DevRoot',str(root),'-JavaHome',str(J.parent),'-ClassPath',CP]
  try:
   cmd('unicode-check-'+str(index),args+['-Action','check'],env,100)
   cmd('unicode-start-'+str(index),args+['-Action','start','-Role','A'],env,100)
   import requests
   assert requests.get('http://127.0.0.1:'+str(a.base+201+index*10),timeout=5).status_code==200
  finally:cmd('unicode-stop-'+str(index),args+['-Action','stop-all'],env,100)

if not a.cases:cmd('engine',['node',R/'scripts/ck0736fix_engine_test.cjs'])
(S/'disk').mkdir(exist_ok=True)
if not a.cases:cmd('disk10',[J/'java.exe','-cp',CP+';'+str(R/'target/test-classes'),'vn.doan.laptrinhmang.StorageFaultInjectionTest',S/'disk'])
if a.mode=='full':
 if not a.cases:launcher()
 for case in (a.cases.split(',') if a.cases else ['functional','audit','boundary','dense']):web(case)
else:web('smoke')
print('SOURCE TREE ACCEPTANCE PASS',a.mode,flush=True)
