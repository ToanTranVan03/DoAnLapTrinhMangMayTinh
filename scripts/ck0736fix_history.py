from ck0736fix_common import *
import csv
old=R/'CUOI_KY/CK07_3_6_SYSTEM_VALIDATION';path=old/'02_MA_TRAN_KIEM_THU.csv'
rows=list(csv.DictReader(path.open(encoding='utf-8-sig')));failed=[r for r in rows if r['status']=='FAIL' and r['origin']=='NEW CK07.3.6'];assert len(failed)==18,len(failed)
mapping={
 'BUILD-maven-final.log':('unknown','Thiếu peer UDP, không có log listener gốc đủ kết luận','BUILD-FIX','../CK07_3_6_FIX/evidence/maven.log','NOT REPRODUCED; historical cause unknown'),
 'BUILD-maven-final-retest.log':('unknown','Thiếu peer UDP, không có log listener gốc đủ kết luận','BUILD-FIX','../CK07_3_6_FIX/evidence/maven.log','NOT REPRODUCED; historical cause unknown'),
 'PERF-FIXTURE-EXPIRED':('fixture','Timestamp2023 bị retention30 ngày xóa đúng','BENCH-FIX-1','../CK07_3_6_FIX/evidence/benchmark-raw.json','RESOLVED FIXTURE'),
 'data-tests.json-13':('harness','Validator media dùng trang app chịu CSP/thiếu user gesture','MP3-DECODE-FINAL','evidence/mp3-decoder-detail.json','RESOLVED HARNESS'),
 'data-tests.json-14':('harness','Validator media dùng trang app chịu CSP','data-retest.json-1','evidence/data-retest.json','RESOLVED HARNESS'),
 'data-retest.json-0':('harness','Browser user gesture thiếu trong validator','MP3-DECODE-FINAL','evidence/mp3-decoder-detail.json','RESOLVED HARNESS'),
 'data-tests.json-44':('fixture','PAUSED không tương đương RECOVERY; fixture nhiều worker hoàn tất trước điểm ngắt','fault-extra.json-0','evidence/fault-extra.json','RESOLVED FIXTURE; near-complete15/16'),
 'data-retest.json-6':('fixture','Nhiều worker hoàn tất32/32 trước ngắt, không tạo đúng precondition','fault-extra.json-0','evidence/fault-extra.json','RESOLVED FIXTURE; near-complete15/16'),
 'ui-controls-deep.json-0':('harness','window.scheduler là Web API, không phải select element','ui-controls-deep-retest.json-0','evidence/ui-controls-deep-retest.json','RESOLVED HARNESS'),
 'ui-controls-deep.json-3':('harness','Click lần hai khi autoDevices còn disabled','ui-controls-deep-retest.json-1','evidence/ui-controls-deep-retest.json','RESOLVED HARNESS'),
 'trust-lifecycle.json-1':('harness','GET discover sai method, API yêu cầu POST','trust-lifecycle-retest.json-0','evidence/trust-lifecycle-retest.json','RESOLVED HARNESS'),
 'unicode.json-2':('unknown','Exit1 của restart cũ không có đầy đủ supervisor log','UNICODE-FIX-1','../CK07_3_6_FIX/evidence/unicode.json','See new grouped results; historical cause unknown'),
 'desktop-tests.json-1':('harness','Sau publish form reset; cancel cần so với giá trị ngay trước cancel','desktop-final.json-1','evidence/desktop-final.json','RESOLVED HARNESS'),
 'stop-final-attempt':('unknown','Không nhận ActionEvent; trace cũ chưa đủ phân loại nguyên nhân','ROBOT-FIX-4','../CK07_3_6_FIX/evidence/robot.json','See new traced results; historical cause unknown')}
for offset in range(4):mapping['data-tests.json-'+str(40+offset)]=('harness','Test dùng trạng thái PAUSED làm điều kiện đầu thay vì crash/recovery','data-retest.json-'+str(2+offset),'evidence/data-retest.json','RESOLVED HARNESS')
out=[]
for r in failed:
 kind,cause,test,evidence,status=mapping[r['testId']];assert (old/evidence).exists()
 item=dict(originalTestId=r['testId'],group=r['unit'],originalFailure=r['actual'],cause=cause,classification=kind,retestId=test,retestResult=status,evidence=Path(os.path.relpath(old/evidence,E)).as_posix(),effectiveStatus=status,residualRisk='Historical cause unresolved' if kind=='unknown' else 'Retest scope limited to recorded scenario')
 out.append(item);r['retest']=test+' -> '+evidence;r['issue']='CK736-U02' if r['testId'].startswith('BUILD-') else 'CK736-U01' if r['testId']=='unicode.json-2' else 'CK736-U03' if r['testId']=='stop-final-attempt' else 'Harness/fixture; see CK07.3.6-FIX history table'
with (E/'06_DOI_CHIEU_18_FAIL_LICH_SU.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
with path.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
save('history-audit.json',dict(historicalFAILRows=18,resolvedHarnessOrFixture=sum(x['classification']!='unknown' for x in out),historicalUnknown=sum(x['classification']=='unknown' for x in out),statusesPreserved=True))
print('18 historical FAIL preserved, precise retest links added')
