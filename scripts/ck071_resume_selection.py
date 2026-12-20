from pathlib import Path
import subprocess,json,sys
root=Path(__file__).resolve().parents[1];out=root/'CUOI_KY/CK07_1/evidence/resume/selection-final-20';out.mkdir(exist_ok=True)
source=(root/'scripts/ck071_regression.py').read_text();prefix=source[:source.index("names=['ck064_acceptance'")];results=[]
for i in range(20):
 code="__file__=str(__import__('pathlib').Path.cwd()/'scripts/ck071_regression.py')\n"+prefix
 code+="\ntest=adapt('ck062_acceptance');test=test[:test.index('  # Discovery wave')]+\"  print('FOCUSED SELECTION PASS',len(checks),flush=True)\\nif __name__=='__main__':main()\\n\";test=test.replace('t.OUT=t.ROOT',\"t.JAR=t.ROOT/'target/ck071-selection.jar'\\nt.OUT=t.ROOT\");run('focused',test)\n"
 code=code.replace('evidence/regression','evidence/resume/selection-final-20/run-'+str(i))
 p=subprocess.run([sys.executable,'-X','utf8','-c',code],cwd=root,capture_output=True)
 (out/(str(i)+'.log')).write_bytes(p.stdout+p.stderr);results.append({'run':i,'exitCode':p.returncode});(out/'results.json').write_text(json.dumps(results));print(i,p.returncode,flush=True)
