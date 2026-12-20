import ck0736_run as c
from ck0736_launcher import clone
from pathlib import Path
import os,ctypes,time,subprocess,json,shutil,psutil,requests,traceback
from ctypes import wintypes as w
p=c.S/'entrypoints'/'Kiểm thử mạng & truyền tệp';clone(p)
for name in ['START_TEST.bat','STOP_TEST.bat','START.bat','STOP.bat','HUONG_DAN_NHANH.html','README.txt']:shutil.copy2(c.D/name,p/name)
for bat in p.rglob('*.bat'):bat.write_bytes(bat.read_bytes().replace(b'32230',b'33330'))
env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='33330',JAVA_HOME='C:/NoInstalledJava',PATH=os.environ['WINDIR']+'/System32;'+os.environ['WINDIR']+'/System32/WindowsPowerShell/v1.0')
rows=[];u=ctypes.windll.user32;CB=ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
u.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.POINTER(w.DWORD)];u.PostMessageW.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM];u.SetForegroundWindow.argtypes=[w.HWND];u.GetForegroundWindow.restype=w.HWND
menu=None;menuPid=None
log=(c.V/'entrypoints.log').open('wb')
def cmd(bat):return 'cmd.exe /d /s /c ""'+str(bat)+'""'
def command(bat):
 q=subprocess.run(cmd(bat),cwd=p,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=90);assert q.returncode==0,(bat,q.returncode)
def until(fn,sec=12):
 deadline=time.monotonic()+sec
 while time.monotonic()<deadline:
  value=fn()
  if value:return value
  time.sleep(.1)
 raise TimeoutError('Native entrypoint condition')
def pid(hwnd):
 out=w.DWORD();u.GetWindowThreadProcessId(hwnd,ctypes.byref(out));return out.value
def windows(owner):
 found=[]
 @CB
 def visit(hwnd,arg):
  if pid(hwnd)==owner and u.IsWindowVisible(hwnd):found.append(hwnd)
  return True
 u.EnumWindows(visit,0);return found
def menuProcess():
 for q in psutil.process_iter(['cmdline','cwd']):
  try:
   if 'menu' in (q.info['cmdline'] or []) and 'app/launcher.jar' in (q.info['cmdline'] or []) and Path(q.info['cwd']).resolve()==p.resolve():return q.pid
  except (psutil.Error,TypeError):pass
 return None
try:
 menu=subprocess.Popen(cmd(p/'START_TEST.bat'),cwd=p,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 menuPid=until(menuProcess);main=until(lambda:windows(menuPid))[0]
 # WM_CLOSE only to the verified sandbox Java window, Enter only when its confirmation has focus.
 u.PostMessageW(main,0x10,0,0);until(lambda:len(windows(menuPid))>=2);dialog=next(x for x in windows(menuPid) if x!=main)
 u.SetForegroundWindow(dialog);time.sleep(.2);assert pid(u.GetForegroundWindow())==menuPid
 u.keybd_event(0x0D,0,0,0);u.keybd_event(0x0D,0,2,0);assert menu.wait(10)==0
 rows.append(dict(id='START_TEST-native-menu-Unicode-&',status='PASS'))
except Exception:rows.append(dict(id='START_TEST-native-menu-Unicode-&',status='BLOCKED',trace=traceback.format_exc()))
finally:
 if menuPid and psutil.pid_exists(menuPid):
  q=psutil.Process(menuPid)
  if q.cwd() and Path(q.cwd()).resolve()==p.resolve() and 'menu' in q.cmdline():q.terminate();q.wait(10)
 if menu and menu.poll() is None:menu.wait(10)
for name in ['CHECK_ENVIRONMENT.bat','SHOW_IP.bat','START_SOURCE_A.bat','START_SOURCE_B.bat','START_RECEIVER_R.bat','STOP_SOURCE_A.bat','STOP_SOURCE_B.bat','STOP_RECEIVER_R.bat','START_HTTP_LAB.bat','STOP_ALL.bat']:
 try:
  command(p/'scripts'/name)
  if name.startswith('START_') and name!='START_HTTP_LAB.bat':
   i={'START_SOURCE_A.bat':1,'START_SOURCE_B.bat':2,'START_RECEIVER_R.bat':3}[name];assert requests.get('http://127.0.0.1:'+str(33330+i),timeout=4).status_code==200
  rows.append(dict(id=name,status='PASS'))
 except Exception:rows.append(dict(id=name,status='FAIL',trace=traceback.format_exc()))
 c.save('entrypoints.json',rows)
command(p/'STOP_TEST.bat');log.close();c.checkpoint('batch-entrypoints','PASS' if all(x['status']=='PASS' for x in rows) else 'BLOCKED',cases=len(rows))
