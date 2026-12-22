"""Launcher and runtime QA using the shared source, fixed Java path, hidden components, owned nodes."""
import ck0736_final_fix as q
from ck0736_final_fix import *
C=S/'launcher-classes';C.mkdir(exist_ok=True);cp=';'.join(map(str,[C,M/'classes',M/'lib/*']));sources=[R/'tools/portable-final/Launcher.java',*(R/'tools/portable-final/tests').glob('*.java')]
q.run('launcher-compile',[J/'javac.exe','--release','21','-encoding','UTF-8','-cp',CP,'-d',C,*sources])
q.run('launcher-admin45',[J/'java.exe','-Djava.awt.headless=true','-Dlan.transfer.test=true','-Dlan.transfer.root='+str(S/'launcher-unit'),'-cp',cp,'LauncherAdminTest'],extra={'LAN_TRANSFER_TEST_BASE':'34900'})
fixture=S/'launcher-project';(fixture/'tools/portable-final').mkdir(parents=True,exist_ok=True)
for f in ['pom.xml','tools/portable-final/Launcher.java','tools/portable-final/HUONG_DAN_NHANH.html','tools/portable-final/RUN.ps1']:shutil.copy2(R/f,fixture/f)
q.run('launcher-30view-10node',[J/'java.exe','-Dlan.transfer.test=true','-Dlan.transfer.test.hidden=true','-Dlan.transfer.test.viewCycles=30','-Dlan.transfer.dev.bind=127.0.0.1','-Dlan.transfer.dev.root='+str(S/'launcher-data'),'-cp',cp,'ComponentLifecycle',V/'launcher-images'],cwd=fixture,timeout=1500,extra={'LAN_TRANSFER_TEST_BASE':'34900'})
# Retain original CLI-equivalent and Unicode tests, redirecting all mutable paths/evidence.
for mode in ['cycles','paths']:
 text=(R/'scripts/ck0736_launcher_checks.py').read_text(encoding='utf8');lines=text.splitlines()
 for i,l in enumerate(lines):
  if l.startswith('R=Path(__file__)'):lines[i]='R=Path('+repr(str(R))+');S=Path('+repr(str(S))+');V=Path('+repr(str(V))+');M=S/"maven";J=Path("C:/Program Files/Java/jdk-21/bin");T=S/"temp";T.mkdir(exist_ok=True)';break
 # Constant port namespace remains isolated and preflighted by the existing tests.
 text='\n'.join(lines).replace("R/'.launcher-final-f6-pom.xml'","R/'.ck0736-final-fix-f6-pom.xml'")
 text=text.replace("R/'target/launcher-final'","Path('"+S.as_posix()+"')").replace("R/'CUOI_KY/CK07_3_6_LAUNCHER_FINAL/evidence'","Path('"+V.as_posix()+"')").replace("S/'current'","S/'maven'").replace('for cycle in range(10):','for cycle in range(30):')
 wrapper=S/('launcher-'+mode+'.py');wrapper.write_text(text,encoding='utf8');q.run('launcher-'+mode,[sys.executable,wrapper,mode],timeout=1500)
for count in [1,2,4,None]:
 opts=q.env['JAVA_TOOL_OPTIONS'].replace(' -XX:ActiveProcessorCount=2','');args=[J/'java.exe']+(['-XX:ActiveProcessorCount='+str(count)] if count else [])+['-cp',CP+';'+str(M/'test-classes'),'vn.doan.laptrinhmang.TlsCarrierRegressionTest']
 q.run('cpu-'+str(count or 'native'),args,extra={'JAVA_TOOL_OPTIONS':opts})
q.checkpoint('native-windows','BLOCKED',reason='This component/CLI harness does not exercise native F6 GUI, FileDialog, Explorer or default associations; separate desktop acceptance required',multipleFiles='Not supported by existing file picker',folderPick='Not supported by existing LOAD dialog')
print('Launcher/CLI/Unicode/CPU groups finished',flush=True)
