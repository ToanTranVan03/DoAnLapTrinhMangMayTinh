import ck0736_run as c
import ctypes,json,psutil,requests,time,os
from ctypes import wintypes as w
from PIL import ImageGrab,ImageStat
owner=json.loads((c.V/'soak-owner.json').read_text(encoding='utf8'));expected=owner['menuPid'];process=psutil.Process(expected)
assert process.cwd() and __import__('pathlib').Path(process.cwd()).resolve()==c.D.resolve()
u=ctypes.windll.user32;u.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.POINTER(w.DWORD)];u.SetForegroundWindow.argtypes=[w.HWND];u.GetForegroundWindow.restype=w.HWND;u.GetWindowRect.argtypes=[w.HWND,ctypes.POINTER(w.RECT)]
CB=ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM);windows=[]
def pid(hwnd):
 p=w.DWORD();u.GetWindowThreadProcessId(hwnd,ctypes.byref(p));return p.value
@CB
def collect(hwnd,arg):
 if pid(hwnd)==expected and u.IsWindowVisible(hwnd):windows.append(hwnd)
 return True
u.EnumWindows(collect,0);assert len(windows)==1
if u.IsIconic(windows[0]):u.ShowWindow(windows[0],9)
u.SetForegroundWindow(windows[0]);time.sleep(.1);assert pid(u.GetForegroundWindow())==expected
bounds=w.RECT();u.GetWindowRect(windows[0],ctypes.byref(bounds));name=os.getenv('CK0736_CAPTURE_NAME','launcher-current-final');dest=c.E/('images/'+name+'.png');dest.parent.mkdir(exist_ok=True)
assert bounds.right-bounds.left>=700 and bounds.bottom-bounds.top>=400,'Not a restored Launcher window'
deadline=time.monotonic()+5;photo=None
while time.monotonic()<deadline:
 assert pid(u.GetForegroundWindow())==expected,'Owned window lost foreground; do not capture another app'
 candidate=ImageGrab.grab(bbox=(bounds.left,bounds.top,bounds.right,bounds.bottom))
 interior=candidate.crop((20,120,candidate.width-20,candidate.height-80)).convert('RGB')
 if max(ImageStat.Stat(interior).stddev)>8:photo=candidate;break
 time.sleep(.05)
assert photo is not None,'Blank/unpainted client area must not count as evidence'
photo.save(dest)
checks={};base=int(os.getenv('LAN_TRANSFER_TEST_BASE','32230'));wanted=int(os.getenv('CK0736_EXPECT_NODES','3'))
for port in range(base+1,base+4):
 try:checks[str(port)]=requests.get('http://127.0.0.1:'+str(port),timeout=1).status_code
 except requests.ConnectionError:checks[str(port)]=0
assert sum(v==200 for v in checks.values())==wanted
c.save(name+'.json',{'status':'PASS','pid':expected,'scope':'actual restored Windows Launcher; owner PID, size and pixel guards passed','size':[photo.width,photo.height],'expectedNodes':wanted,'http':checks,'file':str(dest.relative_to(c.E))})
