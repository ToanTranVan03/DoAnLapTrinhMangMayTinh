"""Enrich CK07.2 workbook data after ck072_analyze.py; raw metrics retain null when unmeasured."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];D=R/'CUOI_KY/CK07_2';p=D/'workbook-data.json';d=json.loads(p.read_text(encoding='utf8'))
u=json.loads((D/'evidence/ui-cost/results.json').read_text())['rows']
for row in d['costRaw']:
 del row[8:]
 x=next((x for x in u if ('Dashboard' if x['feature']=='dashboard' else 'Animation')==row[0] and ('ON' if x['on'] else 'OFF')==row[1] and x['pair']==row[2] and x['warmup']==row[3]),None)
 row.extend([x.get('browserCPUSecondsSampled'),x.get('peakBrowserRSS',0)/2**20] if x else [None,None])
load=json.loads((D/'evidence/load/results.json').read_text())
for row,x in zip(d['loadRaw'],load):
 del row[21:];values=[j['activeMillis']/1000 for s in x['samples'][-1:] for j in s.get('jobSeries',[])];row.append(max(values) if values else None)
d['configuration']=json.loads((D/'evidence/workbook-configuration.json').read_text(encoding='utf8'))
for row in d['configuration']:
 if row[0]=='Jar đo':row[1]=d['analysis']['measurementJar']
p.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8');print('workbook data enriched')
