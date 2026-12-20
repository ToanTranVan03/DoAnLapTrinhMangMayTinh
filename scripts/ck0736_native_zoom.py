import ck0736_run as c
import inspect,ctypes,time,json,math
from ctypes import wintypes as w
h=c.harness('native-zoom',33230)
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
 assert pid(u.GetForegroundWindow())==h.BROWSER.pid,'Not own Chrome foreground'
 u.keybd_event(0x11,0,0,0)
 try:
  key(0x30)
  for i in range(abs(steps)):key(0xBB if steps>0 else 0xBD);time.sleep(.04)
 finally:u.keybd_event(0x11,0,2,0)
 time.sleep(.2);key(0x1B)
try:
 h.up('R');h.openui();h.cdp('Emulation.clearDeviceMetricsOverride');h.cdp('Page.bringToFront');time.sleep(.5);zoom(2)
 result=h.js('({dpr:devicePixelRatio,inner:[innerWidth,innerHeight],outer:[outerWidth,outerHeight],screen:[screen.width,screen.height]})');c.save('native-zoom-proof.json',result);print(result)
finally:h.finish()
