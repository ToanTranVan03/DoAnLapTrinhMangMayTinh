from ck0736fix_common import *
import sys
code='public class FixLoopbackStart {public static void main(String[] a)throws Exception{Launcher.environment();Launcher.start(a[1],"127.0.0.1");}}'
(S/'FixLoopbackStart.java').write_text(code,encoding='utf8')
c.command([c.J/'javac.exe','-cp',c.D/'classes','-d',c.D/'classes',S/'FixLoopbackStart.java'],'soak-loopback-compile.log')
os.environ['CK0736_FINAL_BUILD']='1'
source=(R/'scripts/ck0736_soak.py').read_text(encoding='utf8')
assert "'Launcher',a,r" in source
source=source.replace("'Launcher',a,r","'FixLoopbackStart' if a=='start' else 'Launcher',a,r")
source=source.replace('Launcher.environment();Launcher.menu();Thread.sleep','Launcher.environment();Launcher.menu();javax.swing.SwingUtilities.invokeAndWait(()->{for(int i=0;i<Launcher.adapters.getItemCount();i++)if(Launcher.adapters.getItemAt(i).contains("127.0.0.1"))Launcher.adapters.setSelectedIndex(i);});Thread.sleep')
(c.D/'soak-menu-three.ready').unlink(missing_ok=True)
ready='var ready=new java.util.concurrent.atomic.AtomicBoolean();for(int i=0;i<200;i++){javax.swing.SwingUtilities.invokeAndWait(()->ready.set(Launcher.count.getText().replace(" ","").startsWith("3/3")));if(ready.get()){java.nio.file.Files.writeString(java.nio.file.Path.of("soak-menu-three.ready"),"3");break;}Thread.sleep(50);}Thread.sleep(2000000)'
source=source.replace('Thread.sleep(2000000)',ready)
exec(compile(source,'ck0736fix-soak-loopback','exec'))
