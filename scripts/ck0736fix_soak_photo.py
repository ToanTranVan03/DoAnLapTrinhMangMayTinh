from ck0736fix_common import *
import subprocess,sys,base64,requests
flag=c.D/'soak-menu-three.ready'
while not flag.exists() or not (V/'soak-owner.json').exists() or 'backendPids' not in load('soak-owner.json'):time.sleep(3)
env=dict(c.ENV,CK0736_EXPECT_NODES='3',CK0736_CAPTURE_NAME='launcher-three-final')
with (V/'photo-three-final-console.log').open('wb') as out:
 q=subprocess.run([sys.executable,'-X','utf8',R/'scripts/ck0736fix_photo.py'],env=env,stdout=out,stderr=subprocess.STDOUT,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
assert q.returncode==0
# Read-only screenshot of the existing soak tab; do not create another SSE/browser session.
profiles=[p for p in (c.D/'data').glob('chrome-*/DevToolsActivePort')]
assert len(profiles)==1,profiles
port=profiles[0].read_text().splitlines()[0]
tab=next(t for t in requests.get('http://127.0.0.1:'+port+'/json',timeout=3).json() if t['type']=='page')
from websockets.sync.client import connect
with connect(tab['webSocketDebuggerUrl'],ping_interval=None,max_size=16000000) as ws:
 ws.send(json.dumps({'id':991,'method':'Page.captureScreenshot','params':{'format':'png'}}))
 while True:
  result=json.loads(ws.recv(timeout=10))
  if result.get('id')==991:break
 assert 'result' in result,result
 (E/'images/dashboard-final-soak.png').write_bytes(base64.b64decode(result['result']['data']))
save('same-soak-photos.json',{'status':'PASS','method':'Raw Launcher Windows screenshot and read-only CDP screenshot from the existing soak tab; separate images, not a synthetic combined desktop','launcher':'images/launcher-three-final.png','dashboard':'images/dashboard-final-soak.png','extraSSEConnections':0})
checkpoint('same-soak-photos','PASS')
