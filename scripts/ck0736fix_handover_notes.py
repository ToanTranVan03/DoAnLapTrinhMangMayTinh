"""Add final evidence scope to the single technical dossier; never alter raw trials."""
from ck0736fix_common import *
import statistics,html
def append(name,text):
 p=E/name
 with p.open('a',encoding='utf8') as f:f.write('\n\n'+text.strip()+'\n')
raw=load('benchmark-raw.json');soak=load('web-stable-final/receipt.json')
assert all(len(r['sourceChunks'])==2 and all(n>0 for n in r['sourceChunks'].values()) for r in raw)
append('01_TONG_KET_FIX.md',f'''## Chốt phạm vi sau lần tiếp tục

Benchmark đã hoàn tất{len(raw)} mẫu canonical, gồm{sum(r['warmup'] for r in raw)} warm-up;136 mẫu đo, các cặp chính20 BEFORE +20 AFTER giữ nguyên. Các mẫu lẻ/attempt trước nằm riêng, không xóa theo độ lớn outlier. Main128 MiB: trung vị chênh lệch từng cặp4,21% trước,7,85% sau; **không có bằng chứng tốc độ truyền tăng sau tối ưu**. Chỉ xác nhận số draw/tick giảm2→1. Không so trực tiếp với17,6%64 MiB cũ.

Soak1802,537s/576 mẫu có **1 console/exception event chưa phân loại** ở sample70,237,829s,trang3. Không đủ stack vì harness cũ chỉ đếm. [20 reload mục tiêu](evidence/reload-probe.json) mới PASS, [lỗi mới](evidence/reload-probe-errors.json) rỗng và [hash dữ liệu](evidence/reload-probe-hashes.json) đúng; không coi đó là đã giải thích sự kiện cũ. Không chạy lại soak vì source sản phẩm không đổi sau lượt hợp lệ.

Ảnh cuối đã kiểm tra trực quan: [Launcher0/3](images/launcher-zero.png), [Launcher3/3 trong soak](images/launcher-three-final.png), [Dashboard1366×768](images/dashboard-final-soak.png), [gallery](images/INDEX.html). Hai ảnh Launcher và Dashboard cùng soak là ảnh riêng, không phải ảnh ghép một desktop. Màu/nội dung gốc không sửa.

Khi tiếp tục, ổ D chỉ7,221 GiB; guard đã chặn một lần setup thiếu dung lượng. Chỉ dọn sandbox hoàn tất đã xác minh và chỉ sinh fixture128 MiB còn cần, giữ ngưỡng cho các lượt đo tiếp theo. **Không tuyên bố toàn thời gian đều trên8 GiB.** Bộ chạy thử, dữ liệu/định danh của bộ thử và sandbox checkpoint tạm dừng gốc được giữ để đối chiếu, không xóa hàng loạt.
''')
append('02_KET_QUA_UNICODE.md','''## Bổ sung12 restart tức thì và2 GUI

[12/12 immediate](evidence/unicode-immediate.json): gọi stop→start liền nhau trong cùng JVM, không có thao tác đo chen giữa, khác100 vòng có diagnostic. portReleaseAt của100 vòng là thời điểm quan sát cổng đã đóng, không phải thời điểm kernel đóng chính xác. [2/2 GUI Unicode](evidence/unicode-menu.json) mở/đóng/mở lại native Swing bằng chương trình và giữ generation; mouse/keyboard được kiểm tra riêng.

Các lỗi fixture trước đó: javac nhận sai -d Unicode; compile helper tại ASCII rồi sao chép class không thay điều kiện runtime Unicode. Reopen phải đợi WindowClosed giải phóng ui.lock, không chỉ dispose trả về. Bản helper cần đủ lớp$1. Giữ JSON và các attempt log; riêng raw log OverlappingFileLockException đầu đã bị retry ghi đè, nên không khẳng định còn đủ raw log lần đó. Không dùng các lỗi fixture này làm nguyên nhân exit1 lịch sử.
''')
append('03_KET_QUA_UDP.md','''[8 API cases mới](evidence/udp-api.json) gồm5 lần thủ công, auto tick thực, auto sau restart và scan sau restart. deviceId giữ nguyên, instanceId đổi; bản ghi được cập nhật ONLINE bởi lịch backend. Không nới deadline hoặc thêm retry. Đây là loopback, không nghiệm thu broadcast LAN vật lý.
''')
append('04_KET_QUA_ROBOT.md','''## Chốt native và ảnh

[Keyboard/close/reopen](evidence/keyboard.log) PASS Space,Enter,Escape,nútX,Alt-F4, giữ source khi đóng GUI. Harness chuẩn bị foreground trước click đầu, vẫn giữ nguyên kiểm tra ActionEvent và không tự click lần hai để vượt test. Foreground thiếu ở attempt1 được giữ riêng, không đồng nhất với nguyên nhân U03 cũ.

[GDI tại cuối từng vòng](evidence/gdi-cycle-end.json): GDI61 ở30 vòng; USER tăng rồi giảm85→34 và85→33, không đơn điệu. Không suy ra không leak dài hạn; min/max toàn quá trình gồm khởi tạo và modal khác trạng thái.

H13: viền/title làm guard cũ nhận nhầm client trắng; guard mới kiểm riêng client. Hai ảnh0/3 và3/3 cuối đều được xem, có đầy đủ logo/card/badge. Trong lần idle, ImageGrab lẫn JavaRobot trắng, layout valid, EDT idle, DWM không cloaked. [Hover duy nhất vào header thuộc test](evidence/H13-owned-hover.json) với idle trước~33 phút làm chụp3/3 thành công, không click/key, không đổi nguồn điện/Firewall. Chưa đo power-state thực nên không kết luận màn hình sleep là nguyên nhân gốc. Giữ ảnh trắng và log như giới hạn capture khi desktop idle.

GUI quan sát của soak được khởi động lại riêng để đọc layout/paint; không dừng node hoặc reset đồng hồ soak. Ảnh [Dashboard thật](images/dashboard-final-soak.png) và [Launcher cùng soak](images/launcher-three-final.png) là hai capture riêng, không có desktop composite.
''')
append('05_HIEU_NANG_REPLAY.md','''## Điều chỉnh phương pháp khi tiếp tục

Giữ113 mẫu ban đầu ở benchmark-initial-113.json; sau lỗi stat SHM, giữ các cặp hoàn chỉnh, tách cặp lẻ và chạy lại đầy đủ cặp sau warm-up riêng. Người dùng tạm dừng tại137 mẫu; archive benchmark-attempt-*.json và benchmark-unpaired-*.json giữ nguyên mẫu/cặp lẻ. Lần tiếp tục không chạy lại20 cặp chính; bổ sung warm-up-6/-5 và nhóm phụ còn thiếu. Tổng canonical152 gồm16 warm-up +136 lượt đo. Không ghép hai nửa cặp khác JVM, không chọn lọc theo kết quả nhanh/chậm.

Mỗi JVM mới có2 cặp warm-up. Nhóm AFTER gồm các epoch trước/sau gián đoạn có warm-up riêng; phiên bản BEFORE/AFTER vẫn chạy theo thứ tự thời gian nên còn drift/JIT/cache Windows. CPU bao gồm cửa sổ quan sát có probe và validation, rộng hơn timer wall; rendererTaskSeconds khác CPU toàn Chrome. Heap/GC là jstat trước/sau từng lượt, không cộng bộ đếm qua PID. Các nhóm phụ2 cặp mang tính khảo sát. Seek phụ gọi public API10Hz khi playing, không mô tả là kéo slider tự nhiên (slider thật pause).

Một tệp -shm biến mất giữa glob/stat làm harness dừng; chỉ bỏ qua WAL/SHM tạm đã biến mất và ghi flag snapshot không nguyên tử, không bỏ qua DB chính. Raw mẫu dở giữ nguyên; không tự tạo timing bị mất. Lượt guard dung lượng chặn chỉ là setup attempt, không tính PASS truyền tệp.
''')
append('07_KET_QUA_HOI_QUY.md',f'''## Reload và soak có lỗi chưa rõ

20/20 reload bổ sung với completed+active transfer, Recording và trang chia sẻ/Dashboard/Replay PASS. Không có browser error mới và SHA A/B/R đúng. Giữ nguyên1 sự kiện cũ của soak (không có stack để phân loại); không ghi0. Phiên soak có GUI diagnostic observer được thay một lần; ba node được quản lý liên tục theo kịch bản, Receiver restart là bước kiểm thử đã ghi.

Không có thay đổi sản phẩm từ checkpoint đến bàn giao; chỉ thay harness/nhật ký. Vì vậy kế thừa build663/storage10/Engine8 và soak{soak['seconds']:.3f}s, không chạy lại vô ích. NetBeans F6 GUI, LAN vật lý, Windows DPI khác100% vẫn NOT RUN; association OS chưa được nghiệm thu.
''')
append('09_LOI_VA_GIOI_HAN_CON_LAI.md','''## Các mục bổ sung cần giữ mở/đã sửa harness

- FIX-U04:1 console/exception event trong soak tại sample70,237,829s,trang3; không đủ raw stack.20 reload mới không tái hiện. Chưa phân loại sản phẩm/harness, không tự đóng.
- H13: guard mới đã kiểm chứng ảnh0/3 và3/3, nhưng capture client khi desktop idle còn giới hạn. Root power-state chưa được đo; chỉ có quan sát idle/hover và ảnh trước/sau.
- Lỗi harness stat SHM đã sửa theo vòng đời tệp tạm; lỗi cleanup do quên đóng connection audit đã sửa bằng contextlib.closing. Không sửa SQLite hoặc dữ liệu sản phẩm.
- Guard dung lượng đã chặn setup; không hạ ngưỡng8 GiB. Giữ sandbox checkpoint gốc và trial data/identity, tránh xóa nội dung có thể đã được dùng trong lúc tạm dừng.
- Không có bằng chứng tối ưu throughput: trung vị paired128 MiB trước4,21%,sau7,85%; chỉ xác nhận giảm canvas draw. Giữ mọi mẫu bất lợi và độ phân tán.
''')
append('10_DANH_GIA_SAN_SANG_PORTABLE.md','''## Điều kiện của đề xuất

Sẵn sàng có điều kiện để người dùng duyệt, không tự chuyển giai đoạn: còn nguyên nhân lịch sử U01/U02/U03 và sự kiện console FIX-U04 chưa đủ bằng chứng; các lượt mới đạt không xóa lịch sử. H13 capture idle có giới hạn đã nêu. Tối ưu canvas được xác nhận, throughput chưa chứng minh cải thiện. Chưa nghiệm thu LAN/F6/DPI/association thực.

Để thử một laptop, chọn Loopback127.0.0.1 trước khi chạy node trong Launcher; node dùng dữ liệu riêng. Runtime đi kèm tại một đường dẫn cố định, không cần Java/Maven/NetBeans để chạy. Không tự bấm Allow/Public hoặc đổi Firewall. Bộ thử và checkpoint gốc còn giữ nguyên; không có ZIP phát hành mới.
''')
images=E/'images';cards=[('Launcher0/3 — fixture34831–34833','launcher-zero.png'),('Launcher3/3 — soak32231–32233','launcher-three-final.png'),('Dashboard — cùng soak,1366×768','dashboard-final-soak.png')]
body=''.join('<article><h2>'+html.escape(t)+'</h2><a href="'+f+'"><img src="'+f+'"></a></article>' for t,f in cards)
(images/'INDEX.html').write_text('<!doctype html><meta charset="utf-8"><title>CK07.3.6-FIX</title><style>body{font:16px Segoe UI;margin:24px;background:#f2f5f9;color:#13283d}article{margin:20px 0;background:white;padding:16px}img{max-width:100%;height:auto}</style><h1>Minh chứng thật CK07.3.6-FIX</h1><p>Ảnh gốc riêng biệt; không phải video hoặc ảnh ghép desktop. Nhấp để xem đầy đủ.</p>'+body,encoding='utf8')
save('handover-visual-check.json',{'status':'PASS','observed':['launcher-zero.png','launcher-three-final.png','dashboard-final-soak.png'],'method':'Opened actual PNGs for visual inspection; original colors/layout preserved','historicalSoakConsoleErrors':1,'newReloadErrors':len(load('reload-probe-errors.json'))})
print('Final technical scope notes and gallery saved')
