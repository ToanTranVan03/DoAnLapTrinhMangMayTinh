from pathlib import Path
import os,sys,json,subprocess,time,hashlib,psutil,requests,shutil
R=Path(__file__).resolve().parents[1];S=R/'target/netbeans-validation';V=R/'CUOI_KY/CK07_3_6_NETBEANS/evidence';J=Path('C:/Program Files/Java/jdk-21/bin');M=S/'maven-final';rows=[];base=34330
names=['ASCII','CK0735 Launcher','CK0735 Máy thử','Đồ án lập trình mạng','Nhóm 6 HUTECH','LAN Transfer Pro (Final)','Lồng nhau/Thư mục có dấu/Người dùng Nhóm 6']
def link(source,dest):
 fixture=(S/'paths-final').resolve()
 assert fixture.is_relative_to(S.resolve()) and dest.resolve().is_relative_to(fixture), 'Outside owned Unicode fixture'
 assert not dest.is_symlink(), 'No symlink replacement'
 dest.parent.mkdir(parents=True,exist_ok=True)
 # Maven clean creates new files. An existing hardlink may still refer to the old build.
 if dest.exists() and not os.path.samefile(source,dest):
  assert dest.is_file();dest.unlink()
 if not dest.exists():os.link(source,dest)
 assert os.path.samefile(source,dest), 'Classpath fixture must use current build bytes'
def ready(url):
 end=time.monotonic()+20
 while time.monotonic()<end:
  try:
   q=requests.get(url,timeout=2)
   if q.ok:return q
  except requests.RequestException:pass
  time.sleep(.1)
 raise TimeoutError(url)
for index,name in enumerate(names):
 root=S/'paths-final'/name;root.mkdir(parents=True,exist_ok=True)
 # Minimal hardlinked source/run fixture, never a second development project or runtime copy.
 for source in (M/'classes').rglob('*'):
  if source.is_file():link(source,root/'target/classes'/source.relative_to(M/'classes'))
 for source in (M/'lib').glob('*.jar'):link(source,root/'target/lib'/source.name)
 for source in [R/'pom.xml',R/'tools/portable-final/Launcher.java',R/'tools/portable-final/HUONG_DAN_NHANH.html',R/'tools/portable-final/RUN.ps1']:link(source,root/source.relative_to(R))
 cp=str(root/'target/classes')+';'+str(root/'target/lib/*');env=dict(os.environ,LAN_TRANSFER_TEST_BASE=str(base),LAN_TRANSFER_NO_BROWSER='1')
 def action(*args):
  with (root/'run.log').open('ab') as out:
   q=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'tools/portable-final/RUN.ps1'),'-Development','-Action',args[0],'-JavaHome',str(J.parent),'-ClassPath',cp]+(['-Role',args[1]] if len(args)>1 else []),cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=85)
  assert q.returncode==0,(name,args,q.returncode)
 try:
  action('check');action('start','A');url='http://127.0.0.1:'+str(base+1);ready(url)
  def api(path):
   import re
   token=re.search(r'const TOKEN = "([^"]+)"',requests.get(url).text).group(1)
   return requests.get(url+'/api/'+path,headers={'X-Lan-Token':token},timeout=5).json()
  before=api('device-info');q=requests.get(url+'/assets/animation/engine.js');expected=(R/'src/main/resources/web/assets/animation/engine.js').read_bytes();assert q.content==expected
  action('stop','A');action('start','A');ready(url);after=api('device-info');assert before['deviceId']==after['deviceId'] and before['instanceId']!=after['instanceId']
  action('stop','A');rows.append({'pathCase':name,'status':'PASS','runtime':'installed fixed JDK21','classpathAndCwd':'physical Unicode test layout using hardlinks; no runtime copy','deviceIdPersistent':True,'instanceIdRotated':True,'frontendByteExact':True,'classpathMirrorsCurrentBuild':True,'backendClasses':len(list((M/'classes').rglob('*.class')))})
 finally:
  try:action('stop-all')
  finally:
   (V/'unicode-paths-final.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');out=V/'path-logs-final';out.mkdir(exist_ok=True);shutil.copy2(root/'run.log',out/(str(index)+'.log'))
 print(index,name,'PASS',flush=True)
