"""Produce one technical CK0736 dossier from receipts, never invent unrun results."""
import ck0736_run as c
import json,csv,re,collections,statistics,math,shutil,xml.etree.ElementTree as ET
from pathlib import Path
E,V=c.E,c.V

def load(name,default=None):
 p=V/name
 return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else default

def link(name):return '[minh chứng](evidence/'+name+')'
def put(name,text):(E/name).write_text(text.strip()+'\n',encoding='utf8')
def table(head,rows):return '| '+' | '.join(head)+' |\n| '+ ' | '.join('---' for _ in head)+' |\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in row)+' |' for row in rows)
def compact(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))[:550]
def stats(a):
 a=sorted(a);return {'n':len(a),'median':statistics.median(a),'p95':a[math.ceil(.95*len(a))-1],'sd':statistics.stdev(a) if len(a)>1 else 0,'min':min(a),'max':max(a)}

def main():
 soak=load('web-stable-final/receipt.json');perf=load('paired-performance.json');frozen=load('final-source-frozen.json')
 assert soak and soak['seconds']>=1800,'Final soak incomplete'
 assert perf and load('paired-performance-summary.json'),'Performance incomplete'
 baseline=load('baseline.json');jar=frozen['jar'];old=load('build.json')['jar'];rows=[]
 def add(id,group,unit,status,expected,actual,evidence,version=jar,retest='',steps='Run documented harness',count=1):
  rows.append(dict(testId=id,group=group,unit=unit,status=status,initial='Isolated sandbox; local loopback, Java 21',data='Synthetic fixtures only',steps=steps,expected=expected,actual=compact(actual),evidence='evidence/'+evidence,issue='',retest=retest,artifact=version,origin='NEW CK07.3.6',count=count))
 # Source requirement inventory is traceability, not a fabricated test count.
 plan=E/'02_MA_TRAN_KIEM_THU.csv';trace=E/'00_DOI_CHIEU_YEU_CAU.csv'
 if not trace.exists():
  with plan.open(encoding='utf-8-sig') as f:original=list(csv.DictReader(f))
  with trace.open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['group','objective','note']);w.writeheader()
   for x in original:w.writerow({'group':x['group'],'objective':x['objective'],'note':'Requirement/policy inventory; no claim of standalone PASS. See actual-case matrix and scope notes.'})
 # Main-based test counters, not Surefire Tests run:0.
 text=(V/'maven-final-diagnostic.log').read_text(encoding='utf8',errors='replace');assert 'BUILD SUCCESS' in text
 blocks=re.split(r'--- exec:3\.1\.0:exec \(([^)]+)\)[^\n]*',text);total=0
 for i in range(1,len(blocks),2):
  name,body=blocks[i:i+2];numbers=re.findall(r'(\d+) assertions',body);n=int(numbers[-1]) if numbers else len(re.findall(r'^PASS T\d+',body,re.M))
  if n:total+=n;add('JAVA-'+name,'Java','assertion group','PASS','All assertions pass',{'assertions':n},'maven-final-diagnostic.log',count=n)
 assert total==663,total
 add('DISK-INJECTION','Storage','storage assertions','PASS','No false completion; verified chunks retained and resume hash valid',{'checks':10},'storage-final.log',count=10)
 for n in ['maven-final.log','maven-final-retest.log']:add('BUILD-'+n,'Build history','build attempt','FAIL','Clean build',{'failure':'SecurityLifecycleTest UDP result missing peer'},n,retest='maven-final-diagnostic.log')
 add('BUILD-FINAL','Build','build attempt','PASS','Offline Java21 build, complete tests and resources','BUILD SUCCESS','maven-final-diagnostic.log')
 add('PERF-FIXTURE-EXPIRED','Performance harness history','benchmark attempt','FAIL','Replay fixture survives configured retention','Fixture timestamp in 2023 was legitimately pruned by 30-day retention','performance-fixture-expiry.json',retest='paired-performance.json')
 for phase in ['web-functional-final']:
  for i,r in enumerate(load(phase+'/matrix.json',[])):add('VIEW-'+str(i),'Web layout','viewport combination','PASS' if r[5] else 'FAIL','No global overflow and usable navigation',r,phase+'/matrix.json')
 for i,r in enumerate(load('native-zoom-matrix.json',[])):add('ZOOM-'+str(i),'Web layout','native Chrome zoom combination',r['status'],'Correct requested DPR, root overflow<=1px and valid page',r,'native-zoom-matrix.json',version=old)
 for i,r in enumerate(load('web-fast-final/fast.json',[])):add('FAST-'+str(i),'Session selection','independent selection trial','PASS' if r[1]==r[2]==r[3] else 'FAIL','Selected id equals backend and Live',r,'web-fast-final/fast.json')
 for file,kind in [('data-tests.json','transfer or recovery'),('data-retest.json','retest transfer or recovery'),('fault-extra.json','fault scenario'),('ui-controls-deep.json','UI scenario'),('ui-controls-deep-retest.json','UI retest'),('trust-lifecycle.json','trusted access scenario'),('trust-lifecycle-retest.json','trusted access retest'),('unicode.json','Unicode path'),('desktop-tests.json','desktop control'),('desktop-retest.json','desktop retest'),('desktop-final.json','desktop final'),('defensive-final.json','defensive API'),('entrypoints.json','batch entrypoint')]:
  for i,r in enumerate(load(file,[])):add(file+'-'+str(i),kind,r.get('unit',kind),r['status'],'Expected effect and integrity, no simulated result',r,file,version=old if file in ['data-tests.json','data-retest.json','fault-extra.json','unicode.json','desktop-tests.json','desktop-retest.json','entrypoints.json'] else jar,retest='See 11_LOI_DA_SUA_VA_CON_TON_TAI.md')
 for file in ['unicode-focus.json','unicode-sameport.json','udp-repeat.json']:
  for i,r in enumerate(load(file,[])):add(file+'-'+str(i),'Focused investigation','repeat cycle',r['status'],'Exact start/stop or original TLS/UDP class completes',r,file,version=old if file.startswith('unicode') else jar)
 for file in ['LauncherVisualTest.log','LauncherRobotTest.log','LauncherFaultTest.log']:
  t=(V/file).read_text(encoding='utf8',errors='replace');n=int(re.findall(r'TOTAL (\d+)',t)[-1]);add(file,'Launcher','Swing/native assertions','PASS','Actual Swing interaction/observed services',{'assertions':n},file,version=old,count=n)
 for name,file,n,status in [('lifecycle-final','final-LauncherLifecycleTest.log',20,'PASS'),('stop-final-attempt','final-LauncherStopRaceTest.log',4,'FAIL'),('stop-diagnostic','robot-diagnostic-run.log',10,'PASS')]:add(name,'Launcher','lifecycle/node cycles',status,'All requested cycles complete',{'completedCycles':n},file,retest='robot-diagnostic-run.log' if status=='FAIL' else '',count=n)
 for i,r in enumerate(load('web-audit/step-probe.json',[])):add('LAB-'+str(i),'Protocol Lab','protocol step','PASS','Correct label, step, text and changed diagram',r[:2],'web-audit/step-probe.json',version=old)
 for name in ['web-deep','web-audit','web-tour','web-geometry','web-boundary-final','web-dense-final']:
  for r in load(name+'/receipt.json',{}).get('checks',[]):add(name+'-'+r['id'],name,'browser scenario',r['status'],r['name'],'Assertion succeeded',name+'/receipt.json',version=jar if name.endswith('final') else old)
 d=load('mp3-decoder-detail.json');value=d['result']['result']['value'];assert value['playback']['time']>0 and len(set(d['hashes']))==1
 add('MP3-DECODE-FINAL','Media','decoder/playback','PASS','A/B/R hash equal and received MP3 decodes and plays',value,'mp3-decoder-detail.json',version=old)
 add('SOAK-FINAL','Stability','continuous soak','PASS','>=1800 seconds, hashes and monitoring',soak,'web-stable-final/receipt.json')
 for i,r in enumerate(perf):add('PERF-'+str(i),'Performance','warmup transfer' if r['warmup'] else 'paired benchmark transfer','PASS','Independent SHA-256 matches fixed input',r,'paired-performance.json')
 for id,note in [('F6-GUI','Apache NetBeans F6 not operated'),('PHYSICAL-LAN','No multi-laptop physical LAN'),('WINDOWS-DPI','No physical Windows scaling other than host100%; JVM simulations separate'),('EXTERNAL-ASSOCIATION','Default browser/Explorer association not independently observed'),('GDI','Windows GDI/USER object counts not collected')]:add(id,'Remaining scope','acceptance item','NOT RUN',note,'Not claimed', 'source-audit.json')
 with plan.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 counts={}
 for row in rows:counts.setdefault(row['unit'],collections.Counter())[row['status']]+=1
 unitTable=table(['Đơn vị đếm','PASS','FAIL lịch sử','BLOCKED','NOT RUN'],[[unit,*[state.get(k,0) for k in ['PASS','FAIL','BLOCKED','NOT RUN']]] for unit,state in counts.items()])
 c.save('matrix-summary.json',{'countsByUnit':counts,'javaAssertionsLastFullRun':total,'note':'Do not sum different units. FAIL attempts retained; see retest links. Count field is not an extra test case.'})
 samples=[json.loads(x) for x in (V/'web-stable-final/samples.jsonl').read_text().splitlines()]
 metrics={'samples':len(samples),'seconds':soak['seconds'],'rssMinMiB':min(x['rss'] for x in samples)/2**20,'rssMaxMiB':max(x['rss'] for x in samples)/2**20,'jsHeapMaxMiB':max(x.get('JSHeapUsedSize',0) for x in samples)/2**20,'listenersRange':[min(x.get('JSEventListeners',0) for x in samples),max(x.get('JSEventListeners',0) for x in samples)],'freeMinGiB':min(x['free'] for x in samples)/2**30,'SSEPeak':soak['peak'],'consoleErrors':soak['errors']}
 c.save('stability-summary.json',metrics)
 performance=[]
 for kind in sorted({r['comparison'] for r in perf}):
  for on in [False,True]:
   rs=[r for r in perf if r['comparison']==kind and r['on']==on and not r['warmup']];a=stats([r['seconds'] for r in rs]);b=stats([r['backendActiveMillis']/1000 for r in rs]);performance.append([kind,'ON' if on else 'OFF',len(rs),round(a['median'],4),round(a['p95'],4),round(b['median'],4),round(b['p95'],4),sum(r['droppedDelta'] for r in rs)])
 perfTable=table(['Điều kiện','Bật/tắt','n','Wall median(s)','Wall p95(s)','Backend median(s)','Backend p95(s)','Sự kiện mất Δ'],performance)
 resources=[]
 for kind in ['recording','replay','replay-open']:
  for on in [False,True]:
   rs=[r for r in perf if r['comparison']==kind and r['on']==on and not r['warmup']]
   resources.append([kind,'ON' if on else 'OFF',round(statistics.median(r['cpuSeconds'] for r in rs),3),round(statistics.median(r['peakNodeRSS'] for r in rs)/2**20,2),round(statistics.median(r['browserHeapAfter'] for r in rs)/2**20,2),round(statistics.median(r['rendererTaskSeconds'] for r in rs),3)])
 resourceTable=table(['Điều kiện','Bật/tắt','Node CPU median(s)','Peak RSS median(MiB)','JS heap sau median(MiB)','Renderer task median(s)'],resources)
 c.save('report-summary.json',{'java':663,'diskChecks':10,'viewportCombinations':352,'nativeChromeZoomCombinations':2112,'soak':metrics,'freeBeforeGiB':baseline['free']/2**30,'freeNowGiB':shutil.disk_usage(c.R).free/2**30,'readyForCK0737':False,'reason':'Intermittent Unicode startup and UDP failure remain unclassified; native input trace retained'})
 put('01_TONG_KET_KIEM_THU.md',f'''# CK07.3.6 – Tổng kết kỹ thuật ngày 20/12/2026

Project gốc, branch feature/final-project. Kiểm thử trên một laptop Windows; các JVM độc lập qua loopback. Không phải nghiệm thu LAN vật lý/F6 GUI. Thiết kế web và Launcher giữ nguyên.

Bản cuối: `{jar}`. [Ma trận](02_MA_TRAN_KIEM_THU.csv); [truy vết yêu cầu](00_DOI_CHIEU_YEU_CAU.csv). Ma trận không cộng assertions, tình huống, vòng lặp và tổ hợp thành một tổng.

| Nhóm | Kết quả |
|---|---|
| Java | 663 assertions trong lượt clean Maven cuối; có 2 lượt FAIL UDP trước đó |
| Fault injection ổ đĩa | 10/10, không làm đầy ổ D |
| Web | 352 viewport combinations; 2112 native Chrome zoom combinations |
| UI sâu | 10 kịch bản; lỗi harness đã có retest riêng |
| Launcher | 36 Swing, 99 native assertions; lifecycle20; trace một click không nhận ActionEvent được giữ |
| Unicode | 9/10 lượt đường dẫn đạt đầy đủ; một restart thất bại; 120 vòng tập trung sau đạt, chưa coi đã sửa |
| Truyền | Định dạng thật, biên 0 byte đến 1 GiB, 3 thuật toán; hash độc lập A/B/R |
| Protocol Lab/Guided | 12 bài/67 bước, 20 chương; nội dung giáo dục riêng Live |
| Replay | Response 8 MiB ±1, 32 MiB/20000 frame; vượt64 MiB bị từ chối đúng chính sách |
| Soak bản cuối | {soak['seconds']:.3f} giây, {len(samples)} mẫu; {soak['errors']} lỗi console |

**Chưa đề xuất chuyển CK07.3.7 vô điều kiện.** [Các triệu chứng chưa phân loại](11_LOI_DA_SUA_VA_CON_TON_TAI.md) vẫn cần giữ mở. Không có bằng chứng mất/hỏng dữ liệu trong các lượt đã đạt; không suy ra hệ thống không thể có lỗi.

Đã sửa lỗi gateway tự gán fetch-site thành same-origin và rewrite Origin trước khi kiểm tra GET. Có test FAIL trước sửa và10 assertions mới sau sửa. Không thay TLS/mTLS/J-PAKE, thuật toán hoặc checkpoint.

Benchmark: [kết quả và phạm vi](10_KIEM_THU_HIEU_NANG_ON_DINH.md). Không suy diễn Adaptive luôn nhanh nhất hoặc zero overhead. Soak trước sửa {load('web-stable/receipt.json')['seconds']:.3f}s được giữ riêng, không cộng với soak cuối.

[Ảnh tổng hợp](images/overview.png), [ảnh gốc](images/INDEX.html), [hướng dẫn chạy thử](14_HUONG_DAN_CHAY_THU.md), [checklist CK07.4](13_CHECKLIST_NGHIEM_THU_CK07_4.md).

[Launcher Windows thật, cổng32531–32533](images/launcher/native-ABR.png). Ảnh này chụp trong lượt native đầu CK07.3.6; Launcher không đổi sau sửa gateway. Ảnh launcher-current-final.png sau đó chỉ160×28 màu đen, không đạt kiểm tra trực quan nên không dùng chứng minh giao diện; HTTP readiness của lượt đó là bằng chứng độc lập. Bảng dưới đếm các bản ghi theo đơn vị; FAIL của lần thử cũ được giữ nguyên, không đồng nghĩa mọi trường hợp đó còn lỗi sản phẩm. Nhóm Java có19 bản ghi tương ứng663 assertions; storage có1 nhóm10 assertions; lifecycle có3 bản ghi cho các lượt20,4 và10 chu kỳ. Không cộng các cột thành một số tổng kiểm thử.

{unitTable}

Không commit/push, ZIP/Portable, video hay chỉnh hồ sơ học phần. Chi tiết tệp tại [12](12_DANH_SACH_FILE_DA_SUA.md).
''')
 put('03_KIEM_THU_LAUNCHER.md','''# Launcher và runtime

Thiết kế CK07.3.5-FINAL.2 không thay đổi. Bộ thử dùng32231–32233; suite controls dùng32531–32533. UI dựa vào owner lock, UUID generation và HTTP readiness thật; LAB_A tách bộ đếm.

36 Swing assertions và99 chuột/phím mới đã đạt trước sửa gateway. Launcher/RUN không đổi; sau sửa đã kiểm tra lại lifecycle20 và các vòng start/stop. Một click không nhận ActionEvent ở cycle4 trong lượt native được lưu; lượt diagnostic10 vòng sau đạt nhưng không xác định được nguyên nhân lịch sử.

- [Visual](evidence/LauncherVisualTest.log), [Robot](evidence/LauncherRobotTest.log), [13 fault assertions](evidence/LauncherFaultTest.log).
- [Lifecycle cuối](evidence/final-LauncherLifecycleTest.log), [lượt native không đạt](evidence/final-LauncherStopRaceTest.log), [trace diagnostic](evidence/robot-diagnostic-run.log).
- [Unicode10 đường dẫn](evidence/unicode.json), [20 vòng](evidence/unicode-focus.json), [100 vòng cùng cổng](evidence/unicode-sameport.json).
- [BAT thực trong tên có dấu &](evidence/entrypoints.json), [junction sentinel](evidence/pathguards.json).

Runtime là tệp vật lý hardlink tới runtime sạch sẵn có, không phải runtime symlink và không nhân bản nội dung. Java không có trong PATH của bài Unicode. Bootstrap dùng junction ASCII có xác minh owner/đích; đã gỡ đúng alias do bài tạo. Có9 đường dẫn đạt toàn bộ check/start/read-write/TLS/pairing/stop/restart; đường Đồ án lập trình mạng có một lần start trả1. Không gọi đây là10/10. Log supervisor của lần ấy không được giữ đầy đủ trước cleanup; đây là giới hạn bằng chứng. Không quy kết nguyên nhân java.dll cho lần không có log.

JVM DPI30 tổ hợp là mô phỏng. Desktop thật quan sát trên1920x1080/100%. Default browser/Explorer association còn chưa quan sát độc lập. Không sửa registry/Firewall/locale/8.3.
''')
 put('04_KIEM_THU_11_CHUC_NANG.md','''# 11 chức năng web

| Trang | Minh chứng thực thi |
|---|---|
| Tổng quan | SSE, chọn phiên, trạng thái WAITING/RECOVERY/COMPLETED khớp backend, đóng góp nguồn |
| Truyền tệp | Catalog/filter/multi-select, download và Save As prompt thật; SHA-256 |
| Hàng đợi | Concurrency, pause/resume/bulk/configure qua UI; lô1/2/5/10/20/50 tệp |
| Lịch sử | Name/state filters, chi tiết dialog, CSV/JSON download thật; SQLite |
| Chia sẻ | Native FileDialog chọn/hủy, nhập tay, công bố, lọc và bật/tắt chia sẻ; giữ nguyên byte gốc |
| Thiết bị | UDP scan, đổi tên, filter/query và bật/tắt auto, API kiểm tra lại |
| Nguồn | Find -> editor -> Save, trùng/không hợp lệ được kiểm tra trong core |
| Hiệu năng | Chart từ API; import benchmark có nhãn dữ liệu nhập, đổi metric/scenario có tác dụng |
| Nhật ký | Filter, freeze/resume, auto newest ở phía trên, giữ vị trí khi đọc cũ; Clipboard API thật |
| Mô phỏng mạng | Live/Lab/Replay/Guided; trạng thái thực tách kiến thức |
| Cài đặt | Submit -> API -> reload giữ cấu hình; nút theme/sidebar |

[UI sâu](evidence/ui-controls-deep.json), [retest](evidence/ui-controls-deep-retest.json), [picker/clipboard cuối](evidence/desktop-final.json), [web final](evidence/web-functional-final/receipt.json), [inventory](evidence/web-control-inventory.json).

Inventory1256 là số occurrence qua11 snapshot, có điều khiển toàn cục lặp lại, không phải1256 hành động PASS. Một component có mặt không được coi là đã kiểm thử chức năng. Ma trận layout/zoom kiểm tra giới hạn hiển thị, không thay cho toàn bộ hành động nghiệp vụ.

Chrome zoom2112 tổ hợp dùng Ctrl0/Ctrl+/Ctrl− thật, kiểm tra devicePixelRatio,6 kích thước cửa sổ x8 zoom x2 theme x2 sidebar x11 trang. Có một lần guard từ chối gửi phím khi không còn focus đúng cửa sổ;616 tổ hợp hợp lệ được giữ và tiếp tục phần còn lại. Kích thước cửa sổ không đồng nghĩa6 màn hình vật lý. Không thay Windows DPI.
''')
 put('05_KIEM_THU_TRUYEN_DA_NGUON.md','''# Truyền tệp và thuật toán

[Receipt từng tệp/biên/thuật toán](evidence/data-tests.json). TXT/CSV/JSON/PDF/DOCX/XLSX/PPTX/JPG/PNG/GIF/WAV/ZIP/BIN/không phần mở rộng được tạo đúng định dạng; MP3 tổng hợp bằng LAME và MP4 dùng fixture đã có, không tạo video mới. Office chỉ là fixture sandbox, không phải báo cáo.

Biên:0/1 byte,1 KiB,100 KiB,1 MiB−1,1 MiB,1 MiB+1,2 MiB,5/16/32/64/128/256/512 MiB và1 GiB. Chunk source=1048576 byte. Tệp0 byte được chấp nhận theo Manifest; không ép hai nguồn đóng góp khi chỉ có0/1 chunk.

Ba thuật toán có lượt A-only/B-only/A+B mới. [TransferOptimizationTest và AdaptiveSchedulingTest trong clean build](evidence/maven-final-diagnostic.log) còn kiểm tra rarity thật, holder eligibility, EWMA/capacity và nguồn chậm. Đây không phải chứng minh thuật toán nào luôn nhanh hơn.

Mọi tệp đã đạt đều đối chiếu hash nguồn/đích; tệp lớn có hai nguồn đóng góp. Không ép50/50. [MP4 và recovery retest](evidence/data-retest.json); [MP3 decode/play và A/B/R hashes](evidence/mp3-decoder-detail.json). MP3 phát muted/headless, không tuyên bố đã nghe loa vật lý. Lỗi validator trước đó do CSP trang ứng dụng và thiếu user gesture của trình thử; giải mã ở trang thử riêng, không nới CSP.

Truyền cùng JAR cuối qua Launcher được kiểm tra thêm trong [soak và hash độc lập](evidence/web-stable-final/independent-hashes.json). Các lượt biên trước sửa metadata được kế thừa vì DownloadJob/Manifest/Wire/scheduler không đổi; không gán chúng là lượt chạy lại sau sửa.
''')
 put('06_KIEM_THU_FAILOVER_RECOVERY.md','''# Failover, checkpoint và recovery

[Luồng thật qua web cuối](evidence/web-functional-final/transfer.json), [ảnh trạng thái đối chiếu API](evidence/web-functional-final/visible-21.json), [soak restart](evidence/web-stable-final/restart-recovery.json).

[Recovery nhiều mốc](evidence/data-retest.json):4/32,8/32,16/32,24/32 khối giữ sau restart và hash cuối đúng. Lượt cố chặn ở30/32 với4 workers đã tới32/32 trước khi dừng, nên fixture không tạo đúng điều kiện chứ không chứng minh lỗi recovery. Bài riêng1 worker quan sát15/16 -> recovery15/16 ->16/16, hash đúng.

[Fault bổ sung](evidence/fault-extra.json): B dừng/A tiếp tục, cả hai dừng/WAITING, A trở lại, B trở lại, kill đúng Receiver sandbox, mở lại giữ10 khối và hoàn thành16, hash A/B/R bằng nhau. Không coi dữ liệu đọc đĩa là byte mới từ mạng.

[Storage fault10](evidence/storage-final.log) và IntegrationTest/TransferOptimizationTest trong clean build kiểm tra khối hỏng, checkpoint/statistics sai, nguồn đổi/xóa, ENOSPC giả lập, nguồn không đáng tin và dữ liệu đích được bảo vệ. Không làm đầy D thật. Chưa thực hiện rút điện/lỗi ổ đĩa vật lý.
''')
 put('07_KIEM_THU_PROTOCOL_LAB_GUIDED_DEMO.md','''# Protocol Lab và Guided Demo

[67 step probes](evidence/web-audit/step-probe.json), [geometry](evidence/web-geometry/receipt.json), [chạy tự động20 chương](evidence/web-tour/receipt.json), [controls](evidence/web-audit/receipt.json).

12 bài được kiểm tra label, mô tả, hướng/chuyển động và trình tự; TCP chỉ có SYN/SYN-ACK/ACK là thông điệp, ESTABLISHED là trạng thái. TLS/mTLS/J-PAKE được minh họa theo source; không coi mô phỏng là packet capture. Kiểm tra pause/resume, prev/next, seek, tốc độ không reset thời gian, fullscreen và rời trang dừng RAF.

20 chương có chọn từng chương và chạy tự động. Chương19 chọn bản ghi thực khi có, thông báo khi thiếu; không đóng vai fixture tổng hợp là phiên thực. Guided không dừng node thật. Các tệp engine/lessons/guided/network không đổi sau sửa gateway; kết quả CK0736 trước sửa được giữ với phạm vi đó. Chưa nghiệm thu Wireshark/LAN vật lý. Không quay/xuất video.
''')
 put('08_KIEM_THU_RECORDING_REPLAY.md','''# Recording/Replay

[Boundary cuối](evidence/web-boundary-final/boundary.json):1/4 MiB,8 MiB−1/đúng/+1,12/16/32 MiB và64 MiB. [Dense cuối](evidence/web-dense-final/receipt.json) xác minh20000 frame/32 MiB event budget. JSON response và event budget là hai đại lượng khác nhau;64 MiB bị413 theo chính sách, không gọi là lỗi502.

Các boundary/dense dùng fixture SQLite tổng hợp, không phải phiên LAN thực. [Phiên thật](evidence/web-functional-final/transfer.json), [tour](evidence/web-tour/receipt.json), [recording cuối soak](evidence/web-stable-final/recording-final.json) được giữ riêng. Phân trang/streaming, seek/play/pause/speed/reset, frame cuối và hash, read-only được kiểm tra. Replay không gửi lại download.

Gateway giữ streaming reader cho GET Replay cũ và giới hạn phản hồi; sửa metadata không nới giới hạn hay CSP. Soak không tắt Recording để tránh lỗi: theo dõi limit/interrupt và mở lượt ghi tiếp khi phù hợp; có recording-transitions nếu xảy ra. Giới hạn vẫn32 MiB/20000 frame/24 sessions; các khoảng trống được giữ trong báo cáo, không ép thành dữ liệu đầy đủ.
''')
 put('09_KIEM_THU_BAO_MAT_VA_DU_LIEU.md','''# Kiểm tra phòng vệ và dữ liệu

Lỗi xác nhận: LocalAdminGateway luôn gán Sec-Fetch-Site=same-origin; backend không còn nhận metadata ban đầu để chặn picker cross-site. GET Origin cũng có thể bị rewrite trước kiểm tra. **Vẫn cần token quản trị và truy cập loopback**; không suy diễn đã khai thác từ LAN.

[Test FAIL trước sửa](evidence/metadata-before.log); [10 assertions cuối](evidence/maven-final-diagnostic.log); [API phòng vệ cuối](evidence/defensive-final.json); [picker hợp lệ cuối](evidence/desktop-final.json). Sửa: giữ nguyên header nếu có, không tự tạo khi thiếu; Origin API có mặt phải đúng trước rewrite sang HTTPS backend. Giữ localhost-only, token, CSP, HTTPS/mTLS và cơ chế mật mã hiện có.

[Thu hồi online/offline/restart/ghép lại trên3 JVM](evidence/trust-lifecycle.json), [từ chối tải sau revoke](evidence/trust-lifecycle-retest.json). Một lượt harness dùng GET thay POST discover được giữ, retest đúng API đạt.

[SQLite read-only audit](evidence/sqlite-audit.json) chỉ đọc DB sandbox; metadata vẫn chưa mã hóa ở lớp ứng dụng. Core tests còn kiểm tra auth, pairing expiry/replay, wrong code, changed identity, certificate/hostname validation và giữ dữ liệu đích. Đây là kiểm thử chức năng/phòng vệ, không thử khai thác hoặc phân tích độ khó mật mã.

Không stage/commit/push. Không đổi khóa/chứng thư hay dữ liệu thật; key test được dọn cùng sandbox. Chưa nghiệm thu firewall/router hay LAN vật lý.
''')
 put('10_KIEM_THU_HIEU_NANG_ON_DINH.md',f'''# Hiệu năng và ổn định

## Phạm vi

JVM Java A/B/R, HTTPS/mTLS loopback; khác benchmark HTTP/Python của CK05/CK07.2. Cùng fixture, scheduler round-robin, nguồn, workers; warm-up2 cặp, đảo ON/OFF. Kết quả không đại diện LAN vật lý. SHA-256 mọi đầu ra được kiểm tra.

{perfTable}

{resourceTable}

Trung vị phần trăm chênh lệch từng cặp wall: Recording −1,18%, Replay đã tải trước +17,62%, vừa mở Replay +17,48%; độ lệch chuẩn lần lượt40,04/38,52/50,70 điểm phần trăm. Đây là mẫu ngắn64 MiB có biến thiên lớn; không kết luận Recording làm nhanh hơn. Replay có chi phí đo được và cần theo dõi, không đáp ứng một tuyên bố “không ảnh hưởng”. Renderer task tăng cùng Replay; đó là tương quan, chưa đủ xác định nguyên nhân backend chậm. Giữ kết quả bất lợi; không thay lịch ghi, bỏ frame, giảm bảo mật hoặc sửa animation đã duyệt để làm đẹp số đo. Không có tối ưu hiệu năng sản phẩm mới được tuyên bố trong lượt này.

[Rows đầy đủ](evidence/paired-performance.json), [summary](evidence/paired-performance-summary.json). Wall gồm độ trễ quan sát/harness; backend activeMillis là thời gian hoạt động phiên. Không dùng wall bị chờ tải Replay để suy ra overhead truyền thuần. CPU là tổng node process; rendererTaskSeconds là chỉ số renderer, không phải toàn CPU Chrome. Peak RSS node và JS heap/sự kiện mất có trong rows. Không chọn riêng mẫu tốt nhất; outlier giữ nguyên. Không kết luận zero overhead hoặc ép khớp3,5% cũ.

Lượt đầu hoàn thành Recording20 cặp nhưng dừng ở warm-up Replay: fixture mang timestamp2023 bị chính sách retention30 ngày xóa đúng quy định. [Bằng chứng](evidence/performance-fixture-expiry.json), [rows ban đầu](evidence/paired-performance-initial-attempt.json). Chỉ sửa thời điểm fixture về hiện tại, không thay chính sách sản phẩm. Giữ Recording hợp lệ; hai nhóm Replay chạy tiếp với JVM mới và warm-up riêng. So sánh ON/OFF trong từng nhóm, không coi ba nhóm là cùng một vòng đời JVM.

## Soak bản cuối

{table(['Chỉ số','Thực đo'],[(k,v) for k,v in metrics.items()])}

[Samples](evidence/web-stable-final/samples.jsonl), [receipt](evidence/web-stable-final/receipt.json), [hash A/B/R](evidence/web-stable-final/independent-hashes.json). Có Launcher,3 JVM, SSE, tải thật, queue, failover, restart/recovery, Recording/Replay, điều hướng/Guided và reload. jstat được ghi định kỳ; bộ đếm GC reset khi R restart nên không cộng số GC qua các PID. Chưa đo GDI/USER objects và không suy ra không thể rò rỉ dài hạn từ30 phút.

Soak trước sửa giữ riêng, không cộng thời lượng. Các loop GUI/native dùng trace thật; [lifecycle20](evidence/final-LauncherLifecycleTest.log) và [native trace](evidence/robot-diagnostic-run.log). Các lượt khác chạy đồng thời một phần soak được nêu trong log; đây là ổn định dưới hoạt động thử chứ không phải so sánh CPU tối giản. Benchmark paired chạy sau khi soak dừng.
''')
 put('11_LOI_DA_SUA_VA_CON_TON_TAI.md','''# Lỗi, retest và giới hạn

| ID | Phân loại | Trạng thái/bằng chứng |
|---|---|---|
| CK736-S01 | Sản phẩm, phòng vệ gateway | Đã sửa root cause metadata bị gán sai; test trước FAIL,10 assertions mới và picker/API thực cuối đạt |
| CK736-U01 | Startup Unicode, tạm ưu tiên P1, chưa phân loại sản phẩm/môi trường | Một start sau stop trả1 ở Đồ án lập trình mạng.9/10 path đạt;20+100 vòng sau đạt. Không có đủ supervisor log lần đầu; không kết luận đã sửa |
| CK736-U02 | UDP/test fixture, chưa rõ, P2 tạm | Hai clean builds thiếu một HTTPS peer trong discovery. Assertion không giảm/timeout không tăng; đã bổ sung expected/actual/listener status. Build cuối và20 lượt đúng lớp sau đạt; vẫn giữ mở |
| CK736-U03 | Input native/harness, chưa xác định | ActionEvent không được giao ở cycle4 sau khi backend đã dừng/BUSY=false. Đã thêm trace mouse/focus/model và ảnh nếu tái hiện;10 vòng diagnostic đạt nhưng chưa coi nguyên nhân lịch sử đã biết |
| H01 | Harness | StorageFaultInjectionTest thiếu argv root; giữ log, retest đúng10 đạt |
| H02 | Harness | Java test mới BOM từ PowerShell; chuyển UTF-8 không BOM rồi compile và tái hiện đúng product assertion |
| H03 | Harness | Picker sau publish đã reset form, hủy phải so với giá trị ngay trước khi hủy; retest Windows thật đạt |
| H04 | Harness | Media bị CSP trong app/thiếu browser user gesture; giải mã trang thử riêng có gesture, không nới CSP; A/B/R hash đúng |
| H05 | Harness/fixture | PAUSED chủ động khác RECOVERY; near-final4 workers về32/32 theo lô. Fixture một worker xác nhận15/16 recovery, không đổi đặc tả |
| H06 | Harness | window.scheduler của Chrome che global element ID; đổi querySelector rõ ràng, settings reload đạt |
| H07 | Harness | Click lần hai khi checkbox disabled; chờ enabled rồi thao tác, không tăng timeout cũ hay bấm lại để đổi kết quả |
| H08 | Harness | GET discover sai verb; POST đúng retest quyền sau revoke đạt |
| H09 | Môi trường desktop | Native zoom guard dừng khi focus rời đúng cửa sổ. Giữ616 kết quả và resume phần còn lại, không gửi phím vào app khác |
| H10 | Cleanup | Windows không cho unlink hardlink DLL đang được JVM khác trong soak map. Hoãn dọn runtime links tới khi không còn test JVM, không sửa thuộc tính runtime gốc |
| H11 | Harness/fixture | Timestamp Replay2023 bị retention30 ngày dọn; bằng chứng SQL xác nhận. Đổi timestamp fixture về hiện tại, giữ Recording20 cặp hợp lệ và chạy tiếp hai nhóm Replay với warm-up mới; không sửa retention |
| H12 | Cleanup harness | Kiểm tra đường dẫn sau dọn so dấu gạch chéo POSIX với Windows nên dừng assertion. Chuẩn hóa dấu phân cách, xác minh lại source/JAR/Git đạt; không có sửa sản phẩm. Receipt cuối chỉ ghi lượt xác minh tiếp, không suy ra số tệp/byte đã xóa ở lượt đầu |
| H13 | Harness ảnh | Ảnh Launcher cuối160×28 toàn đen, có thể là cửa sổ thu nhỏ nhưng chưa đủ trace để kết luận. Không chấp nhận ảnh; giữ ảnh gốc và hiệu chỉnh receipt. Thêm restore/bounds/pixel guard vào công cụ chụp, chưa chạy lại công cụ sau guard; ảnh native-ABR đầu lượt hợp lệ và Launcher không đổi |
| CK736-P02 | Hiệu năng, cần theo dõi | Replay tăng trung vị wall theo cặp khoảng17,6% trong mẫu64 MiB, biến thiên lớn; không tuyên bố zero overhead, chưa xác định nguyên nhân nhân quả để sửa sản phẩm |

Không gộp FAIL lịch sử thành PASS. Trạng thái hiệu lực và đường dẫn retest trong ma trận; log bất lợi giữ nguyên. Chưa đề xuất nghiệm thu hoàn toàn/đóng gói khi U01/U02/U03 chưa được phân loại đủ.
''')
 changed=['src/main/java/vn/doan/laptrinhmang/LocalAdminGateway.java','src/test/java/vn/doan/laptrinhmang/GatewayMetadataTest.java','src/test/java/vn/doan/laptrinhmang/SecurityLifecycleTest.java','pom.xml','build.ps1','tools/portable-final/tests/LauncherRobotTest.java']
 scripts=[p.relative_to(c.R).as_posix() for p in (c.R/'scripts').glob('ck0736*.py')]
 put('12_DANH_SACH_FILE_DA_SUA.md','# Tệp thuộc CK07.3.6\n\n'+ '\n'.join('- `'+p+'`' for p in changed+scripts+['PROJECT_STATUS.md','docs/progress/PROMPT_CK07_3_6_TONG_KIEM_THU.md'])+'\n\nGateway là tệp sản phẩm duy nhất thay logic. GatewayMetadataTest mới; SecurityLifecycleTest chỉ thêm diagnostic assertion; RobotTest chỉ thêm quan sát không đổi click/timeout. POM/build đăng ký regression. Các script còn lại là harness/cleanup/report, không nằm trong app JAR.\n\nBộ thử `target/CK0736 Launcher` có app JAR, runtime hardlink sạch, guide/README và BAT riêng đúng cổng; không phải ZIP phát hành. Tệp Word/PDF/PPTX/ZIP chính thức không được chỉnh. Các thay đổi cục bộ có từ trước giữ nguyên, không đưa vào danh sách như công việc mới.\n')
 put('13_CHECKLIST_NGHIEM_THU_CK07_4.md','''# Checklist CK07.4 – chưa nghiệm thu

- [ ] Mở NetBeans JDK21 ở project gốc, RunSourceA/B/ReceiverR và F6 GUI thật; phân biệt HTTP học tập với secure Launcher.
- [ ] Hai/ba laptop Windows vật lý, mạng riêng; ghép nối/mTLS, nhiều nguồn, mất nguồn, WAITING, recovery, SHA-256.
- [ ] Wi-Fi isolation/hotspot/firewall tối thiểu; không tự tắt Firewall.
- [ ] Windows scaling thực125/150/175/200% và màn hình thực khác1920x1080; khác Chrome zoom/JVM simulations.
- [ ] Quan sát default browser/Explorer mở đúng địa chỉ/thư mục, association offline guide trên máy khác.
- [ ] Điều tra startup Unicode U01, UDP U02 và input native U03 khi có trace đủ; không đóng chỉ vì một lượt mới đạt.
- [ ] Wireshark thật cho UDP/TCP/HTTP/TLS; không dùng Protocol Lab làm packet evidence.
- [ ] Theo dõi dài hạn hơn/GDI-USER objects nếu cần;30 phút không bảo đảm không bao giờ leak.

Chưa chuyển CK07.3.7/CK07.4 và không tạo Portable/Release trong lượt này.
''')
 put('14_HUONG_DAN_CHAY_THU.md','''# Chạy thử bản mới nhất

1. Mở `D:\\DoAnLapTrinhMang\\target\\CK0736 Launcher` bằng Explorer.
2. Nhấp `START_TEST.bat`; giữ thư mục app/runtime/scripts cạnh nhau. Bộ thử dùng runtime đi kèm Java21, không cần NetBeans/Maven/Java cài sẵn để chạy.
3. Chọn A, B, R hoặc Chạy A/B/R. Admin lần lượt `http://localhost:32231`, `:32232`, `:32233`; HTTPS42231–42233; pairing52231–52233. Đây là cổng thử, không phải8081–8083.
4. Mở quản trị bằng nút của vai trò; dữ liệu mỗi role tách trong data/A,B,R. Chỉ công bố tệp sau khi xác nhận. Có hướng dẫn offline trong thư mục bộ thử.
5. Đóng Launcher không dừng node; mở lại nhận diện node. Muốn kết thúc, `STOP_TEST.bat` hoặc Dừng tất cả. STOP chỉ dùng owner protocol của bộ này, không kill Java khác.
6. Các BAT từng role nằm trong scripts, đều đi qua RUN.ps1 và cùng base32230. Không chạy trực tiếp java.exe ở đường dẫn Unicode để né bootstrap.

Backend: `app/lan-transfer.jar`; giao diện quản lý: `app/launcher.jar`. Root `target/lan-transfer.jar` khớp backend bộ thử. SHA tại evidence/final-source-frozen.json. Đây là bộ chạy thử, chưa có ZIP phát hành.

NetBeans: Maven project gốc, JDK21, UTF-8, profiles RunSourceA(8081), RunSourceB(8082), RunReceiverR(8083), main vn.doan.laptrinhmang.Main. Cấu hình đọc được và CLI đã build; chưa xác nhận F6 GUI thực. Các profile hiện là HTTP học tập loopback, không gọi là thử mTLS.

Harness cục bộ nằm trong scripts/ck0736*.py; phần build/dev mặc định JDK21 tại C:/Program Files/Java/jdk-21, phải điều chỉnh J nếu máy khác cài nơi khác. Runtime của bộ thử không phụ thuộc đường dẫn J đó. Không dùng dữ liệu demo chính thức hoặc chỉnh Firewall.
''')
 c.save('report-counts.json',counts)
 print('Dossier generated; matrix rows',len(rows),'Java assertions',total)

if __name__=='__main__':main()
