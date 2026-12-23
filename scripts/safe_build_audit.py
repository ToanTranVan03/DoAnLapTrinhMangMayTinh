"""Read-only guard for the normal Maven/NetBeans durable data layout."""
from pathlib import Path
import argparse,json,xml.etree.ElementTree as ET

def audit(root):
 root=root.resolve();ns={'m':'http://maven.apache.org/POM/4.0.0'};pom=ET.parse(root/'pom.xml').getroot();checks=[]
 def check(name,value):checks.append({'check':name,'ok':bool(value)})
 build=pom.findtext('m:build/m:directory','target',ns).replace('${project.basedir}',str(root));build=Path(build);build=build if build.is_absolute() else root/build
 check('Build output remains project target',build.resolve()==(root/'target').resolve())
 for item in pom.findall('.//m:lan.launcher.root',ns):
  value=(item.text or '').replace('${project.basedir}',str(root)).replace('${project.build.directory}',str(build));path=Path(value).resolve()
  check('Configured Launcher data outside Clean',not path.is_relative_to(build.resolve()) and not path.is_relative_to((root/'.build').resolve()))
 for plugin in pom.findall('m:build/m:plugins/m:plugin',ns):
  if plugin.findtext('m:artifactId',namespaces=ns)=='maven-clean-plugin':
   check('Clean is active',plugin.findtext('m:configuration/m:skip','false',ns)!='true')
   check('Clean uses real default outputs',plugin.findtext('m:configuration/m:excludeDefaultDirectories','false',ns)!='true')
   check('Clean does not follow links',plugin.findtext('m:configuration/m:followSymLinks','true',ns)=='false')
   check('No extra destructive Clean filesets',not plugin.findall('m:configuration/m:filesets/m:fileset',ns))
 check('Legacy durable default removed from target',not (root/'target/desktop/data').exists())
 mappings={a.findtext('actionName'):[g.text for g in a.findall('goals/goal')] for a in ET.parse(root/'nbactions.xml').getroot().findall('action')}
 for name,goals in [('clean',['clean']),('build',['package']),('rebuild',['clean','package'])]:check('NetBeans '+name+' matches verified lifecycle',mappings.get(name)==goals)
 action=(root/'nbactions.xml').read_text('utf-8-sig');check('F6 uses approved DesktopMain','vn.doan.laptrinhmang.DesktopMain' in action and 'tools/portable-final/RUN.ps1' in action)
 return {'project':str(root),'status':'PASS' if all(x['ok'] for x in checks) else 'FAIL','checks':checks}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args();result=audit(a.project);print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['status']=='PASS' else 1)
