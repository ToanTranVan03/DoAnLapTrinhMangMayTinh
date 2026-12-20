"""Direct browser clipboard API and Windows file dialog, sandbox PID guarded."""
import ck0736_run as c
import ctypes,time,traceback,json,os
from ctypes import wintypes as w
from pathlib import Path
h=c.harness('desktop-retest',32730);rows=[]
u=ctypes.windll.user32
CB=ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
u.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.POINTER(w.DWORD)]
u.GetWindowTextW.argtypes=[w.HWND,w.LPWSTR,ctypes.c_int]
u.GetParent.argtypes=[w.HWND];u.GetParent.restype=w.HWND
u.GetDlgCtrlID.argtypes=[w.HWND]
u.SendMessageW.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM];u.SendMessageW.restype=w.LPARAM
u.PostMessageW.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM]
def title(hwnd):
 b=ctypes.create_unicode_buffer(512);u.GetWindowTextW(hwnd,b,512);return b.value
def owner(hwnd):
 pid=w.DWORD();u.GetWindowThreadProcessId(hwnd,ctypes.byref(pid));return pid.value
def dialog():
 result=[]
 @CB
 def visit(hwnd,arg):
  if owner(hwnd)==h.proc['R'].pid and u.IsWindowVisible(hwnd) and title(hwnd).startswith('LAN Transfer - '):result.append(hwnd)
  return True
 u.EnumWindows(visit,0);return result[0] if result else None
def test(id,fn):
 row=dict(id=id,status='FAIL',scope='local sandbox',unit='desktop-control')
 try:row['actual']=fn();row['status']='PASS'
 except Exception:row['trace']=traceback.format_exc()
 rows.append(row);c.save('desktop-final.json' if os.getenv('CK0736_PHASE')=='final' else 'desktop-retest.json',rows);print(id,row['status'],flush=True)
def picker():
 h.nav(3);p=h.W/'R/shared/Chọn tệp có dấu & khoảng trắng.txt';p.write_text('Dữ liệu tổng hợp CK0736',encoding='utf8')
 before=len(h.api('R','status')['shared']);h.click('#pickFile');hwnd=h.until(dialog,12);assert owner(hwnd)==h.proc['R'].pid
 controls=[]
 @CB
 def visit(ch,arg):
  b=ctypes.create_unicode_buffer(100);u.GetClassNameW(ch,b,100)
  if b.value=='Edit':controls.append((ch,u.GetDlgCtrlID(ch),u.GetDlgCtrlID(u.GetParent(ch))))
  return True
 u.EnumChildWindows(hwnd,visit,0);c.save('picker-controls.json',[{'id':i,'parentId':j} for _,i,j in controls])
 suitable=[x for x in controls if x[1]==1148 or x[2]==1148]
 if not suitable:suitable=[x for x in controls if x[1]==1001]
 assert len(suitable)==1,controls
 b=ctypes.create_unicode_buffer(str(p));u.SendMessageW(suitable[0][0],0x000C,0,ctypes.cast(b,ctypes.c_void_p).value)
 assert owner(hwnd)==h.proc['R'].pid;u.PostMessageW(hwnd,0x111,1,0)
 h.until(lambda:h.js('document.querySelector("#path").value')==str(p),12)
 assert len(h.api('R','status')['shared'])==before
 h.snap('native-picker-selected');h.click('#publishFile');h.until(lambda:len(h.api('R','status')['shared'])==before+1)
 assert h.digest(p) in [x['id'] for x in h.api('R','status')['shared']]
 # Real cancellation must keep selection and registry unchanged.
 h.until(lambda:not h.js('document.querySelector("#pickFile").disabled'),12)
 cancelBefore=h.js('document.querySelector("#path").value')
 h.click('#pickFile');hwnd=h.until(dialog,12);assert owner(hwnd)==h.proc['R'].pid;u.PostMessageW(hwnd,0x111,2,0)
 h.until(lambda:not h.js('document.querySelector("#pickFile").disabled'),12)
 assert h.js('document.querySelector("#path").value')==cancelBefore
 return dict(selected=True,notAutoPublished=True,published=True,cancelRetainsSelection=True)
def clipboard():
 h.nav(4);h.api('R','discover-peers',{'ports':','.join(str(h.BASE+10000+i) for i in [1,2])});time.sleep(1)
 h.cdp('Browser.grantPermissions',{'origin':h.U['R'],'permissions':['clipboardReadWrite','clipboardSanitizedWrite']})
 h.js('window.ckExpectedLog=activityLog.textContent');assert h.js('ckExpectedLog.length')>0
 h.cdp('Runtime.evaluate',{'expression':'copyLog.click()','userGesture':True})
 h.until(lambda:h.js('(async()=>await navigator.clipboard.readText()===ckExpectedLog)()'),6)
 return 'Real Chromium clipboard API read equals pre-click log; no mocked clipboard; headless browser, not Windows clipboard acceptance'
def inventory():
 data=[]
 for page in h.routes:
  h.nav(page);time.sleep(.1)
  data.append(dict(page=page,controls=h.js('[...document.querySelectorAll("main button,main input,main select,main textarea,main a")].map(e=>({id:e.id,type:e.type||e.tagName,text:(e.textContent||e.getAttribute("aria-label")||e.placeholder||"").trim().slice(0,90),disabled:!!e.disabled,visible:!!(e.offsetWidth||e.offsetHeight)}))')))
 c.save('web-control-inventory.json',data)
 return dict(pages=len(data),controls=sum(len(x['controls']) for x in data),note='Inventory alone is not functional PASS for each control')
try:
 h.init();h.openui();test('control-inventory',inventory);test('native-file-picker',picker);test('copy-log-real-api',clipboard)
 c.checkpoint('desktop-controls-final' if os.getenv('CK0736_PHASE')=='final' else 'desktop-controls-retest','PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL')
finally:
 hwnd=dialog()
 if hwnd and owner(hwnd)==h.proc['R'].pid:u.PostMessageW(hwnd,0x111,2,0)
 h.finish()
