import ck0736_run as c
from pathlib import Path
import xml.etree.ElementTree as ET,re,json,shutil,sqlite3
# Stage-only convenience scripts; official release generator/source and old Portable unchanged.
for name in ['README.txt','HUONG_DAN_NHANH.html']:
 text=(c.R/'tools/portable-final'/name).read_text(encoding='utf8')
 for old,new in [('28081','52231'),('28082','52232'),('28083','52233'),('18081','42231'),('18082','42232'),('18083','42233'),('8081','32231'),('8082','32232'),('8083','32233'),('19081','43231')]:text=text.replace(old,new)
 (c.D/name).write_text(text,encoding='utf8')
(c.D/'README.txt').write_text('BỘ CHẠY THỬ CK07.3.6 – KHÔNG PHẢI BẢN PORTABLE PHÁT HÀNH\nA/B/R: 32231/32232/32233. Chạy START_TEST.bat; dừng STOP_TEST.bat.\n\n'+(c.D/'README.txt').read_text(encoding='utf8'),encoding='utf8')
def bat(path,action,role=''):
 args=' -Action '+action+(' -Role '+role if role else '')
 path.write_bytes(('@echo off\r\nsetlocal\r\nset "LAN_TRANSFER_TEST_BASE=32230"\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0'+('scripts\\' if path.parent==c.D else '')+'RUN.ps1"'+args+'\r\nif errorlevel 1 pause\r\n').encode('ascii'))
for role,name in [('A','SOURCE_A'),('B','SOURCE_B'),('R','RECEIVER_R')]:
 bat(c.D/'scripts'/('START_'+name+'.bat'),'start',role);bat(c.D/'scripts'/('STOP_'+name+'.bat'),'stop',role)
for name,action in [('SHOW_IP','ip'),('CHECK_ENVIRONMENT','check'),('STOP_ALL','stop-all'),('START_HTTP_LAB','learn')]:bat(c.D/'scripts'/(name+'.bat'),action)
if (c.R/'target/CK0735 Launcher/licenses').exists():shutil.copytree(c.R/'target/CK0735 Launcher/licenses',c.D/'licenses',dirs_exist_ok=True)
ns={'m':'http://maven.apache.org/POM/4.0.0'};pom=ET.parse(c.R/'pom.xml').getroot()
profiles={p.find('m:id',ns).text:{x.tag.split('}')[-1]:x.text for x in p.find('m:properties',ns)} for p in pom.findall('m:profiles/m:profile',ns)}
assert all(' ' not in n for n in profiles)
assert [profiles[n]['lan.port'] for n in ['RunSourceA','RunSourceB','RunReceiverR']]==['8081','8082','8083']
assert all('RUN.ps1' in p.read_text() and 'runtime\\bin\\java' not in p.read_text() for p in c.D.rglob('*.bat'))
source=c.source();before=json.loads((c.V/'baseline.json').read_text(encoding='utf8'))['source'];changes={n:source.get(n) for n in set(before)|set(source) if before.get(n)!=source.get(n)}
c.save('source-audit.json',dict(productSourceChanges=changes,sourceFiles=len(source),sourceBytes=sum((c.R/p).stat().st_size for p in source),profiles=profiles,netbeansGUI='NOT RUN',entrypointsAllBootstrap=True,offlineGuidePresent=True,jarFrontendByteExact=True,javaRuntime='Java 21',metadataEncryption='SQLite metadata not encrypted at application level',reviewScope='Build, source inventory and targeted review of resource lifecycle, chunk commit/statistics, assembly, SourcePool, transfer queue, authenticated APIs; not formal verification'))
assert not changes
# Read only own completed sandboxes. No personal database is opened.
rows=[]
for receipt in c.V.glob('owner-*.json'):
 owner=json.loads(receipt.read_text(encoding='utf8'));root=Path(owner['sandbox'])
 if owner.get('case')=='stable' or root==c.D/'data':continue
 if not root.resolve().is_relative_to((c.R/'target').resolve()):continue
 for p in root.glob('*/**/*.db'):
  try:
   with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=1) as db:
    integrity=db.execute('pragma integrity_check').fetchall();tables=[x[0] for x in db.execute("select name from sqlite_master where type='table'")]
    row=dict(path=str(p.relative_to(c.R)),integrity=integrity,journalMode=db.execute('pragma journal_mode').fetchone()[0],tables=tables,status='PASS' if integrity==[('ok',)] else 'FAIL')
    rows.append(row)
  except Exception as e:rows.append(dict(path=str(p),status='BLOCKED',error=type(e).__name__))
c.save('sqlite-audit.json',rows);c.checkpoint('source-and-sqlite-audit','PASS' if all(x['status']=='PASS' for x in rows) else 'BLOCKED',databases=len(rows),productSourceChanged=False)
