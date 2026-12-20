from ck0736fix_common import *
import csv,subprocess,sys,collections,zipfile
assert load('cleanup.json') and load('final-verification.json')
# Exact final build assertion count; multiple clean runs are not added together.
log=(V/'maven.log').read_text(encoding='utf8',errors='replace').split('[INFO] Scanning for projects...')[-1]
assert 'BUILD SUCCESS' in log
parts=re.split(r'--- exec:3\.1\.0:exec \(([^)]+)\)[^\n]*',log);n=0;groups=[]
for i in range(1,len(parts),2):
 name,body=parts[i:i+2];numbers=re.findall(r'(\d+) assertions',body);count=int(numbers[-1]) if numbers else len(re.findall(r'^PASS T\d+',body,re.M))
 if count:n+=count;groups.append({'testClassGroup':name,'assertions':count})
assert n==663,n;save('java-counts.json',{'assertions':n,'groups':groups,'diskChecks':10,'engineAssertions':8})
# Keep old matrix history and append a clearly separate FIX origin, idempotently.
old=R/'CUOI_KY/CK07_3_6_SYSTEM_VALIDATION';p=old/'02_MA_TRAN_KIEM_THU.csv';rows=list(csv.DictReader(p.open(encoding='utf-8-sig')));fields=list(rows[0]);rows=[r for r in rows if r['origin']!='NEW CK07.3.6-FIX']
def add(id,unit,status,actual,file,count=1,retest=''):
 r={f:'' for f in fields};r.update(testId=id,group='CK07.3.6-FIX',unit=unit,status=status,initial='New isolated sandbox, fixed Java runtime except mandatory Unicode paths',data='Synthetic data; loopback',steps='See reproducible scripts/ck0736fix_*.py and exact receipt',expected='Integrity and supported lifecycle behavior preserved',actual=json.dumps(actual,ensure_ascii=False),evidence='../CK07_3_6_FIX/evidence/'+file,retest=retest,artifact=load('final-verification.json')['jar'],origin='NEW CK07.3.6-FIX',count=str(count));rows.append(r)
add('BUILD-FIX','assertion group','PASS',{'assertions':663,'storageAssertions':10},'maven.log',663)
add('ENGINE-FIX','JavaScript assertion group','PASS',{'assertions':8},'engine-after.log',8)
for file,prefix,unit in [('unicode.json','UNICODE-FIX','lifecycle path cycle'),('udp.json','UDP-FIX','discovery trial'),('udp-api.json','UDP-API-FIX','API discovery scenario'),('robot.json','ROBOT-FIX','native node cycle')]:
 for i,r in enumerate(load(file)):add(prefix+'-'+str(i),unit,r['status'],r,file)
for i,r in enumerate(load('benchmark-raw.json')):add('BENCH-FIX-'+str(i),'warmup transfer' if r['warmup'] else 'benchmark transfer','PASS',r,'benchmark-raw.json')
add('SOAK-FIX','continuous soak','PASS',load('web-stable-final/receipt.json'),'web-stable-final/receipt.json')
add('GDI-FIX','resource measurement','PASS',load('gdi-summary.json'),'gdi-summary.json')
for oldrow in rows:
 if oldrow['testId']=='GDI':oldrow['retest']='GDI-FIX -> ../CK07_3_6_FIX/evidence/gdi-summary.json; measured scope only, not a no-leak guarantee'
add('ROBOT-FIX-INITIAL','desktop environment attempt','FAIL',load('robot-attempt1/robot.json'),'robot-attempt1/robot.log',retest='ROBOT-FIX-0…29')
add('PROFILE-FIX-INITIAL','profiling harness attempt','FAIL',load('profile-harness-initial.json'),'profile-harness-initial.json',retest='ENGINE-FIX; canvas-profile.json')
for id,unit,why,status in [('F6-FIX','physical acceptance','NetBeans F6 GUI not operated','NOT RUN'),('LAN-FIX','physical acceptance','No multiple physical laptops','NOT RUN'),('DPI-FIX','physical acceptance','No Windows scaling other than100%','NOT RUN'),('ASSOCIATION-FIX','desktop acceptance','No isolated personal desktop for default browser/Explorer association checks','BLOCKED')]:add(id,unit,status,why,'report-summary.json')
with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
add('RELOAD-FIX','targeted browser reload group','PASS',load('reload-probe.json'),'reload-probe.json',20)
add('SOAK-CONSOLE-FIX','unclassified browser console event','BLOCKED',{'count':1,'reason':'Historical soak counter did not preserve stack; 20 new targeted reloads had zero errors; root cause unresolved'},'web-stable-final/receipt.json')
summary=load('report-summary.json');free=shutil.disk_usage(R).free/2**30;root=E.relative_to(R).as_posix()
section=f'''## CK07.3.6-FIX — 20/12/2026 — {summary['readiness']}

Đã chạy lại clean Maven offline663 assertions, storage10 và thêm8 assertions JavaScript. Sửa tối thiểu engine.js: tránh hai lần vẽ canvas trong một tick; browser thực360→180 draw/180 tick, giữ20000 Replay frame. JAR chỉ khác engine.js; Gateway CK736-S01 và các regression giữ nguyên byte. Hồi quy web352 viewport, chọn phiên20, Lab12/67, Guided20 và Replay32 MiB/HTTP502 có receipt mới.

Unicode100 vòng phân nhóm: {summary['unicode']}; UDP100: {summary['udp']}, có thêm API auto-scan/restart; Robot: {summary['robot']}. Không tự đóng nguyên nhân ba lỗi lịch sử chưa được chứng minh.18 FAIL gốc giữ nguyên trạng thái và bổ sung retest cụ thể. GDI/USER đo hữu hạn; chưa khẳng định không leak dài hạn.

Benchmark main128 MiB20 cặp mỗi phiên bản: trung vị phần trăm wall theo cặp trước{summary['pairedPercent']['before']['median']:.2f}%, sau{summary['pairedPercent']['after']['median']:.2f}%; có warm-up và đảo ON/OFF, giữ mẫu bất lợi. Không so trực tiếp với17,6%64 MiB cũ. Soak source cuối{summary['soakSeconds']:.3f}s, không cộng các lượt cũ. Runtime cố định và loopback cho ordinary tests, ngoại lệ Unicode có kiểm soát; không sửa Firewall, không bấm Allow hoặc cấp Public.

Ổ D trước {summary['freeBefore']/2**30:.3f} GiB, sau dọn{free:.3f} GiB. Sandbox của lượt đã dọn theo receipt, giữ JAR/bộ thử. Không commit/push, không ZIP/Portable phát hành, Office hoặc video; không chuyển CK07.3.7. [Nhật ký]({root}/01_TONG_KET_FIX.md), [giới hạn]({root}/09_LOI_VA_GIOI_HAN_CON_LAI.md), [chạy thử]({root}/10_DANH_GIA_SAN_SANG_PORTABLE.md).
'''
section+='\nSoak: 1 console/exception event ch?a ph?n lo?i do thi?u stack g?c; 20/20 reload b? sung PASS, kh?ng c? l?i m?i. Ch?a ch?ng minh nguy?n nh?n s? ki?n c?.\n'
p=R/'PROJECT_STATUS.md';text=p.read_text(encoding='utf-8-sig');start=text.index('## CK07.3.6-FIX');match=re.search(r'\n## ',text[start+3:]);end=start+3+match.start() if match else len(text);p.write_text(text[:start]+section+text[end:],encoding='utf8')
progress='# CK07.3.6-FIX — Nhật ký hoàn tất\n\n'+section.replace(']('+root+'/','](../../'+root+'/')+f'''\n## Minh chứng và thay đổi

- [Source đổi](../../{root}/08_DANH_SACH_FILE_DA_SUA.md), [ma trận giữ lịch sử](../../CUOI_KY/CK07_3_6_SYSTEM_VALIDATION/02_MA_TRAN_KIEM_THU.csv), [18 FAIL](../../{root}/06_DOI_CHIEU_18_FAIL_LICH_SU.csv).
- Source Java/Launcher/bootstrap không đổi trong FIX; engine.js thay hai phương thức. Backup tối thiểu trước sửa, không sao lưu toàn dự án.
- Kiểm thử tự động CLI, actual browser và native Swing được ghi riêng. Chưa nghiệm thu F6 GUI, LAN vật lý, DPI Windows khác100%, default association. Protocol Lab là giáo dục, không packet capture.
- Hạn chế/rủi ro, lỗi harness đã sửa và nguyên nhân lịch sử chưa rõ ở tài liệu09. Không cộng các đơn vị assertions, chu kỳ và tổ hợp.
- Không áp dụng Office, video, release hoặc công khai Git. Bước tiếp: người dùng duyệt mức sẵn sàng có điều kiện; chưa tự chuyển giai đoạn.
'''
(R/'docs/progress/PROMPT_CK07_3_6_FIX.md').write_text(progress,encoding='utf8')
assert not c.git('diff','--cached','--name-only'),'Unexpected staged files; do not mutate'
subprocess.run(['git','diff','--check'],cwd=R,check=True)
broken=[]
for p in list(E.glob('*.md'))+[R/'docs/progress/PROMPT_CK07_3_6_FIX.md']:
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
  if '://' not in target and not target.startswith('#') and not (p.parent/target.split('#')[0]).exists():broken.append({'file':str(p),'target':target})
save('dossier-verification.json',{'brokenLinks':broken,'gitDiffCheck':'PASS','staged':False,'historicalFAILCount':sum(r['origin']=='NEW CK07.3.6' and r['status']=='FAIL' for r in rows),'sourceProtected':True})
assert not broken,broken
checkpoint('finished','PASS',readiness=summary['readiness']);print('Technical records verified; no Git mutation')
