"""CK0736 Launcher acceptance: isolated tests only, never user browser/processes.
Run Maven first. --build-dir points to that build output, not an old application JAR.
"""
from pathlib import Path
import os,sys,json,time,subprocess,shutil,hashlib,argparse,threading,traceback
R=Path(__file__).resolve().parents[1];parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['unit','render']);parser.add_argument('--build-dir',default='target');parser.add_argument('--before-source');args=parser.parse_args()
S=R/'target/launcher-final';S.mkdir(parents=True,exist_ok=True);T=S/'temp';T.mkdir(exist_ok=True);E=R/'CUOI_KY/CK07_3_6_LAUNCHER_FINAL';V=E/'evidence';V.mkdir(parents=True,exist_ok=True);images=V/'images';images.mkdir(exist_ok=True)
M=(R/args.build_dir).resolve();J=Path(os.environ.get('JAVA_HOME','C:/Program Files/Java/jdk-21'))/'bin';env=dict(os.environ,TEMP=str(T),TMP=str(T),JAVA_HOME=str(J.parent),PYTHONIOENCODING='utf-8',LAN_TRANSFER_NO_BROWSER='1');env['JAVA_TOOL_OPTIONS']='-Xms16m -Xmx256m -XX:+UseSerialGC -Djava.io.tmpdir='+str(T)+' -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8'
classes=S/'launcher-classes';classes.mkdir(exist_ok=True);CP=str(classes)+';'+str(M/'classes')+';'+str(M/'lib/*');results=[]
def save(n,v):(V/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def run(name,command,extra=None,timeout=180):
 assert shutil.disk_usage('D:/').free>8*2**30;start=time.time()
 with (V/(name+'.log')).open('wb') as out:p=subprocess.run([str(x) for x in command],cwd=R,env=dict(env,**(extra or {})),stdout=out,stderr=subprocess.STDOUT,timeout=timeout)
 row={'id':name,'status':'PASS' if p.returncode==0 else 'FAIL','seconds':time.time()-start};results.append(row);save(args.mode+'-results.json',results);print(name,row['status'],flush=True);return row
files=[R/'tools/portable-final/Launcher.java']+list((R/'tools/portable-final/tests').glob('*.java'))
assert run('compile-launcher-final',[J/'javac.exe','--release','21','-encoding','UTF-8','-cp',str(M/'classes')+';'+str(M/'lib/*'),'-d',classes,*files])['status']=='PASS'
if args.mode=='unit':
 assert run('admin45',[J/'java.exe','-Djava.awt.headless=true','-Dlan.transfer.test=true','-Dlan.transfer.root='+str(S/'unit'),'-cp',CP,'LauncherAdminTest'],{'LAN_TRANSFER_TEST_BASE':'33500'})['status']=='PASS'
else:
 if args.before_source:
  source=Path(args.before_source);original=source.read_text(encoding='utf8');b=S/'before-render';b.mkdir(exist_ok=True);(b/'Launcher.java').write_text(original.replace('frame.setVisible(true)','frame.setVisible(false)'),encoding='utf8')
  (b/'BeforeShot.java').write_text('import javax.swing.*;import java.awt.image.*;import javax.imageio.*;import java.nio.file.*;public class BeforeShot{public static void main(String[]a)throws Exception{Launcher.menu();try{SwingUtilities.invokeAndWait(()->{try{var f=Launcher.frame;var im=new BufferedImage(f.getContentPane().getWidth(),f.getContentPane().getHeight(),1);var g=im.createGraphics();f.getContentPane().printAll(g);g.dispose();ImageIO.write(im,"png",Path.of(a[0]).toFile());}catch(Exception e){throw new RuntimeException(e);}});}finally{SwingUtilities.invokeAndWait(()->Launcher.frame.dispose());}}}',encoding='utf8')
  assert run('before-compile',[J/'javac.exe','-encoding','UTF-8','-d',b,b/'Launcher.java',b/'BeforeShot.java'])['status']=='PASS'
  assert run('before-render',[J/'java.exe','-Dlan.transfer.root='+str(b/'data'),'-cp',b,'BeforeShot',images/'01_before_component.png'])['status']=='PASS'
  save('before-image-provenance.json',{'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'adaptation':'Only setVisible(false) in isolated compile copy; no state/data fabricated','type':'Actual Swing component render, not native Windows capture'})
 for w,h in [(1280,720),(1366,768),(1536,864),(1600,900),(1920,1080),(2560,1440)]:
  for scale in [1,1.25,1.5,1.75,2]:
   name=f'layout-{w}x{h}-{scale}';root=S/name;root.mkdir(exist_ok=True);bounds=f'{int(w/scale)}x{int(h/scale)}'
   run(name,[J/'java.exe','-Dsun.java2d.uiScale='+str(scale),'-Dlan.transfer.test=true','-Dlan.transfer.test.hidden=true','-Dlan.transfer.test.bounds='+bounds,'-Dlan.transfer.root='+str(root),'-cp',CP,'LauncherRenderTest',images/(name+'_component.png'),str(scale)])
 assert all(x['status']=='PASS' for x in results),[x for x in results if x['status']!='PASS']
print('Launcher acceptance group PASS',args.mode,flush=True)
