from pathlib import Path
import json,csv,statistics,math,hashlib,zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];D=R/'CUOI_KY/CK07_2';E=D/'evidence';F=D/'bieu-do';F.mkdir(exist_ok=True)
bench=json.loads((E/'benchmark/results.json').read_text());b=[x for x in bench['rows'] if not x['warmup']];load=json.loads((E/'load/results.json').read_text());base=[x for x in load if not x.get('detailedSupplement')];protocol=json.loads((E/'security/protocol-cost.json').read_text())['rows'];uicost=json.loads((E/'ui-cost/results.json').read_text())['rows'];algs=['round-robin','rarest-first','adaptive'];names={'round-robin':'Round-robin','rarest-first':'Rarest-first','adaptive':'Adaptive/EWMA'};scenarios=['B%02d'%i for i in range(1,8)]
assert len(b)==105 and all(x['success'] and all(h['match'] for h in x['hashes']) for x in b);assert len(base)==20 and all(x['status']=='PASS' for x in load)
summary=[]
for sc in scenarios:
 for alg in algs:
  x=[x for x in b if x['scenario']==sc and x['algorithm']==alg];times=[r['seconds'] for r in x]
  summary.append({'scenario':sc,'algorithm':alg,'n':len(x),'mean':statistics.mean(times),'median':statistics.median(times),'stddev':statistics.stdev(times),'goodputMiBps':statistics.mean(r['goodputBytesPerSecond']/2**20 for r in x),'cpuSeconds':statistics.mean(r['cpuSecondsReceiver'] for r in x),'rssMiB':statistics.mean(r['peakRssReceiver']/2**20 for r in x),'retry':statistics.mean(r['retryRequests'] for r in x),'failover':statistics.mean(r['failoverAttempts'] for r in x)})
raw=[]
for order,x in enumerate(bench['rows'],1):
 endpoints=[q['endpoint'] for q in x['sources']];cnt=x['sourceValidChunks'];a=cnt.get(endpoints[0],0);z=cnt.get(endpoints[1],0)
 raw.append([x['scenario'],x['algorithm'],x['iteration'],x['warmup'],x['success'],x['seconds'],x['throughputBytesPerSecond']/2**20,x['goodputBytesPerSecond']/2**20,x['cpuSecondsReceiver'],x['peakRssReceiver']/2**20,x['retryRequests'],x['failoverAttempts'],a,z,x['validChunks'],all(h['match'] for h in x['hashes']),x['payloadBytes']/2**20,x['jarSha256'],order])
raw.sort(key=lambda x:(x[3],scenarios.index(x[0]),algs.index(x[1]),x[2]))
cost=[]
for x in protocol:cost.append(['HTTP/mTLS',x['mode'],x['pair'],x['warmup'],x['seconds'],x['cpuSecondsReceiver'],x['peakRSSBytes']/2**20,'8MiB;warm pools;Java sources;elapsed enqueue→COMPLETED'])
for x in uicost:cost.append(['Dashboard' if x['feature']=='dashboard' else 'Animation','ON' if x['on'] else 'OFF',x['pair'],x['warmup'],x['seconds'],x['receiverCPUSeconds'],x['peakReceiverRSS']/2**20,'32MiB;Java sources;recordingOFF;elapsed enqueue→COMPLETED'])
with (R/'CUOI_KY/CK06_FINAL/measurements/recording-pairs.csv').open(encoding='utf-8-sig') as f:
 for x in csv.DictReader(f):
  if x['phase']=='optimized':cost.append(['Recording CK06-FINAL','ON' if x['recording']=='True' else 'OFF',int(x['pair']),x['warmup']=='True',float(x['activeSeconds']),float(x['receiverCPUSeconds']),float(x['peakReceiverRSSBytes'])/2**20,'HISTORICAL32MiB;activeMillis only;not current elapsed;flush measured separately'])
groups=['HTTP/mTLS','Dashboard','Animation','Recording CK06-FINAL'];cost.sort(key=lambda x:(groups.index(x[0]),x[1],x[3],x[2]));pairs=[]
for group in groups:
 off,on=('HTTP','mTLS') if group=='HTTP/mTLS' else ('OFF','ON')
 for pair in sorted({x[2] for x in cost if x[0]==group and not x[3]}):
  a=next(i+2 for i,x in enumerate(cost) if x[0]==group and x[1]==off and x[2]==pair and not x[3]);z=next(i+2 for i,x in enumerate(cost) if x[0]==group and x[1]==on and x[2]==pair and not x[3]);pairs.append([group,pair,a,z])
features=[]
for group in groups:
 ratios=[]
 for g,p,a,z in pairs:
  if g==group:ratios.append(cost[z-2][4]/cost[a-2][4]-1)
 features.append({'group':group,'n':len(ratios),'pairedMedianRatio':statistics.median(ratios),'meanRatio':statistics.mean(ratios),'stddevRatio':statistics.stdev(ratios)})
def gcValues(text):
 lines=[l.split() for l in text.splitlines() if l.strip()]
 if len(lines)<2:return {}
 return {k:float(v) for k,v in zip(lines[-2],lines[-1]) if v!='-'}
loadraw=[];flows=[]
for index,x in enumerate(load,1):
 a=[gcValues(v) for v in x['gcBefore'].values()];z=[gcValues(v) for v in x['gcAfter'].values()];used=sum(sum(v.get(k,0) for k in ['S0U','S1U','EU','OU']) for v in z)/1024;ygc=sum(v.get('YGC',0) for v in z)-sum(v.get('YGC',0) for v in a);fgc=sum(v.get('FGC',0) for v in z)-sum(v.get('FGC',0) for v in a)
 loadraw.append([x['sources'],x['receivers'],x['sources']+x['receivers'],x['maxConcurrentFiles'],x['seconds'],x['goodputBytesPerSecond']/2**20,x['cpuSecondsAllJVM'],x['peakRSSBytes']/2**20,max(s['threads'] for s in x['samples']),max(s['connections'] for s in x['samples']),max(s['handles'] for s in x['samples']),max(s['sqliteBytes'] for s in x['samples'])/2**20,x['jainNormalizedProgressMidSample'],x['completionRate'],all(h['match'] for h in x['hashes']),used,ygc,fgc,x.get('detailedSupplement',False),x.get('sseSubscribersPerReceiver',0),x.get('sseReaderChunkBytes')])
 for s in x['samples']:
  for j in s.get('jobSeries',[]):flows.append([index,s['seconds'],j['receiver'],j['id'],j['bytes']/2**20,j['bytesPerSecond'],j['activeMillis'],j['state']])
analysis={'benchmarkSummary':summary,'features':features,'baseLoadCount':len(base),'loadSupplementCount':len(load)-len(base),'measurementJar':bench['jarSha256'],'allBenchmarkHashes':True,'allLoadHashes':True,'securityChecks':json.loads((E/'security/checks.json').read_text()),'regression':json.loads((E/'regression/results.json').read_text())};(E/'analysis.json').write_text(json.dumps(analysis,ensure_ascii=False,indent=2))
(D/'workbook-data.json').write_text(json.dumps({'benchmarkRaw':raw,'costRaw':cost,'pairs':pairs,'loadRaw':loadraw,'flowRaw':flows,'algorithms':algs,'algorithmNames':names,'scenarios':scenarios,'groups':groups,'analysis':analysis},ensure_ascii=False),encoding='utf-8')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10});colors=['#3478C7','#9360C9','#11A38B']
def save(fig,name):
 fig.savefig(F/(name+'.png'),dpi=180,bbox_inches='tight');fig.savefig(F/(name+'.svg'),bbox_inches='tight');plt.close(fig)
for metric,title,ylabel,file in [('median','Thời gian median theo thuật toán (n=5)','Giây','01_Thoi_gian'),('goodputMiBps','Goodput trung bình theo thuật toán (n=5)','MiB/s','02_Goodput'),('cpuSeconds','CPU receiver gồm khởi động JVM','CPU giây','03_CPU'),('rssMiB','RSS receiver lớn nhất lấy mẫu','MiB','04_RAM')]:
 fig,ax=plt.subplots(figsize=(11,4));x=np.arange(7)
 for i,alg in enumerate(algs):ax.bar(x+(i-1)*.25,[v[metric] for v in summary if v['algorithm']==alg],.24,label=names[alg],color=colors[i])
 ax.set(xticks=x,xticklabels=scenarios,ylabel=ylabel,title=title);ax.legend();ax.grid(axis='y',alpha=.2);fig.text(.01,-.015,'HTTP loopback: nguồn mô phỏng Python, receiver Java; B07 là bốn tệp. Không phải LAN/mTLS.',fontsize=8);save(fig,file)
fig,ax=plt.subplots(figsize=(9,4));shares=[]
for alg in algs:
 x=[q for q in raw if q[0]=='B02' and q[1]==alg and not q[3]];shares.append(statistics.mean(q[12]/(q[12]+q[13]) for q in x))
ax.bar([names[a] for a in algs],shares,label='Nguồn A',color=colors[0]);ax.bar([names[a] for a in algs],[1-x for x in shares],bottom=shares,label='Nguồn B chậm',color=colors[1]);ax.set(ylabel='Tỷ lệ khối hợp lệ',title='Đóng góp nguồn ở B02');ax.legend();save(fig,'05_Dong_gop_nguon')
fig,ax=plt.subplots(figsize=(10,4));topos=[(1,1),(2,1),(3,1),(3,2),(5,5)]
for c in [1,2,3,4]:ax.plot([f'{s}S/{v}R' for s,v in topos],[next(x['goodputBytesPerSecond']/2**20 for x in base if x['sources']==s and x['receivers']==v and x['maxConcurrentFiles']==c) for s,v in topos],marker='o',label=f'{c} tệp đồng thời/R')
ax.set(ylabel='Goodput tổng MiB/s',title='Mở rộng bằng JVM thật trên một laptop (mỗi ô n=1)');ax.legend();ax.grid(alpha=.2);save(fig,'06_Mo_rong_JVM')
fig,ax=plt.subplots(figsize=(11,4));sel=[x for x in summary if x['scenario'] in ['B05','B06']];pos=np.arange(len(sel));ax.bar(pos-.17,[x['retry'] for x in sel],.34,label='Retry');ax.bar(pos+.17,[x['failover'] for x in sel],.34,label='Failover attempts');ax.set(xticks=pos,xticklabels=[x['scenario']+'/'+names[x['algorithm']] for x in sel],ylabel='Trung bình số lần',title='Retry và failover khi nguồn mô phỏng trả503');ax.legend();save(fig,'07_Retry_Failover')
fig,ax=plt.subplots(figsize=(10,4));ax.bar([x['group'] for x in features],[100*x['pairedMedianRatio'] for x in features],color=['#3478C7','#9360C9','#11A38B','#E69A35']);ax.axhline(0,color='black',linewidth=.8);ax.set(ylabel='Median chênh lệch từng cặp (%)',title='Chi phí tính năng: mỗi nhóm có cấu hình riêng');fig.text(.01,-.04,'HTTP/mTLS:8MiB; Dashboard/Animation:32MiB; Recording:CK06-FINAL lịch sử,activeMillis32MiB. Không so sánh chéo mức tuyệt đối.',fontsize=8);save(fig,'08_Chi_phi_tinh_nang')
print('Analyzed105benchmark,',len(load),'load,features',features)
