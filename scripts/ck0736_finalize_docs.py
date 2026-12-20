"""Refresh the existing CK0736 technical records; no release or Git mutation."""
import ck0736_run as c
import json,re,csv,shutil,collections
from pathlib import Path

def load(n):return json.loads((c.V/n).read_text(encoding='utf-8-sig'))
baseline=load('baseline.json');cleanup=load('final-cleanup.json');soak=load('web-stable-final/receipt.json')
photo=load('native-launcher-final-photo.json')
photo.update(status='INVALID_CAPTURE',previousStatus='PASS based on process/HTTP only',visualAudit={'size':[160,28],'allBlack':True,'acceptedAsUIScreenshot':False,'validAlternate':'images/launcher/native-ABR.png'},httpReadinessRemainsIndependent=True)
c.save('native-launcher-final-photo.json',photo)
free=shutil.disk_usage(c.R).free/2**30
root=c.E.relative_to(c.R).as_posix()
text=f'''## CK07.3.6 — 20/12/2026 — Tổng kiểm thử trên một laptop

Đã hoàn tất các lượt chạy và lưu hồ sơ kỹ thuật tại [{root}/01_TONG_KET_KIEM_THU.md]({root}/01_TONG_KET_KIEM_THU.md). Clean Maven offline Java21 cuối đạt663 assertions (653 cũ +10 mới), fault injection ổ đĩa10/10;352 tổ hợp viewport,2112 tổ hợp Chrome zoom thật,20 lượt chọn phiên,12 Lab/67 bước và20 chương Guided. Truyền nhiều định dạng, biên0 byte đến1 GiB, ba thuật toán, failover/recovery và hash độc lập; Replay32 MiB/20000 frame và biên8 MiB đã kiểm tra. Soak source cuối {soak['seconds']:.3f}s,575 mẫu; không cộng với soak trước sửa.

Sửa lỗi đã xác nhận tại LocalAdminGateway: bảo toàn Sec-Fetch-Site và kiểm tra Origin API trước khi rewrite; có test trước/sau. Không thay cơ chế mật mã hay nghiệp vụ truyền tệp. Giữ các thay đổi chưa commit từ trước; không đổi main/tag/HEAD. Một helper Robot chỉ thêm trace, không thay thao tác hoặc timeout.

Benchmark mới60 cặp có warm-up, đảo thứ tự;132 lượt kể cả warm-up, hash đúng, droppedDelta0. Replay có chi phí: trung vị chênh lệch từng cặp wall khoảng+17,6%, biến thiên lớn; không kết luận zero overhead. Lượt benchmark đầu có fixture cũ bị retention xóa đúng, đã sửa harness và tiếp tục phần còn thiếu.

**Chưa đủ điều kiện đề xuất chuyển CK07.3.7 vô điều kiện:** còn một lần restart Unicode thất bại chưa đủ log phân loại, hai lần clean build lỗi UDP ngắt quãng, một click Robot không nhận ActionEvent; các lượt sau đạt không được coi là đã sửa nguyên nhân. Chi tiết và FAIL lịch sử ở [danh sách lỗi]({root}/11_LOI_DA_SUA_VA_CON_TON_TAI.md). F6 GUI, LAN vật lý, Windows DPI ngoài100% và association hệ điều hành chưa nghiệm thu, chuyển checklist CK07.4; không tuyên bố mọi điều khiển đều được chứng minh chỉ nhờ inventory.

Bộ thử mới: `target/CK0736 Launcher/START_TEST.bat`, A32231/B32232/R32233, runtime đi kèm; `STOP_TEST.bat` dừng đúng node do bộ thử quản lý. Không tạo ZIP/Portable phát hành, không sửa Office/FINAL, không quay video, không commit/push. Sandbox tổng hợp đã dọn sau lưu receipt, giữ bộ thử và minh chứng. Ổ D đầu lượt {baseline['free']/2**30:.2f} GiB, cuối khoảng{free:.2f} GiB; không tuyên bố chênh lệch toàn ổ là dung lượng xóa riêng của cleanup. Receipt dọn cuối ghi rõ giới hạn đếm của lượt dọn đầu bị dừng ở assertion dấu phân cách đường dẫn.
'''
p=c.R/'PROJECT_STATUS.md';old=p.read_text(encoding='utf-8-sig');marker='## CK07.3.6'
assert marker in old
p.write_text(old[:old.index(marker)].rstrip()+'\n\n'+text,encoding='utf8')
progress=f'''# CK07.3.6 — Tổng kiểm thử hệ thống

Ngày:20/12/2026. Project duy nhất D:/DoAnLapTrinhMang, branch feature/final-project. Mục tiêu: xác minh source cuối và sửa lỗi có bằng chứng, giữ thiết kế đã duyệt; không đóng gói phát hành.

{text}

## Thay đổi, minh chứng và giới hạn

- Tệp sản phẩm đổi logic: [LocalAdminGateway.java](../../src/main/java/vn/doan/laptrinhmang/LocalAdminGateway.java). Thêm GatewayMetadataTest; đăng ký pom.xml/build.ps1. SecurityLifecycleTest và LauncherRobotTest chỉ bổ sung diagnostic.
- [Danh sách tệp](../../{root}/12_DANH_SACH_FILE_DA_SUA.md), [ma trận](../../{root}/02_MA_TRAN_KIEM_THU.csv), [ảnh tổng hợp](../../{root}/images/overview.png).
- CLI clean build và JVM loopback là kết quả thực; không đồng nghĩa NetBeans F6 GUI hay LAN nhiều máy. Chrome zoom qua phím thật khác Windows DPI vật lý; layout JVM chỉ là mô phỏng. Protocol Lab là kiến thức, không thay capture Wireshark.
- Các FAIL lịch sử, fixture sai và lỗi sản phẩm được giữ riêng. Không cộng assertions, tổ hợp, phiên truyền và vòng lặp thành một số tổng. Không thay mã kiểm tra hoặc tăng timeout để che lỗi.
- Source/JAR/resources khớp; CRC đạt. SHA backend: `{load('final-source-frozen.json')['jar']}`. Main/tag/HEAD giữ nguyên baseline. Không stage/commit/push.
- Khắc phục cleanup harness: chuẩn hóa dấu phân cách đường dẫn Windows; không sửa source sản phẩm khi dọn. Không có tổng byte hay số sandbox chính xác của lần dọn đầu nên không báo số tự suy diễn.
- Không áp dụng: sản xuất video, Office, Portable release, benchmark LAN vật lý. Bước tiếp: người dùng xem ảnh/bộ thử và ưu tiên điều tra ba triệu chứng ngắt quãng trước nghiệm thu CK07.3.7; CK07.4 tiếp nhận các kiểm tra phần cứng/IDE thực.
- Kiểm tra ảnh cuối phát hiện launcher-current-final.png160×28 toàn đen; đã ghi INVALID_CAPTURE, không dùng làm ảnh minh chứng. Ảnh native-ABR hợp lệ đầu CK07.3.6 được giữ, Launcher source không đổi. Công cụ chụp bổ sung restore/bounds/pixel guard, chưa chạy lại sau sửa guard.
'''
progress=progress.replace(']('+root+'/','](../../'+root+'/')
(c.R/'docs/progress/PROMPT_CK07_3_6_TONG_KIEM_THU.md').write_text(progress,encoding='utf8')
status=load('progress.json')
lines=['# CK07.3.6 — Checkpoint cuối','', 'Đã hoàn tất các lượt chạy khả thi và lưu kết quả; chưa nghiệm thu toàn bộ. FAIL trong bảng là lịch sử, phải xem receipt và retest, không tự đổi thành PASS.','']
lines += ['- **'+k+'**: '+v['status']+'; '+v['updated'] for k,v in status.items()]
lines += ['', 'Benchmark, soak và xác minh cuối đã hoàn tất. Chưa đủ bằng chứng đóng ba triệu chứng Unicode/UDP/Robot. Xem 01_TONG_KET_KIEM_THU.md và 11_LOI_DA_SUA_VA_CON_TON_TAI.md. Không có bước chạy ngầm còn lại được chủ ý giữ.']
(c.E/'CK07_3_6_PROGRESS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
# Trace control occurrences to harness source. A textual reference is NOT an independent PASS.
inventory=load('web-control-inventory.json')
tests=list((c.R/'scripts').glob('ck0736*.py'))+[c.R/'scripts/ck0734.py',c.R/'scripts/ck0734fix.py']
texts={p.relative_to(c.R).as_posix():p.read_text(encoding='utf8') for p in tests if p.exists() and p.name!='ck0736_finalize_docs.py'}
controls=[]
for page in inventory:
 for i,x in enumerate(page['controls']):
  refs=[name for name,body in texts.items() if x['id'] and ('#'+x['id']) in body]
  controls.append(dict(page=page['page'],occurrence=i,id=x['id'],text=x['text'],visible=x['visible'],disabled=x['disabled'],harnessReferences=';'.join(refs),status='REFERENCE_ONLY' if refs else 'NOT_MAPPED',note='Traceability only: consult scenario receipt and assertions. Presence/string reference is not a functional PASS.'))
with (c.V/'control-traceability.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=controls[0]);w.writeheader();w.writerows(controls)
doc=c.E/'04_KIEM_THU_11_CHUC_NANG.md'
with doc.open('a',encoding='utf8') as f:f.write('\n[Đối chiếu từng occurrence điều khiển](evidence/control-traceability.csv): các tham chiếu harness chỉ giúp truy vết, không tự tính PASS. Các mục NOT_MAPPED chưa được chứng minh riêng bằng mapping này; cần đối chiếu thủ công với receipt trước khi tuyên bố kiểm thử từng điều khiển hoàn toàn.\n')
# Relative links only; do not crawl historical dossier or network.
broken=[]
for p in c.E.glob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
  if '://' in target or target.startswith('#'):continue
  if not (p.parent/target.split('#')[0]).exists():broken.append({'file':p.name,'target':target})
c.save('dossier-verification.json',{'status':'PASS' if not broken else 'FAIL','brokenLinks':broken,'controlOccurrences':len(controls),'controlReferenceCounts':dict(collections.Counter(x['status'] for x in controls)),'freeGiB':free,'sourceVerification':'source-final-verification.json','cleanup':'final-cleanup.json'})
assert not broken,broken
print('Updated status/progress; dossier links valid; freeGiB',round(free,3))
