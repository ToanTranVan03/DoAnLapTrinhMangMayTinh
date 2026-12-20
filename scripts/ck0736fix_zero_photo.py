from ck0736fix_common import *
import subprocess,psutil,traceback
P=c.D
for p in psutil.process_iter(['cwd','name']):
 if p.info['cwd'] and Path(p.info['cwd']).resolve()==P.resolve() and (p.info['name'] or '').lower() in ['java.exe','javaw.exe']:raise RuntimeError('Do not overlap a live trial')
for ext in ['png','json']:
 source=E/('images/launcher-zero.png' if ext=='png' else 'evidence/launcher-zero.json')
 if source.exists():shutil.copy2(source,source.with_name('launcher-zero-invalid-initial.'+ext))
if (V/'launcher-zero-invalid-initial.json').exists():
 receipt=load('launcher-zero-invalid-initial.json');receipt['status']='INVALID_CAPTURE';receipt['reason']='Visual inspection: white client area, border passed old pixel guard';save('launcher-zero-invalid-initial.json',receipt);save('launcher-zero.json',receipt)
code='''public class FixPhotoReady {public static void main(String[] a)throws Exception{Launcher.environment();Launcher.menu();javax.swing.SwingUtilities.invokeAndWait(()->{Launcher.frame.setExtendedState(javax.swing.JFrame.NORMAL);Launcher.frame.toFront();Launcher.frame.requestFocus();Launcher.frame.getRootPane().paintImmediately(0,0,Launcher.frame.getWidth(),Launcher.frame.getHeight());});while(!java.nio.file.Files.exists(java.nio.file.Path.of("photo-recapture.done")))Thread.sleep(50);javax.swing.SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}}'''
source=S/'FixPhotoReady.java';source.write_text(code,encoding='utf8');c.command([c.J/'javac.exe','-cp',P/'classes','-d',P/'classes',source],'zero-photo-compile.log')
flag=P/'photo-recapture.done';flag.unlink(missing_ok=True);env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='34830',CK0736_EXPECT_NODES='0',CK0736_CAPTURE_NAME='launcher-zero')
with (V/'zero-photo-fixture.log').open('wb') as out:
 p=subprocess.Popen([P/'runtime/bin/java.exe','-cp','classes','FixPhotoReady'],cwd=P,env=env,stdout=out,stderr=subprocess.STDOUT)
 save('soak-owner.json',{'menuPid':p.pid,'scope':'Restored zero-node photo fixture'})
 try:
  # Wait for the owned Swing window before invoking the independent capture guards.
  import ctypes
  from ctypes import wintypes as w
  u=ctypes.windll.user32;u.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.POINTER(w.DWORD)];u.IsWindowVisible.argtypes=[w.HWND];CB=ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM);found=[]
  @CB
  def window(h,a):
   value=w.DWORD();u.GetWindowThreadProcessId(h,ctypes.byref(value))
   if value.value==p.pid and u.IsWindowVisible(h):found.append(h)
   return True
  deadline=time.monotonic()+15
  while not found and time.monotonic()<deadline:u.EnumWindows(window,0);time.sleep(.05)
  assert found
  with (V/'zero-photo-retest.log').open('wb') as log:q=subprocess.run([__import__('sys').executable,'-X','utf8',R/'scripts/ck0736fix_photo.py'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
  assert q.returncode==0
  checkpoint('H13-zero-retest','PASS')
 finally:flag.write_text('Complete');p.wait(15)
