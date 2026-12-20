import ck0736_run as c
import inspect,ctypes,time,json,math
from ctypes import wintypes as w
h=c.harness('native-zoom-matrix-resume',33230)
s=inspect.getsource(h.browser).replace("'--headless=new',", "'--window-size=1366,768',")
exec(compile(s,'native-chrome-test','exec'),h.__dict__)
u=ctypes.windll.user32
u.GetForegroundWindow.restype=w.HWND;u.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.POINTER(w.DWORD)]
def pid(window):
 p=w.DWORD();u.GetWindowThreadProcessId(window,ctypes.byref(p));return p.value
def key(vk):
 assert pid(u.GetForegroundWindow())==h.BROWSER.pid,'Not own Chrome window: abort native input'
 u.keybd_event(vk,0,0,0);u.keybd_event(vk,0,2,0)
def zoom(steps):
 h.cdp('Page.bringToFront');time.sleep(.2)
 if pid(u.GetForegroundWindow())!=h.BROWSER.pid:
  owned=[]
  CB=ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
  @CB
  def collect(hwnd,arg):
   if pid(hwnd)==h.BROWSER.pid and u.IsWindowVisible(hwnd):owned.append(hwnd)
   return True
  u.EnumWindows(collect,0)
  if len(owned)==1:
   u.SetForegroundWindow.argtypes=[w.HWND];u.ShowWindow.argtypes=[w.HWND,ctypes.c_int]
   u.ShowWindow(owned[0],9);u.SetForegroundWindow(owned[0]);time.sleep(.2)

 assert pid(u.GetForegroundWindow())==h.BROWSER.pid,'Not own Chrome foreground'
 u.keybd_event(0x11,0,0,0)
 try:
  key(0x30)
  for i in range(abs(steps)):key(0xBB if steps>0 else 0xBD);time.sleep(.04)
 finally:u.keybd_event(0x11,0,2,0)
 time.sleep(.2);key(0x1B)
rows=json.loads((c.V/'native-zoom-matrix.json').read_text(encoding='utf8'));screens=0
completed={(r['width'],r['height'],r['zoomPercent'],r['dark'],r['compact'],r['page']) for r in rows}
try:
 h.init();h.openui();h.cdp('Emulation.clearDeviceMetricsOverride');h.cdp('Page.bringToFront');time.sleep(.4)
 k=h.fixture('Dữ liệu giao diện có dấu & khoảng trắng.bin',16<<20);h.api('R','queue/add',{'id':k});h.api('R','replay/start',{'job':k})
 h.until(lambda:any(j['id']==k and j['state']=='COMPLETED' for j in h.api('R','status')['jobs']),90);h.api('R','replay/stop',{})
 window=h.cdp('Browser.getWindowForTarget')['windowId']
 for width,height in [(1280,720),(1366,768),(1536,864),(1600,900),(1920,1080),(2560,1440)]:
  h.cdp('Browser.setWindowBounds',{'windowId':window,'bounds':{'windowState':'normal','width':width,'height':height,'left':0,'top':0}})
  for percent,steps in [(80,-2),(90,-1),(100,0),(110,1),(125,2),(150,3),(175,4),(200,5)]:
   if all((width,height,percent,dark,compact,page) in completed for dark in [False,True] for compact in [False,True] for page in h.routes):continue
   zoom(steps);observed=h.js('devicePixelRatio');assert abs(observed-percent/100)<.02,(percent,observed)
   for dark in [False,True]:
    if h.js('document.body.classList.contains("dark")')!=dark:h.click('#theme')
    for compact in [False,True]:
     if h.js('LanSidebar.state().compact')!=compact:h.click('#fold')
     for page in h.routes:
      if (width,height,percent,dark,compact,page) in completed:continue
      h.nav(page);time.sleep(.035)
      info=h.js('({overflow:document.documentElement.scrollWidth-innerWidth,inner:[innerWidth,innerHeight],dpr:devicePixelRatio,bodyPage:document.body.dataset.page,bad:/\\b(undefined|NaN|Infinity)\\b|\\[object Object\\]/.test(document.body.innerText)})')
      ok=info['overflow']<=1 and not info['bad'] and int(info['bodyPage'])==page
      rows.append(dict(width=width,height=height,zoomPercent=percent,observedDPR=observed,dark=dark,compact=compact,page=page,status='PASS' if ok else 'FAIL',actual=info))
      if not ok and screens<12:h.snap('zoom-failure-'+str(screens));screens+=1
     c.save('native-zoom-matrix.json',rows)
   print('ZOOM',width,height,percent,'cases',len(rows),'fail',sum(x['status']=='FAIL' for x in rows),flush=True)
 c.checkpoint('native-chrome-zoom','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',combinations=len(rows),method='Native Ctrl0/Ctrlplus/minus, own Chrome PID guarded; no Emulation zoom')
except Exception:
 c.checkpoint('native-chrome-zoom','BLOCKED',reason='Native focus guard or browser environment; valid rows retained');raise
finally:h.finish()
