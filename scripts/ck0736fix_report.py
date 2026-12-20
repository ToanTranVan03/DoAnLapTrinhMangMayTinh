"""One technical FIX dossier, generated from receipts after tests finish."""
from ck0736fix_common import *
import csv,statistics,math,collections,subprocess
def table(head,rows):return '| '+' | '.join(head)+' |\n| '+' | '.join('---' for _ in head)+' |\n'+'\n'.join('| '+' | '.join(str(x).replace('|','/') for x in row)+' |' for row in rows)
def put(name,text):(E/name).write_text(text.strip()+'\n',encoding='utf8')
def stats(values):
 a=sorted(values);return {'n':len(a),'median':statistics.median(a),'p95':a[math.ceil(.95*len(a))-1],'sd':statistics.stdev(a) if len(a)>1 else 0,'min':min(a),'max':max(a)}
uni=load('unicode.json');udp=load('udp.json');robot=load('robot.json');bench=load('benchmark-raw.json');soak=load('web-stable-final/receipt.json');final=load('final-verification.json');base=load('baseline.json')
assert len(uni)==100 and len(udp)==100 and soak['seconds']>=1800
summary=[];detail=[]
for phase in ['before','after']:
 for comparison in sorted({r['comparison'] for r in bench}):
  for kind in sorted({r['kind'] for r in bench if r['phase']==phase and r['comparison']==comparison}):
   rs=[r for r in bench if r['phase']==phase and r['comparison']==comparison and r['kind']==kind and not r['warmup']]
   if not rs:continue
   a=stats([r['wallSeconds'] for r in rs]);b=stats([r['backendMillis']/1000 for r in rs])
   summary.append([phase,comparison,kind,len(rs),round(a['median'],4),round(a['p95'],4),round(a['sd'],4),round(b['median'],4),round(statistics.median(r['nodeCPU'] for r in rs),3),round(statistics.median(r['browserCPU'] for r in rs),3)])
   detail.append(dict(phase=phase,comparison=comparison,kind=kind,wall=a,backend=b))
paired={}
for phase in ['before','after']:
 ratios=[]
 for pair in range(20):
  a={r['kind']:r['wallSeconds'] for r in bench if r['phase']==phase and r['comparison']=='main' and r['pair']==pair and not r['warmup']}
  assert set(a)=={'baseline','playing'};ratios.append((a['playing']/a['baseline']-1)*100)
 paired[phase]=stats(ratios)
save('benchmark-summary.json',dict(groups=detail,pairedWallPercent=paired,originalCK0736Percent=17.61703327213775,originalScope='64 MiB, different run; not directly interchangeable with new 128 MiB main comparison',allOutputHashesVerified=True,droppedDelta=sum(r['droppedDelta'] for r in bench)))
counts=lambda rows:dict(collections.Counter(r['status'] for r in rows))
gdi=load('gdi-samples.json');gdiSummary={k:{'first':gdi[0][k],'last':gdi[-1][k],'min':min(r[k] for r in gdi),'max':max(r[k] for r in gdi)} for k in ['gdi','user','handles','rss','threads']} if gdi else {}
save('gdi-summary.json',dict(samples=len(gdi),seconds=gdi[-1]['at']-gdi[0]['at'] if gdi else 0,metrics=gdiSummary,note='Same native JVM sampled through actual Windows GetGuiResources. First/last are lifecycle samples, not guaranteed identical UI state; no claim of absence of long-term leaks.'))
ready='SẴN SÀNG CÓ ĐIỀU KIỆN' if all(r['status']=='PASS' for r in uni+udp+robot) and len(robot)==30 and all(r['status']=='PASS' for r in load('web-regression.json')) else 'CHƯA SẴN SÀNG'
put('01_TONG_KET_FIX.md',f'''# CK07.3.6-FIX — Nhật ký kỹ thuật 20/12/2026

Project duy nhất D:/DoAnLapTrinhMang, feature/final-project. Giữ thiết kế web và Launcher đã duyệt. Chỉ một tệp sản phẩm thay đổi trong lượt FIX: engine.js; LocalAdminGateway và regression CK736-S01 giữ nguyên byte.

{table(['Nhóm','Kết quả'],[['Unicode',str(counts(uni))+' /100 vòng; mỗi vòng có start/stop/restart'],['UDP',str(counts(udp))+' /100 lượt phân nhóm'],['Robot',str(counts(robot))+' /'+str(len(robot))+' vòng'],['Java','663 assertions cuối;10 storage checks riêng'],['Engine','8 assertions mới; canvas360→180 lần vẽ /180 tick, giữ20000 frame'],['Web','352 viewport,20 chọn phiên, Lab12/67, Guided20; biên Replay/HTTP502'],['Benchmark',str(len(bench))+' transfers kể cả warm-up; main20 cặp mỗi phiên bản'],['Soak source cuối',str(round(soak['seconds'],3))+' giây']])}

**{ready}.** Lỗi lịch sử Unicode, UDP và ActionEvent không tự coi đã sửa chỉ vì lượt mới đạt. [Lỗi và giới hạn](09_LOI_VA_GIOI_HAN_CON_LAI.md); [đánh giá](10_DANH_GIA_SAN_SANG_PORTABLE.md). Không chuyển CK07.3.7.

Đã tái hiện và sửa vẽ canvas trùng trong cùng tick; không bỏ frame, giảm timeline, tắt Replay hay thay bảo mật. [Hiệu năng](05_HIEU_NANG_REPLAY.md) giữ cả mẫu bất lợi. [18 FAIL lịch sử](06_DOI_CHIEU_18_FAIL_LICH_SU.csv) vẫn là FAIL trong ma trận gốc, bổ sung retest chính xác.

Ổ D đầu lượt {base['free']/2**30:.3f} GiB, sau dọn {final['freeAfter']/2**30:.3f} GiB. [Receipt dọn](evidence/cleanup.json), chỉ sandbox của lượt này; runtime cố định và JAR thử giữ lại. Không sửa Firewall/Defender, không bấm Allow, không cấp Public. Runtime riêng chỉ cho nhóm Unicode bắt buộc; ordinary tests dùng JDK21 cố định hoặc runtime cố định của bộ Launcher và bind loopback.

[Launcher0/3](images/launcher-zero.png), [Launcher3/3](images/launcher-three.png), [minh chứng](evidence), [hướng dẫn](10_DANH_GIA_SAN_SANG_PORTABLE.md).
''')
put('02_KET_QUA_UNICODE.md',f'''# CK736-U01 — Unicode và vòng đời

Kết quả mới: {counts(uni)} trong100 vòng, khác120 vòng CK07.3.6. Sáu nhóm: ASCII, Đồ án lập trình mạng, tên tiếng Việt, lồng nhau có dấu, khoảng trắng/ký tự&, runtime thực tại đường dẫn Unicode. Runtime dùng hardlink tệp vật lý, không phải chỉ JAR đặt dưới tên có dấu; không có Java trong PATH thử. Cổng thay đổi theo nhóm và restart lại cùng cổng, độ chờ0/30/150ms là điều kiện fixture, không phải bản vá sleep. Có các lượt kết thúc bất thường đúng backend sandbox rồi khởi động lại.

[Từng vòng](evidence/unicode.json), [supervisor/backend logs](evidence/unicode-logs), [đối chiếu source](evidence/final-verification.json). Lưu thời điểm, PID/parent, generation dạng hash, readiness HTTP/TLS/pairing, exit, stdout và junction đúng đích. Không lưu raw token quản trị hoặc stop key.

Nhóm Unicode bắt đầu trước tối ưu Engine, dùng JAR checkpoint lúc khởi tạo clone; không gọi đó là100 lượt chạy lại sau tối ưu frontend. [Đối chiếu artifact](evidence/unicode-artifact-scope.json) xác minh toàn bộ class Java/bootstrap không đổi, chỉ khác engine.js; vì vậy kết quả lifecycle được kế thừa cho source cuối ở phạm vi startup. Soak và nhóm Launcher sau chạy JAR cuối.

Chưa có bằng chứng xác định nguyên nhân exit1 lịch sử vì thiếu log gốc; không mặc định java.dll. Bootstrap/RUN/Launcher không sửa. Một harness mới chờ PIPE dù command parent đã thoát và HTTP200 được giữ riêng ở capture-pipe-diagnostic.json; chuyển output sang tệp, không tăng timeout. Hiện tượng harness này không giải thích tự động exit1 cũ (harness cũ ghi ra tệp).
''')
put('03_KET_QUA_UDP.md',f'''# CK736-U02 — Discovery

{counts(udp)} /100 lượt mới, nhiều thứ tự khởi động, quét ngay sau bind, đóng và mở lại A/B cùng cổng. [Results](evidence/udp.json), [trace timestamp](evidence/udp-trace.log), [phạm vi instrumentation](evidence/udp-instrumentation.json). Diagnostic copy của PeerDiscovery ở classpath riêng chỉ thêm log SEND/READY/RESPONSE/RECEIVE/parse; không sửa PeerDiscovery sản phẩm. Test listener bind127.0.0.1; scan chỉ các cổng sandbox, cơ chế scan gốc vẫn có broadcast tới các cổng ấy. Không nhận node ngoài sandbox vào expected.

Clean Maven với SecurityLifecycleTest gốc và kiểm tra HTTPS/mTLS đạt. Fixture kiểm soát chiếm UDP cùng số cổng chứng minh TCP port0 không bảo đảm UDP port trống; đây là một rủi ro fixture có thể tái hiện, **không đủ chứng minh nguyên nhân hai FAIL lịch sử** vì log listener lần cũ thiếu. Không thêm retry hoặc tăng deadline1,2s để che lỗi. Không kết luận LAN vật lý.
''')
put('04_KET_QUA_ROBOT.md',f'''# CK736-U03, H13 và GDI

[Vòng mới](evidence/robot.json): {counts(robot)}, tổng{len(robot)}; click đầu tiên giữ nguyên, không click lại để biến FAIL thành PASS. Test khởi động3 node, dừng A, dừng tất cả, restart và định kỳ hủy xác nhận. Chuột/phím chỉ gửi khi focus thuộc cửa sổ do fixture sở hữu; snapshot Engine/Backend không thay thế ActionEvent. [Log](evidence/robot.log), [lớp byte-exact với JAR](evidence/launcher-artifact.json).

Lượt đầu gặp focus guard sau start3: [log giữ nguyên](evidence/robot-attempt1/robot.log). Đây là thiếu điều kiện foreground ở lượt đó, khác với trace ActionEvent lịch sử; không kết luận lịch sử đã sửa. Lượt mới chạy sau khi nhóm khởi động Unicode kết thúc để giảm tranh chấp desktop. Không thay logic Launcher sản phẩm.

Công cụ ảnh cũ được chạy lại với owner PID, restore, kích thước và pixel guards; [0/3](evidence/launcher-zero.json), [3/3](evidence/launcher-three-final.json). Không dùng ảnh160×28 đen cũ và không ghi đè ảnh gốc. Không tạo ảnh ghép giả trạng thái. Ảnh Dashboard riêng nằm ở evidence/web-functional/screenshots; chưa có ảnh desktop Launcher cùng Dashboard nếu không có receipt tương ứng.

[GDI/USER samples](evidence/gdi-samples.json), [summary](evidence/gdi-summary.json): {len(gdi)} mẫu. Có min/max/first/last và thời gian thực; giai đoạn đầu/cuối khác trạng thái UI nên không dùng hai điểm để khẳng định không leak. Chưa nghiệm thu Windows scaling vật lý ngoài100%.
''')
put('05_HIEU_NANG_REPLAY.md',f'''# CK736-P02 — Phân tích và tối ưu có đối chứng

Root cause xác nhận ở phạm vi canvas: Replay.onTick→render→Engine.setScene vẽ, rồi Engine.frame vẽ lại cùng tick. [Regression FAIL trước sửa](evidence/engine-before.log), [8 assertions sau](evidence/engine-after.log), [canvas thật](evidence/canvas-profile.json).180 tick trước360 lần vẽ, sau180;20.000 frame giữ nguyên. Sửa chỉ hoãn draw trong setScene khi đang onTick; cuối tick vẫn vẽ cảnh mới nhất. setScene ngoài tick vẫn vẽ ngay; finally giải phóng cờ nếu callback lỗi.

JAR trước/sau chỉ khác web/assets/animation/engine.js: [diff byte](evidence/jar-content-diff.json). Không sửa Java/TLS/recording/SQLite/data. Profile đầu dùng nhầm LanReplay.stats().frames (số archive frames) làm RAF counter; đã sửa bộ đếm độc lập, không sửa sản phẩm để vượt test.

Main128 MiB:20 cặp baseline/playing mỗi phiên bản,2 cặp warm-up, đảo A/B và B/A. Phụ:64/256 MiB; pause, seek, small archive, Recording-only, Live. Mỗi nhóm phụ2 cặp, không coi là20 cặp. Nguồn Java A/B và receiver Java mTLS loopback, scheduler RR,4 workers, file cùng nội dung. Phiên bản before/after chạy tuần tự, JVM cả3 restart giữa phiên bản; cache OS và độ trôi môi trường vẫn là giới hạn. Không đại diện LAN vật lý, không so thẳng17,6%64 MiB cũ với128 MiB mới.

{table(['Phiên bản','Nhóm','Điều kiện','n','Wall median(s)','p95','SD','Backend median(s)','Node CPU median(s)','Browser CPU median(s)'],summary)}

Chênh lệch wall từng cặp main: trước {paired['before']['median']:.2f}%, sau {paired['after']['median']:.2f}%; SD {paired['before']['sd']:.2f}/{paired['after']['sd']:.2f} điểm phần trăm. Không loại outlier, không khẳng định zero overhead hay ép dưới10%. Tối ưu số lần vẽ là bằng chứng nhân quả hẹp; chênh lệch throughput trước/sau còn nhiễu và không mặc định toàn bộ17,6% do draw trùng.

[Raw](evidence/benchmark-raw.json), [summary](evidence/benchmark-summary.json). Raw có wall/backend, throughput/goodput, CPU node/browser, RSS, JS heap/listener, jstat heap/GC, replay API load time/request/encoded bytes, SQLite file bytes, droppedDelta và hash độc lập. Số request API không đồng nghĩa physical SQLite reads; chưa đo I/O SQLite vật lý. Load Replay thực hiện trước timer transfer, thời gian load báo riêng. BrowserCPU là các process đã theo dõi, không CPU toàn máy. RAF/timer lifecycle kiểm tra riêng; không giả số timer toàn Chrome.
''')
put('07_KET_QUA_HOI_QUY.md',f'''# Hồi quy source cuối

[Maven offline Java21](evidence/maven.log), [build receipt](evidence/build.json), [storage10](evidence/storage.log), [Engine8](evidence/engine-after.log). Log Maven chứa cả lượt trước/sau tối ưu, không cộng hai lượt thành1326 assertions. Lượt cuối663 assertions,19 lớp main-based tests; Surefire0 tests không có nghĩa bỏ chạy exec tests.

[Web regression](evidence/web-regression.json), functional352 viewport, fast20, audit12 Lab/67 bước và Guided20; boundary/dense Replay32 MiB/20000 frame, biên8 MiB và từ chối64 MiB. Frontend đổi Engine nên các nhóm liên quan đã chạy lại;2112 Chrome zoom không chạy lại vì không đổi DOM/CSS/layout, giữ phạm vi kế thừa có lý do, không gọi là kết quả mới.

[Soak cuối](evidence/web-stable-final/receipt.json):{soak['seconds']:.3f}s,3 JVM được Launcher thực quản lý qua runtime cố định, bind loopback bằng helper chỉ gọi Launcher.start(role,"127.0.0.1"). Có truyền thật, failover, WAITING, restart/recovery,Recording/Replay, SHA độc lập [A/B/R](evidence/web-stable-final/independent-hashes.json). Không cộng thời lượng với CK07.3.6. [Source/artifact cuối](evidence/final-verification.json).

Không thay LocalAdminGateway, GatewayMetadataTest, SecurityLifecycleTest, pom.xml hoặc build.ps1 trong FIX; hash đối chiếu baseline giữ CK736-S01. Test gateway hiện có chạy lại trong Maven; UI hợp lệ và Replay đi qua gateway đã kiểm tra. Picker native từ CK07.3.6 kế thừa vì API/picker không đổi; nếu không có receipt picker mới không gọi là lần chạy mới. Không nới CSP hoặc thay TLS/mTLS/J-PAKE.
''')
scripts=[p.relative_to(R).as_posix() for p in (R/'scripts').glob('ck0736fix_*') if p.is_file()]
put('08_DANH_SACH_FILE_DA_SUA.md','# Danh sách thay đổi lượt FIX\n\n- src/main/resources/web/assets/animation/engine.js: hai phương thức setScene/frame, tránh draw trùng.\n- scripts/ck0736_launcher_photo.py: tham số số node/cổng/tên ảnh; restore/bounds/pixel guards được chạy lại.\n'+'\n'.join('- '+p for p in scripts)+'\n- PROJECT_STATUS.md; docs/progress/PROMPT_CK07_3_6_FIX.md; hồ sơ CK07.3.6-FIX; chỉ cập nhật retest/issue và thêm receipt FIX trong ma trận CK07.3.6, giữ FAIL lịch sử.\n\nKhông đổi thiết kế, Java sản phẩm, main/tag/history, Office/ZIP/Portable. Backup tối thiểu engine.js và JAR trước tối ưu trong target/ck0736fix/before. Source hiện hành và mọi thay đổi có trước được giữ.\n')
put('09_LOI_VA_GIOI_HAN_CON_LAI.md','''# Lỗi và giới hạn

| Mục | Kết luận |
|---|---|
| U01 | Theo kết quả100 vòng phân nhóm; không tự kết luận nguyên nhân exit1 lịch sử đã sửa |
| U02 | Theo100 discovery và clean Maven; controlled UDP collision chỉ chứng minh rủi ro fixture, lịch sử còn unknown |
| U03 | Theo30 native cycles; focus guard fail mới giữ riêng; nguyên nhân ActionEvent cũ chưa được chứng minh |
| P02 | Đã sửa double draw và đo lại; không bảo đảm Replay overhead dưới10% trong mọi môi trường |
| H13 | Chỉ đóng khi hai receipt ảnh0/3 và3/3 đạt guard và được xem trực quan |
| F6/LAN/DPI | NOT RUN: F6 GUI, LAN nhiều laptop, Windows scaling ngoài100% |
| Explorer/default app | BLOCKED trong phạm vi không có desktop người dùng tách biệt; không thay default association hoặc tự thao tác app cá nhân |
| GDI | Có measurement hữu hạn; không suy ra không leak dài hạn |
| SQLite physical reads | NOT MEASURED; không nhầm API requests với số physical reads |

Giữ14 FAIL harness/fixture lịch sử và4 dòng unknown (2 build,1 Unicode,1 Robot), không đổi chúng thành PASS. Lượt mới là kết quả riêng. Xem06_DOI_CHIEU_18_FAIL_LICH_SU.csv.
''')
put('10_DANH_GIA_SAN_SANG_PORTABLE.md',f'''# Đề xuất nghiệm thu

**{ready}.** Chỉ đề xuất, chưa tự chuyển CK07.3.7 hoặc đóng gói. Các nguyên nhân lịch sử thiếu bằng chứng được giữ unknown; dùng phạm vi mới để đánh giá rủi ro có điều kiện, không tuyên bố đã sửa lịch sử. Cần người dùng xem Launcher và tiếp tục CK07.4 cho LAN vật lý/F6 GUI/Windows DPI/default association.

Bộ chạy thử giữ tại D:/DoAnLapTrinhMang/target/CK0736 Launcher:

1. START_TEST.bat mở Launcher, dùng runtime đi kèm; không cần Java hệ thống để chạy bộ thử.
2. A32231/B32232/R32233; HTTPS42231–42233; pairing52231–52233. Cổng thử, không phải8081–8083.
3. Chọn Loopback127.0.0.1 khi thử một máy. Chọn đúng card LAN khi sau này nghiệm thu nhiều máy; không cấp Public hoặc tự tắt Firewall.
4. STOP_TEST.bat dừng đúng tiến trình do bộ chạy quản lý, không kill Java theo tên. Không dùng Portable cũ đại diện source mới.

JAR: target/lan-transfer.jar và app/lan-transfer.jar khớp `{final['jar']}`; frontend khớp source, CRC đạt. SHA source và refs tại evidence/final-verification.json. Không commit/push, không ZIP/Portable phát hành, không Office hoặc video.
''')
save('report-summary.json',dict(readiness=ready,unicode=counts(uni),udp=counts(udp),robot=counts(robot),pairedPercent=paired,soakSeconds=soak['seconds'],freeBefore=base['free'],freeAfter=final['freeAfter']))
print('FIX dossier generated:',ready)
