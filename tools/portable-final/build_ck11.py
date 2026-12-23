import pathlib,zipfile,hashlib,shutil,subprocess,os,json,argparse
parser=argparse.ArgumentParser();parser.add_argument('--runtime',type=pathlib.Path,required=True);parser.add_argument('--work',type=pathlib.Path,required=True);args=parser.parse_args()
R=pathlib.Path(__file__).resolve().parents[2]; W=args.work.resolve(); S=R; stage=W/'portable-stage'; stage.mkdir(parents=True,exist_ok=False)
archive=args.runtime.resolve(); assert hashlib.sha256(archive.read_bytes()).hexdigest()=='e15ee1e54a5a3b38027a09cedfa87bc3348d7dd3ce50866dd3d9671d7fffc6c1'
with zipfile.ZipFile(archive) as z:
 names=z.namelist(); roots=[n[:-7] for n in names if n.endswith('/release')]; assert len(roots)==1
 prefix=roots[0]
 for n in names:
  if not n.startswith(prefix) or n.endswith('/'): continue
  rel=pathlib.PurePosixPath(n[len(prefix):]); assert '..' not in rel.parts and not rel.is_absolute()
  dest=stage/'runtime'/pathlib.Path(*rel.parts);dest.parent.mkdir(parents=True,exist_ok=True)
  with z.open(n) as source,dest.open('wb') as out:shutil.copyfileobj(source,out)
inputs=stage/'input'; inputs.mkdir(); classes=stage/'classes';classes.mkdir(); shutil.copy2(S/'target/lan-transfer.jar',inputs/'lan-transfer.jar');shutil.copytree(S/'target/lib',inputs/'lib')
boot=stage/'PortableBootstrap.java';boot.write_text('''import java.nio.file.*; public final class PortableBootstrap { public static void main(String[] args) throws Exception { String command=ProcessHandle.current().info().command().orElseThrow(); Path root=Path.of(command).toRealPath().getParent(); System.setProperty("lan.transfer.root",root.toString()); Launcher.main(args); } }''',encoding='utf8')
jdk=pathlib.Path(os.environ['JAVA_HOME'])/'bin'; subprocess.run([str(jdk/'javac.exe'),'--release','21','-encoding','UTF-8','-d',str(classes),str(S/'tools/portable-final/Launcher.java'),str(boot)],check=True)
subprocess.run([str(jdk/'jar.exe'),'--create','--file',str(inputs/'launcher.jar'),'--main-class','Launcher','-C',str(classes),'.'],check=True)
subprocess.run([str(jdk/'jpackage.exe'),'--type','app-image','--name','LAN Transfer Pro','--dest',str(stage),'--input',str(inputs),'--main-jar','launcher.jar','--main-class','PortableBootstrap','--runtime-image',str(stage/'runtime'),'--vendor','Nhom 6 HUTECH'],check=True)
p=stage/'LAN Transfer Pro';shutil.copy2(S/'tools/portable-final/HUONG_DAN_NHANH.html',p/'HUONG_DAN_NHANH.html')
lines=[]
for f in sorted((p/'app').rglob('*.jar')):lines.append(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(p).as_posix())
(p/'app/SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('STAGE_READY',p,flush=True)

root=p
(root/'scripts').mkdir(exist_ok=True)
shutil.copy2(S/'tools/portable-final/RUN.ps1',root/'scripts/RUN.ps1')
(root/'LAN Transfer Pro.exe').rename(root/'LAN Transfer Core.exe')
csc=pathlib.Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
subprocess.run([str(csc),'/nologo','/target:winexe','/platform:x64','/reference:System.Windows.Forms.dll','/out:'+str(root/'LAN Transfer Pro.exe'),str(S/'tools/portable-final/Bootstrap.cs')],check=True)
print('BOOTSTRAP_READY',root,flush=True)
