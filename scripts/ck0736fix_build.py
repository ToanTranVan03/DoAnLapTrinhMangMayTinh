from ck0736fix_common import *
import zipfile,traceback
p=R/'.ck0736fix-pom.xml';assert not p.exists()
text=(R/'pom.xml').read_text(encoding='utf8').replace('<build>','<build><directory>'+str(S/'maven').replace('\\','/')+'</directory>',1)
p.write_text(text,encoding='utf8')
try:c.command(['C:/Program Files/NetBeans-22/netbeans/java/maven/bin/mvn.cmd','-o','-f',p,'clean','package'],'maven.log',timeout=600)
finally:p.unlink(missing_ok=True)
(S/'storage').mkdir(exist_ok=True)
c.command([c.J/'java.exe','-cp',str(S/'maven/classes')+';'+str(S/'maven/test-classes')+';'+str(S/'maven/lib/*'),'vn.doan.laptrinhmang.StorageFaultInjectionTest',S/'storage'],'storage.log',timeout=120)
with zipfile.ZipFile(S/'maven/lan-transfer.jar') as z:
 assert z.testzip() is None
 for path in (R/'src/main/resources').rglob('*'):
  if path.is_file():assert z.read(path.relative_to(R/'src/main/resources').as_posix())==path.read_bytes()
save('build.json',{'status':'PASS','jar':c.sha(S/'maven/lan-transfer.jar'),'source':c.source(),'CRC':'PASS','resourcesByteExact':True})
checkpoint('clean-build','PASS')
