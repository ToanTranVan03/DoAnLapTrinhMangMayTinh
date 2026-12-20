from ck0736fix_common import *
from ck0736_launcher import clone
import subprocess,threading,psutil,ctypes,traceback
P=c.D # Reuse the verified, fixed portable runtime path for ordinary Launcher tests.
for proc in psutil.process_iter(['cwd','name']):
 try:
  if proc.info['cwd'] and Path(proc.info['cwd']).resolve()==P.resolve() and (proc.info['name'] or '').lower() in ['java.exe','javaw.exe']:raise RuntimeError('Trial root already in use; do not stop an unowned session')
 except (psutil.NoSuchProcess,psutil.AccessDenied):pass
for name in ['robot.log','robot.json','gdi-samples.json','launcher-photo.json']:
 if (V/name).exists():
  archive=V/'robot-attempt1';archive.mkdir(exist_ok=True);shutil.copy2(V/name,archive/name)
src=S/'robot-src';src.mkdir(exist_ok=True)
body='''import javax.swing.*;import java.awt.*;import java.awt.event.*;
public class FixRobotCycles {
 public static void main(String[] args)throws Exception{
  LauncherRobotTest.robot=new Robot();LauncherRobotTest.robot.setAutoDelay(35);Launcher.environment();Launcher.menu();
  LauncherRobotTest.edt(()->{for(int i=0;i<Launcher.adapters.getItemCount();i++)if(Launcher.adapters.getItemAt(i).contains("127.0.0.1")){Launcher.adapters.setSelectedIndex(i);break;}if(!Launcher.selectedBind().equals("127.0.0.1"))throw new IllegalStateException("Loopback adapter required");Launcher.frame.setAlwaysOnTop(true);Launcher.frame.setExtendedState(JFrame.NORMAL);Launcher.frame.toFront();return null;});Thread.sleep(350);
  try{
   LauncherRobotTest.count(0);System.out.println("PHOTOZERO");for(int n=0;n<300&&!java.nio.file.Files.exists(java.nio.file.Path.of("photo-zero.done"));n++)Thread.sleep(100);LauncherRobotTest.capture(Launcher.frame,"fix-zero");
   for(int i=0;i<30;i++){
    try{
     LauncherRobotTest.count(0);LauncherRobotTest.edt(()->{Launcher.frame.toFront();Launcher.frame.requestFocus();return null;});LauncherRobotTest.robot.waitForIdle();LauncherRobotTest.click(Launcher.all);LauncherRobotTest.count(3);
     LauncherRobotTest.edt(()->{Launcher.frame.toFront();Launcher.frame.requestFocus();return null;});LauncherRobotTest.robot.waitForIdle();
     if(i==0){System.out.println("PHOTOTHREE");for(int n=0;n<300&&!java.nio.file.Files.exists(java.nio.file.Path.of("photo-three.done"));n++)Thread.sleep(100);LauncherRobotTest.capture(Launcher.frame,"fix-three");}
     LauncherRobotTest.click(Launcher.stops.get("A"));
     if(i%5==0){LauncherRobotTest.modal();LauncherRobotTest.key(KeyEvent.VK_ESCAPE);LauncherRobotTest.count(3);LauncherRobotTest.click(Launcher.stops.get("A"));}
     LauncherRobotTest.confirm("fix-A-"+i);LauncherRobotTest.count(2);
     LauncherRobotTest.click(Launcher.stopAll);LauncherRobotTest.confirm("fix-all-"+i);LauncherRobotTest.count(0);
     System.out.println("RESULT "+i+" PASS "+System.currentTimeMillis());
    }catch(Throwable failure){System.out.println("RESULT "+i+" FAIL "+System.currentTimeMillis()+" "+failure);failure.printStackTrace();break;}
   }
  }finally{
   for(int i=0;i<100&&Launcher.BUSY.get();i++)Thread.sleep(100);
   for(String r:Launcher.ROLES)try{Launcher.stop(r);}catch(Exception e){System.out.println("CLEANUP "+e);}
   LauncherRobotTest.edt(()->{Launcher.frame.setAlwaysOnTop(false);Launcher.frame.dispose();return null;});
  }
 }
}
'''
(src/'FixRobotCycles.java').write_text(body,encoding='utf8')
c.command([c.J/'javac.exe','--release','21','-encoding','UTF-8','-cp',P/'classes','-d',P/'classes',R/'tools/portable-final/tests/LauncherRobotTest.java',src/'FixRobotCycles.java'],'robot-compile.log')
env=dict(c.ENV,LAN_TRANSFER_TEST_BASE='34830');samples=[];stop=threading.Event()
for mark in ['zero','three']:(P/('photo-'+mark+'.done')).unlink(missing_ok=True)
with (V/'robot.log').open('wb') as out:
 p=subprocess.Popen([P/'runtime/bin/java.exe','-cp','classes','FixRobotCycles'],cwd=P,env=env,stdout=out,stderr=subprocess.STDOUT)
 save('soak-owner.json',{'menuPid':p.pid,'scope':'native robot fixture; will be superseded by final soak owner'})
 def monitor():
  api=ctypes.windll.user32;kernel=ctypes.windll.kernel32;kernel.OpenProcess.restype=ctypes.c_void_p;api.GetGuiResources.argtypes=[ctypes.c_void_p,ctypes.c_uint32];kernel.CloseHandle.argtypes=[ctypes.c_void_p]
  handle=kernel.OpenProcess(0x400,False,p.pid)
  photographed=set()
  try:
   while not stop.wait(.4):
    try:
     text=(V/'robot.log').read_text(encoding='utf8',errors='replace')
     for label,marker,wanted in [('zero','PHOTOZERO','0'),('three','PHOTOTHREE','3')]:
      if marker in text and label not in photographed:
       pe=dict(env,CK0736_EXPECT_NODES=wanted,CK0736_CAPTURE_NAME='launcher-'+label)
       with (V/('photo-'+label+'.log')).open('wb') as log:subprocess.run([__import__('sys').executable,'-X','utf8',R/'scripts/ck0736fix_photo.py'],env=pe,stdout=log,stderr=subprocess.STDOUT,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
       photographed.add(label);(P/('photo-'+label+'.done')).write_text('Capture attempted; see receipt')
     proc=psutil.Process(p.pid);samples.append(dict(at=time.time(),pid=p.pid,gdi=api.GetGuiResources(handle,0),user=api.GetGuiResources(handle,1),handles=proc.num_handles(),rss=proc.memory_info().rss,threads=proc.num_threads()));save('gdi-samples.json',samples)
    except psutil.Error:break
  finally:
   if handle:kernel.CloseHandle(handle)
 thread=threading.Thread(target=monitor);thread.start()
 try:code=p.wait(1200)
 finally:stop.set();thread.join(3)
rows=[]
for line in (V/'robot.log').read_text(encoding='utf8',errors='replace').splitlines():
 if line.startswith('RESULT '):
  a=line.split(' ',4);rows.append(dict(cycle=int(a[1]),status=a[2],at=a[3],detail=a[4] if len(a)>4 else ''))
save('robot.json',rows)
images=E/'images';images.mkdir(exist_ok=True)
from PIL import Image,ImageStat
proof=[]
for file in P.glob('native-fix-*.png'):
 im=Image.open(file);valid=im.width>=700 and im.height>=400 and any(hi>lo for lo,hi in ImageStat.Stat(im.convert('RGB')).extrema)
 shutil.copy2(file,images/file.name);proof.append(dict(file=file.name,size=im.size,valid=valid))
save('launcher-photo.json',proof)
checkpoint('robot','PASS' if len(rows)==30 and all(x['status']=='PASS' for x in rows) else 'FAIL',cycles=len(rows),exit=code)
