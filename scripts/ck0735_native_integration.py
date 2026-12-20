from pathlib import Path
import subprocess,os,time,json,requests,traceback
from websockets.sync.client import connect

def capture(h):
 r=h.R;d=r/'target/CK0735 Launcher';out=h.E/'native';out.mkdir(exist_ok=True)
 for name in ['launcher-ready.flag','capture-ready.flag']:(out/name).unlink(missing_ok=True)
 j=Path('C:/Program Files/Java/jdk-21/bin')
 subprocess.run([j/'javac.exe','-encoding','UTF-8','-cp',d/'classes','-d',d/'classes',r/'tools/portable-final/tests/LauncherIntegrationShot.java'],check=True)
 env=dict(os.environ,LAN_TRANSFER_TEST_BASE=str(h.BASE),LAN_TRANSFER_NO_BROWSER='1')
 log=(out/'capture.log').open('wb')
 launcher=subprocess.Popen([d/'runtime/bin/java.exe','-cp','classes','LauncherIntegrationShot',out],cwd=d,env=env,stdout=log,stderr=subprocess.STDOUT)
 chrome=None;ws=None;sequence=0
 def until(test,seconds=15):
  end=time.monotonic()+seconds
  while time.monotonic()<end:
   try:
    value=test()
    if value:return value
   except requests.RequestException:pass
   time.sleep(.1)
  raise TimeoutError('Native integration capture condition')
 def cdp(method,params=None):
  nonlocal sequence
  sequence+=1;ws.send(json.dumps({'id':sequence,'method':method,'params':params or {}}))
  while True:
   answer=json.loads(ws.recv(timeout=15))
   if answer.get('id')==sequence:
    if 'error' in answer:raise RuntimeError(answer['error'])
    return answer.get('result',{})
 def js(expression):return cdp('Runtime.evaluate',{'expression':expression,'returnByValue':True})['result'].get('value')
 try:
  until(lambda:(out/'launcher-ready.flag').exists())
  profile=out/'chrome-profile'
  chrome=subprocess.Popen([os.environ['ProgramFiles']+'/Google/Chrome/Application/chrome.exe','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-component-update','--disable-sync','--remote-debugging-port=0','--user-data-dir='+str(profile),'--app='+h.U['R']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  until(lambda:(profile/'DevToolsActivePort').exists())
  port=(profile/'DevToolsActivePort').read_text().splitlines()[0]
  tab=until(lambda:next((t for t in requests.get('http://127.0.0.1:'+port+'/json').json() if t['type']=='page' and t['url'].startswith(h.U['R'])),None))
  ws=connect(tab['webSocketDebuggerUrl'],max_size=16_000_000,ping_interval=None)
  window=cdp('Browser.getWindowForTarget')['windowId']
  cdp('Browser.setWindowBounds',{'windowId':window,'bounds':{'windowState':'normal'}})
  cdp('Browser.setWindowBounds',{'windowId':window,'bounds':{'left':960,'top':50,'width':960,'height':724}})
  cdp('Page.bringToFront')
  until(lambda:js('!!window.LanSidebar&&!!window.LanLive?.healthy&&document.hasFocus()'))
  actual=cdp('Browser.getWindowBounds',{'windowId':window})['bounds']
  assert actual['left']==960 and actual['top']==50 and actual['width']==960 and actual['height']==724,actual
  (out/'capture-ready.flag').write_text('verified owned Chrome window')
  launcher.wait(timeout=15);assert launcher.returncode==0
  h.save('native-integration.json',{'status':'PASS','url':h.U['R'],'bounds':actual,'desktop':'Windows native Java Robot + visible Chrome isolated profile','sameSandbox':str(d)})
 except Exception:
  h.save('native-integration.json',{'status':'BLOCKED','trace':traceback.format_exc()})
 finally:
  if ws:
   try:cdp('Browser.close')
   except Exception:pass
   try:ws.close()
   except Exception:pass
  if chrome:
   try:chrome.wait(timeout=8)
   except subprocess.TimeoutExpired:chrome.terminate();chrome.wait(8)
  if launcher.poll() is None:launcher.terminate();launcher.wait(8)
  log.close()
