"""Allowlist package. Reuse licensed Temurin21 runtime; no system/user data or keys."""
from pathlib import Path
import zipfile,hashlib,json,shutil,subprocess,os,datetime,re,argparse
from java_tools import java_tool
R=Path(__file__).resolve().parents[1];E=R/'CUOI_KY/CK07_3/evidence';E.mkdir(parents=True,exist_ok=True)
S=R/'target/ck073-package';P=S/'LAN_TRANSFER_PRO_NHOM_6';O=R/'CUOI_KY/RELEASE/LAN_TRANSFER_PRO_NHOM_6_FINAL_PORTABLE.zip';T=R/'tools/portable-final';JDK=Path(os.environ['CK073_JDK']) if os.environ.get('CK073_JDK') else java_tool('javac').parent.parent
parser=argparse.ArgumentParser(description='Build the Windows x64 portable from source and a clean vendor runtime ZIP. No automatic download.')
parser.add_argument('--runtime-archive',type=Path,default=os.environ.get('LAN_TRANSFER_RUNTIME_ARCHIVE'),required=not os.environ.get('LAN_TRANSFER_RUNTIME_ARCHIVE'))
parser.add_argument('--output',type=Path,help='New staging ZIP under target; never overwrites an existing file')
parser.add_argument('--version',default='CK07.3')
parser.add_argument('--evidence-dir',type=Path)
parser.add_argument('--stage-only',action='store_true',help='Prepare and validate the distribution, without writing or changing a portable ZIP')
options=parser.parse_args()
if options.output:
 O=options.output.resolve();assert O.is_relative_to((R/'target').resolve()),'Candidate output must be under target'
if options.evidence_dir:
 E=options.evidence_dir.resolve();assert E.is_relative_to(R.resolve());E.mkdir(parents=True,exist_ok=True)
assert options.version in ['CK07.3','CK07.3.1']
runtime_archive=Path(options.runtime_archive).resolve()
assert runtime_archive.is_file(),'Supply a clean Temurin21 Windows x64 JRE ZIP; verify vendor SHA-256 first'
with zipfile.ZipFile(runtime_archive) as archive:
 candidates=[n for n in archive.namelist() if n.endswith('/release') or n=='release']
 candidates=[n for n in candidates if 'JAVA_VERSION="21.' in archive.read(n).decode('utf8',errors='ignore') and 'Eclipse Adoptium' in archive.read(n).decode('utf8',errors='ignore')]
 assert len(candidates)==1,'Expected exactly one clean Temurin21 runtime'
 runtime_prefix=candidates[0][:-len('release')]
 runtime_meta=archive.read(candidates[0]).decode('utf8');assert 'OS_ARCH="x86_64"' in runtime_meta and 'OS_NAME="Windows"' in runtime_meta
 assert runtime_prefix+'bin/java.exe' in archive.namelist() and runtime_prefix+'bin/keytool.exe' in archive.namelist()
assert shutil.disk_usage(R).free>8*2**30
assert options.stage_only or not O.exists(),'Final ZIP already exists: preserve and review before replacing'
assert not S.exists(),'Packaging sandbox already exists: preserve and inspect'
S.mkdir();(S/'owner.txt').write_text('CK07.3 packaging sandbox');P.mkdir()
for d in ['app/lib','scripts','licenses']:(P/d).mkdir(parents=True,exist_ok=True)
jar=R/'target/lan-transfer.jar';z=zipfile.ZipFile(jar);assert max(int.from_bytes(z.read(n)[6:8],'big') for n in z.namelist() if n.endswith('.class'))<=65
for p in (R/'src/main/resources/web').rglob('*'):
 if p.is_file():assert z.read('web/'+str(p.relative_to(R/'src/main/resources/web')).replace('\\','/'))==p.read_bytes(),p
shutil.copy2(jar,P/'app/lan-transfer.jar')
libs=[]
for name in ['bcprov-jdk18on-1.87.jar','sqlite-jdbc-3.55.0.0.jar']:
 src=R/'target/lib'/name;assert src.is_file();shutil.copy2(src,P/'app/lib'/name);libs.append(name)
 with zipfile.ZipFile(src) as dep:
  for n in dep.namelist():
   if not n.endswith('/') and not n.endswith('.class') and re.search(r'(LICENSE|NOTICE)',n,re.I):
    out=P/'licenses'/(name+'-'+n.replace('/','_'));out.write_bytes(dep.read(n))
with zipfile.ZipFile(runtime_archive) as oldzip:
 for n in oldzip.namelist():
  if n.startswith(runtime_prefix) and not n.endswith('/'):
   rel=Path(n[len(runtime_prefix):]);assert not rel.is_absolute() and '..' not in rel.parts
   if rel.parts[0] not in ['bin','conf','lib','legal','release','NOTICE','LICENSE','ASSEMBLY_EXCEPTION']:continue
   dest=P/'runtime'/rel;assert dest.resolve().is_relative_to(P.resolve());dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(oldzip.read(n))
release=(P/'runtime/release').read_text(encoding='utf8');assert 'Temurin-21.' in release and 'OS_ARCH="x86_64"' in release
for name in ['HUONG_DAN_NHANH.html','README.txt']:shutil.copy2(T/name,P/name)
shutil.copy2(T/'RUN.ps1',P/'scripts/RUN.ps1')
def bat(dest,action,role=''):
 args=' -Action '+action+(' -Role '+role if role else '')
 txt='@echo off\nsetlocal\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0'+('scripts\\' if dest.parent==P else '')+'RUN.ps1"'+args+'\nif errorlevel 1 pause\n'
 dest.write_bytes(txt.replace('\n','\r\n').encode('ascii'))
bat(P/'START.bat','menu');bat(P/'STOP.bat','stop-all')
for role,name in [('A','SOURCE_A'),('B','SOURCE_B'),('R','RECEIVER_R')]:
 bat(P/'scripts'/('START_'+name+'.bat'),'start',role);bat(P/'scripts'/('STOP_'+name+'.bat'),'stop',role)
for name,action in [('SHOW_IP','ip'),('CHECK_ENVIRONMENT','check'),('STOP_ALL','stop-all'),('START_HTTP_LAB','learn')]:bat(P/'scripts'/(name+'.bat'),action)
classes=S/'classes';classes.mkdir();
subprocess.run([str(JDK/'bin/javac.exe'),'--release','21','-encoding','UTF-8','-d',str(classes),str(T/'Launcher.java')],check=True)
subprocess.run([str(JDK/'bin/jar.exe'),'--create','--file',str(P/'app/launcher.jar'),'--main-class','Launcher','-C',str(classes),'.'],check=True)
hashes={str(p.relative_to(P)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in (P/'app').rglob('*.jar')}
(P/'app/SHA256SUMS.txt').write_text(''.join(h+'  '+n+'\n' for n,h in sorted(hashes.items())),encoding='utf8')
version={'product':'LAN Transfer Pro','group':'Nhóm 6','school':'HUTECH','release':options.version,'builtUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'gitHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'uncommittedSourceIncluded':True,'javaRuntime':re.search('JAVA_VERSION="([^"]+)"',release).group(1),'runtimeImplementor':'Eclipse Adoptium Temurin','runtimeReuse':'Explicit clean vendor runtime input; all runtime/legal retained','jarSHA256':hashes['app/lan-transfer.jar'],'scope':'Windows x64; no physical LAN acceptance claimed'}
(P/'VERSION.txt').write_text(json.dumps(version,ensure_ascii=False,indent=2),encoding='utf8')
(P/'licenses/THIRD_PARTY.txt').write_text('LAN Transfer Pro – Nhóm 6 – HUTECH\nJava runtime: Eclipse Temurin 21, original legal notices retained under runtime/legal.\nBouncy Castle bcprov 1.87: see packaged license and original JAR.\nSQLite JDBC 3.55.0.0: see packaged licenses and original JAR.\nSQLite native libraries remain inside the signed distribution JAR.\nNo private device keys or application database are distributed.\n',encoding='utf8')
for name in ['LICENSE','LICENSE.md','LICENSE.txt']:
 if (R/name).is_file():shutil.copy2(R/name,P/'licenses'/name)
entries=[]
for p in sorted(P.rglob('*')):
 assert not p.is_symlink() and not p.is_junction()
 if p.is_file():entries.append({'path':str(p.relative_to(P)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
# Only root allowlist. No runtime state, data, logs, personal files, source, Office or evidence.
allowed={'START.bat','STOP.bat','HUONG_DAN_NHANH.html','README.txt','VERSION.txt','app','runtime','scripts','licenses'}
assert {p.name for p in P.iterdir()}<=allowed
for x in entries:
 assert Path(x['path']).parts[0] in allowed
 assert not re.search(r'\.(p12|pfx|key|pem|db|sqlite|pcapng|zip|docx|pptx|xlsx|pdf|mp4|mp3|bin)$',x['path'],re.I),x['path']
if options.stage_only:
 (E/'package-stage.json').write_text(json.dumps({'stageOnly':True,'files':len(entries),'uncompressedBytes':sum(x['bytes'] for x in entries),'runtimeArchiveSHA256':hashlib.sha256(runtime_archive.read_bytes()).hexdigest(),'version':version},ensure_ascii=False,indent=2),encoding='utf8')
 print('STAGE ONLY: no portable ZIP created or modified',flush=True);raise SystemExit(0)
O.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(O,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
 for x in entries:out.write(P/x['path'],'LAN_TRANSFER_PRO_NHOM_6/'+x['path'])
with zipfile.ZipFile(O) as final:assert final.testzip() is None
receipt={'zip':str(O.relative_to(R)),'zipBytes':O.stat().st_size,'uncompressedBytes':sum(x['bytes'] for x in entries),'zipSHA256':hashlib.sha256(O.read_bytes()).hexdigest(),'fileCount':len(entries),'version':version,'runtimeSourceZipSHA256':hashlib.sha256(runtime_archive.read_bytes()).hexdigest(),'entries':entries,'crc':'PASS','allowlist':'PASS'}
(E/'package.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf8');(O.parent/'SHA256SUMS.txt').write_text(receipt['zipSHA256']+'  '+O.name+'\n',encoding='ascii');print('PACKAGED',receipt['zipBytes'],receipt['zipSHA256'],flush=True)
