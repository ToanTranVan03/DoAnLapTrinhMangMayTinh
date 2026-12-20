from ck0736fix_common import *
import subprocess,sys,traceback
P=c.D;command=P/'paint-probe.command';ack=P/'paint-probe.ack'
for x in [command,ack]:x.unlink(missing_ok=True)
source=S/'PaintProbe.java'
source.write_text('''public class PaintProbe {
 static void dump(java.awt.Component c,int depth){if(depth>4)return;System.out.println("TREE "+depth+" "+c.getClass().getName()+" "+c.getBounds()+" valid="+c.isValid()+" showing="+c.isShowing());if(c instanceof java.awt.Container p)for(var child:p.getComponents())dump(child,depth+1);}
 public static void main(String[] a)throws Exception{
  Launcher.main(new String[]{"menu"});javax.swing.SwingUtilities.invokeAndWait(()->dump(Launcher.frame,0));System.out.println("PROBE READY");String old="";
  while(true){String cmd=java.nio.file.Files.exists(java.nio.file.Path.of("paint-probe.command"))?java.nio.file.Files.readString(java.nio.file.Path.of("paint-probe.command")):"";
   if(!cmd.equals(old)){old=cmd;if(cmd.equals("finish"))break;
    javax.swing.SwingUtilities.invokeAndWait(()->{if(cmd.equals("validate"))Launcher.frame.validate();if(cmd.equals("paint")){Launcher.frame.getRootPane().paintImmediately(0,0,Launcher.frame.getWidth(),Launcher.frame.getHeight());java.awt.Toolkit.getDefaultToolkit().sync();}dump(Launcher.frame,0);});java.nio.file.Files.writeString(java.nio.file.Path.of("paint-probe.ack"),cmd);
   }Thread.sleep(50);
  }javax.swing.SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());
 }
}''',encoding='utf8')
c.command([c.J/'javac.exe','-cp',P/'classes','-d',P/'classes',source],'paint-probe-compile.log')
env=dict(c.ENV,CK0736_EXPECT_NODES='3',CK0736_CAPTURE_NAME='launcher-three-final')
observations=[]
with (V/'paint-probe-model.log').open('wb') as out:
 p=subprocess.Popen([P/'runtime/bin/java.exe','-cp','classes','PaintProbe'],cwd=P,env=env,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 owner=load('soak-owner.json');owner['menuPid']=p.pid;owner['guiDiagnosticReplacement']=True;save('soak-owner.json',owner)
 try:
  deadline=time.monotonic()+15
  while 'PROBE READY' not in (V/'paint-probe-model.log').read_text(encoding='utf8',errors='replace') and time.monotonic()<deadline:time.sleep(.05)
  for stage in ['initial','validate','paint']:
   if stage!='initial':
    command.write_text(stage);deadline=time.monotonic()+10
    while (not ack.exists() or ack.read_text()!=stage) and time.monotonic()<deadline:time.sleep(.05)
   with (V/('paint-probe-'+stage+'.log')).open('wb') as log:q=subprocess.run([sys.executable,'-X','utf8',R/'scripts/ck0736fix_photo.py'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
   observations.append({'stage':stage,'captureExit':q.returncode});save('paint-probe.json',observations)
   if q.returncode==0:break
  while not (V/'web-stable-final/receipt.json').exists():time.sleep(3)
 finally:command.write_text('finish');p.wait(15)
