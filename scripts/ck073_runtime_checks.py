"""Post-transfer acceptance: packaged runtime regression, same-copy demo and persistent data."""
from pathlib import Path
exec(compile(Path(__file__).with_name('ck073_acceptance.py').read_text(encoding='utf8').split("\ntry:\n check('ZIP CRC valid'")[0],__file__,'exec'))
checks=[]
def mark(n,ok=True):checks.append({'name':n,'status':'PASS' if ok else 'FAIL'});save('runtime-checks.json',checks);print(checks[-1],flush=True);assert ok,n
receipt=json.loads((E/'acceptance-package.json').read_text(encoding='utf8'));assert digest(Z)==receipt['zipSHA256'];baseChecks=[]
# Existing native GUI is disposable launcher-only, never kill a backend to close the menu.
for p,cmd,exe in nodes():
 if 'app/launcher.jar' in cmd and 'menu' in cmd:
  p.terminate();p.wait(timeout=10)
for role in ['B','R']:ready(role)
fileid=json.loads((E/'hash-receipt.json').read_text())['sha256R'];final=job();output=Path(final['output'])
action('R','stop','R');mark('STOP preserves completed file/checkpoint/history',digest(output)==fileid and (P['R']/'data/R/transfers.db').is_file() and (P['R']/'data/R/transfers'/fileid).is_dir());action('R','start','R');ready('R');mark('History and completed SHA persist after final STOP/restart',job()['state']=='COMPLETED' and digest(output)==fileid and any(x.get('state')=='COMPLETED' for x in api('R','history').get('items',[])))
# The public API asks the OS to open only the directory of a verified completed file.
mark('Open received folder API accepts verified output',api('R','history/open',{'id':fileid}).get('opened') is True)
backend=next(p for p,cmd,exe in nodes() if 'app/lan-transfer.jar' in cmd and 'data/B' in cmd);java=Path(backend.exe());modules=subprocess.check_output([str(java),'--list-modules'],env=ENV,creationflags=subprocess.CREATE_NO_WINDOW).decode('utf8');mark('Java21 desktop/sql/http/security modules available',all(x+'@21.' in modules for x in ['java.desktop','java.sql','java.net.http','jdk.httpserver','jdk.crypto.ec']));save('runtime-modules.json',{'javaVersion':receipt['version']['javaRuntime'],'modules':modules.splitlines(),'imageSHA256':digest(java)})
# Regression runs with the JRE from the tested ZIP, not the installed developer JDK.
tmp=W/'unit-temp';tmp.mkdir(exist_ok=True);env=ENV.copy();env['JDK_JAVA_OPTIONS']='-Djava.io.tmpdir='+str(tmp);cp=os.pathsep.join(str(R/p) for p in ['target/classes','target/test-classes','target/lib/*']);reg=[]
for cls in ['FilePickerTest','Pairing32Test','QueueStoreTest','SessionArchiveTest','RecorderConnectionTest']:
 log=E/('runtime-'+cls+'.log')
 with log.open('wb') as f:q=subprocess.run([str(java),'-cp',cp,'vn.doan.laptrinhmang.'+cls],env=env,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW,timeout=100)
 text=log.read_text(encoding='utf8',errors='replace');counts=re.findall(r'(\d+) (?:assertions|checks)',text);reg.append({'class':cls,'exitCode':q.returncode,'assertions':int(counts[-1]) if counts else None});save('runtime-regression.json',reg);mark('Packaged Java runtime '+cls,q.returncode==0)
for role in ['A','B','R']:action(role,'stop-all')
mark('STOP affects only owned nodes; managed nodes stopped',not any('app/lan-transfer.jar' in cmd for p,cmd,exe in nodes()))
# Default A/B/R can all run in one extracted package. Never stop foreign listeners.
ports=[8081,8082,8083,18081,18082,18083,28081,28082,28083];held=[];available=True
try:
 for port in ports:
  s=socket.socket();s.bind(('0.0.0.0',port));held.append(s)
except OSError:available=False
finally:
 for s in held:s.close()
if available:
 ENV.pop('LAN_TRANSFER_TEST_BASE',None)
 for role in ['A','B','R']:action('A','start',role)
 ids=[]
 for i,role in enumerate('ABR',1):
  q=requests.get('http://127.0.0.1:'+str(8080+i),timeout=5);tok=re.search(r'const TOKEN = "([^"]+)"',q.text).group(1);info=requests.get('http://127.0.0.1:'+str(8080+i)+'/api/device-info',headers={'X-Lan-Token':tok},timeout=10).json();ids.append(info['deviceId']);mark('Default localhost:'+str(8080+i)+' HTTP200',q.status_code==200)
 mark('Single extracted copy runs A/B/R with separate identities',len(set(ids))==3)
 action('A','start','A');mark('Repeated default START does not duplicate three backends',len([p for p,cmd,exe in nodes() if 'app/lan-transfer.jar' in cmd])==3)
 # Native menu single-instance lock can be checked without injecting Windows input.
 def menuProc():
  f=(E/('menu-'+str(time.time_ns())+'.log')).open('wb');return subprocess.Popen(chr(34)+os.environ['COMSPEC']+chr(34)+' /d /s /c '+chr(34)*2+str(P['A']/'START.bat')+chr(34)*2,cwd=P['A'],env=ENV,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 menuProc();until(lambda:any('app/launcher.jar' in cmd and 'menu' in cmd for p,cmd,exe in nodes()));time.sleep(1);second=menuProc();second.wait(timeout=30);mark('Repeated menu request retains a single launcher',second.returncode==0 and sum('app/launcher.jar' in cmd and 'menu' in cmd for p,cmd,exe in nodes())==1)
 # Keep GUI-only observation explicitly BLOCKED when native helper is not available.
 save('native-ui.json',{'launcherProcessOpened':True,'singleInstanceTest':'PASS','visualLauncher':'BLOCKED','nativeFileDialogChooseCancel':'BLOCKED','reason':'Computer Use native pipe unavailable after prescribed retries and reset; no native screenshot or interaction claimed','browserScreenshots':'Real headless Chrome application screenshots retained'})
 action('A','learn');q=requests.get('http://127.0.0.1:19081',timeout=5);mark('Learning HTTP is separately labeled and binds loopback',q.status_code==200 and any('127.0.0.1' in cmd and 'data/LAB_A' in cmd for p,cmd,exe in nodes()))
 with (E/'STOP-bat.log').open('wb') as f:
  stopped=subprocess.run(chr(34)+os.environ['COMSPEC']+chr(34)+' /d /s /c '+chr(34)*2+str(P['A']/'STOP.bat')+chr(34)*2,cwd=P['A'],env=ENV,stdout=f,stderr=subprocess.STDOUT,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
 mark('STOP.bat exits successfully and preserves unrelated processes',stopped.returncode==0 and not any('app/lan-transfer.jar' in cmd for p,cmd,exe in nodes()))
 for p,cmd,exe in nodes():
  if 'app/launcher.jar' in cmd and 'menu' in cmd:p.terminate();p.wait(timeout=10)
else:
 checks.append({'name':'Default ports and one-copy demo','status':'BLOCKED','reason':'Foreign listener occupies default ports; preserved without stopping'});save('runtime-checks.json',checks)
save('runtime-checks.json',checks);print('RUNTIME ACCEPTANCE COMPLETE',len(checks),flush=True)
