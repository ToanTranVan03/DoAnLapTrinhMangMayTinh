"""FINAL-VERIFY sequential runner. Uses owned data on D and an explicitly selected QA stage."""
import os,sys,json,subprocess,traceback
from pathlib import Path
os.environ['CK_QA_VERIFY']='1'
import ck0736_final_fix as q

def child(name,args,extra=None):
 try:q.run(name,args,timeout=3600,extra=extra)
 except Exception:q.save(name+'-runner-error.json',{'error':traceback.format_exc()});return False
 return True

def regression():
 q.regression()
 checks=[child('extra-'+mode,[sys.executable,q.R/'scripts/ck0736_final_fix_extra.py',mode]) for mode in ['discovery','formats','replay']]
 checks.append(child('launcher-all',[sys.executable,q.R/'scripts/ck0736_final_fix_launcher.py']))
 state=json.loads(q.STATE.read_text(encoding='utf8'));assert all(checks) and all(state[name]['status']=='PASS' for name in ['clean-maven','engine','disk10','functional','audit','boundary','dense']), 'One or more regression groups failed; inspect receipts'

def soak():
 child('soak-controller',[sys.executable,q.R/'scripts/ck0736_final_fix_extra.py','soak'])

def acl():
 q.run('acl-compile',[q.J/'javac.exe','--release','21','-encoding','UTF-8','-cp',q.CP,'-d',q.M/'test-classes',q.R/'src/test/java/vn/doan/laptrinhmang/WindowsAclTest.java'])
 q.run('acl-native',[q.J/'java.exe','-cp',q.CP+';'+str(q.M/'test-classes'),'vn.doan.laptrinhmang.WindowsAclTest'])
 assert 'WINDOWS ACL TESTS PASSED' in (q.V/'acl-native.log').read_text(encoding='utf8')

def dpi():
 C=q.S/'launcher-classes';cp=str(C)+';'+q.CP
 for w,h in [(1366,768),(1440,900),(1536,864),(1600,900),(1920,1080),(2560,1440)]:
  for scale in [1,1.25,1.5,1.75,2]:
   name='dpi-'+str(w)+'-'+str(h)+'-'+str(scale);folder=q.S/name;folder.mkdir(exist_ok=True);q.run(name,[q.J/'java.exe','-Dsun.java2d.uiScale='+str(scale),'-Dlan.transfer.test=true','-Dlan.transfer.test.hidden=true','-Dlan.transfer.test.bounds='+str(int(w/scale))+'x'+str(int(h/scale)),'-Dlan.transfer.root='+str(folder),'-cp',cp,'LauncherRenderTest',q.V/(name+'.png'),str(scale)],timeout=120)
 q.checkpoint('dpi-emulated','PASS',cases=30,native=False)

def phase1():
 import psutil,time
 while any((p.info['name'] or '').lower().startswith('python') and any(str(a).endswith('ck0736_final_verify.py') for a in p.info['cmdline'] or []) and 'regression' in (p.info['cmdline'] or []) for p in psutil.process_iter(['name','cmdline'])):time.sleep(2)
 acl();dpi();assert child('benchmark-E-controller',[sys.executable,q.R/'scripts/ck0736_final_fix_benchmark.py'],{'CK_FINAL_BENCH_ONLY_E':'1'})

def completion():
 import time,psutil,hashlib,zipfile,statistics,shutil
 while any((p.info['name'] or '').lower().startswith('python') and any(str(a).endswith('ck0736_final_verify.py') for a in p.info['cmdline'] or []) and 'regression' in (p.info['cmdline'] or []) for p in psutil.process_iter(['name','cmdline'])):time.sleep(2)
 state=json.loads(q.STATE.read_text(encoding='utf8'))
 for name in ['clean-maven','functional','audit','boundary','dense','extra-discovery','extra-formats','extra-replay','launcher-all']:assert state[name]['status']=='PASS',name
 acl()
 assert child('benchmark-E-controller',[sys.executable,q.R/'scripts/ck0736_final_fix_benchmark.py'],{'CK_FINAL_BENCH_ONLY_E':'1'})
 old=q.R/'CUOI_KY/CK07_3_6_FINAL_FIX/evidence/benchmark-validated-raw.jsonl'
 retained=[json.loads(line) for line in old.read_text(encoding='utf8').splitlines() if json.loads(line)['scenario']!='E-return'] if old.exists() and os.getenv('CK_QA_KEEP_HISTORICAL')=='1' else []
 if retained:
  proof=json.loads((q.V/'benchmark-final-method-provenance.json').read_text(encoding='utf8'));assert proof['currentJarSha256']==q.sha(q.M/'lan-transfer.jar'), 'Re-audit provenance before reusing old measurements'
 measured=[json.loads(line) for line in (q.V/'benchmark-return-verified-raw.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(retained) in [0,315] and len(measured)==45 and all(r['status']=='PASS' for r in measured)
 for r in measured:
  w=r['returnEvidence'];assert w['postReturnChunks']>0 and w['postReturnBytes']>0 and w['offRequestedEpoch']<=w['offExitedEpoch']<w['serviceRepublishedEpoch']<=w['firstBackendAcceptedEpoch']<=r['backendCompletedAt']/1000
 rows=retained+measured;groups={}
 for r in rows:groups.setdefault((r['profile'],r['scenario'],r['mib'],r['algorithm']),[]).append(r)
 summary=[]
 for (profile,scenario,mib,alg),runs in sorted(groups.items()):
  x=[r['seconds'] for r in runs];assert all(r['status']=='PASS' for r in runs)
  summary.append({'scenario':profile+' / '+scenario+' / '+str(mib)+'MiB','algorithm':alg,'runs':len(x),'meanSeconds':statistics.mean(x),'medianSeconds':statistics.median(x),'minSeconds':min(x),'maxSeconds':max(x),'stddevSeconds':statistics.stdev(x),'p95Seconds':None,'p95Note':'Not estimated: fewer than 20 independent samples per group','meanGoodput':statistics.mean(r['goodput'] for r in runs),'retryRequests':sum(r['retryRequests'] for r in runs),'failoverAttempts':sum(r['failoverAttempts'] for r in runs)})
 jar=q.sha(q.M/'lan-transfer.jar')
 q.save('benchmark-summary.json',{'scope':('Measured JARs: new E '+jar+'; retained non-E '+retained[0]['jarSha256']+'. ' if retained else '')+str(len(rows))+' valid algorithm trials: '+str(len(retained))+' retained FINAL-FIX non-E (explicit opt-in after checking transfer code provenance), 45 newly measured E. E receiver caps: 1/8/16 MiB/s for 16/128/256 MiB. Compare within conditions; HTTP loopback forwarding to actual Java A/B, Java receiver. Separate HTTPS/mTLS baseline. Not physical LAN; no universal fastest scheduler.','jarSha256':jar,'retainedMeasuredJarSha256':retained[0]['jarSha256'] if retained else None,'summary':summary})
 q.save('benchmark-validity.json',{'retainedNonE':len(retained),'newE':45,'totalValid':len(rows),'excludedOldE':'Missing mandatory post-return evidence; preserved, never backfilled','newJar':jar,'newTrials':45,'groups':len(groups)})
 with (q.V/'benchmark-validated-raw.jsonl').open('w',encoding='utf8') as out:
  for r in rows:out.write(json.dumps(r,ensure_ascii=False)+'\n')
 assert child('benchmark-ui-controller',[sys.executable,q.R/'scripts/ck0736_final_fix_layout.py','benchmark_ui'])
 assert child('layout-controller',[sys.executable,q.R/'scripts/ck0736_final_fix_layout.py','layout'])
 assert child('soak-controller',[sys.executable,q.R/'scripts/ck0736_final_fix_extra.py','soak'])
 q.checkpoint('sequential-acceptance','PASS')

if __name__=='__main__':globals()[sys.argv[1]]()
