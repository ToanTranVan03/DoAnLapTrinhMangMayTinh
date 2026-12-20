"""Rebuild CK07.2 reports from retained receipts; does not run tests."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];D=R/'CUOI_KY/CK07_2';E=D/'evidence'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(n,t):(D/n).write_text(t,encoding='utf8')
a=read(E/'analysis.json');b=read(E/'benchmark/results.json');load=read(E/'load/results.json');integ=read(E/'integrity.json')
rows='\n'.join('| '+sc+' | '+' | '.join(f"{next(x['median'] for x in a['benchmarkSummary'] if x['scenario']==sc and x['algorithm']==alg):.3f}" for alg in ['round-robin','rarest-first','adaptive'])+' |' for sc in ['B01','B02','B03','B04','B05','B06','B07'])
write('SO_SANH_THUAT_TOAN.md',f"""# So sánh thuật toán CK07.2

Ngày 19/12/2026. [Script](../../scripts/ck072_benchmark.py), [dữ liệu gốc](evidence/benchmark/results.json), [Excel](KET_QUA_BENCHMARK.xlsx).

## Thiết kế và cấu hình

105 lượt đo =7 điều kiện ×3 thuật toán ×5 lượt độc lập, mọi lượt hoàn tất/hash đúng. Ba warm-up B01 riêng không đưa vào thống kê. Thứ tự xáo trộn seed20261218. Mỗi lượt dùng JVM mới, warm-up chỉ làm ấm OS/fixture, không phải JIT steady-state. Nguồn HTTP Python mô phỏng có kiểm soát, receiver Java thật, loopback một laptop.

Mặc định8MiB,chunk1MiB,4workers/file,cap2 nguồn/client node. Hạn tốc emulator theo handler, không phải băng thông tổng nguồn.

| Mã | Cấu hình |
|---|---|
| B01 | Hai nguồn32MiB/s/handler,delay25ms |
| B02 | A32MiB/s/handler;B3MiB/s/handler+100ms |
| B03 | A25ms;B300ms |
| B04 | A thiếu khối cuối; B có nửa sau |
| B05 | A trả503 sau request chunk đầu, đến hết phiên |
| B06 | A trả503 tạm trước1,2s rồi trở lại;B0,5MiB/s/handler |
| B07 | Bốn file~2MiB,tổng8MiB+4byte,queue4 |

B05/B06 là mô hình khả dụng HTTP, không phải kill JVM hoặc mất sóng vật lý.

## Median thời gian (giây), n=5/ô

| Kịch bản | Round-robin | Rarest-first | Adaptive |
|---|---:|---:|---:|
{rows}

Excel có mean,median,SD mẫu,goodput,CPU,RSS,retry/failover,khối nguồn và số FAIL. Công thức lấy105 dòng chính thức, loại3 warm-up. Tỷ lệ nguồn tính từ số khối hợp lệ API, không tự gán nguồn. Throughput/goodput là byte ứng dụng/wall, không phải lượng byte TCP/IP trên dây.

Adaptive không luôn nhanh nhất. Nguồn chậm, độ trễ và availability ảnh hưởng kết quả. Các chênh lệch nhỏ với n=5 chưa được kiểm định ý nghĩa thống kê. B06 còn chịu giới hạn nguồn chậm và lịch thử lại. Không loại số liệu bất lợi hoặc suy diễn ưu thế cho mọi mạng LAN.

CPU gồm startup JVM, RSS đỉnh lấy mẫu60ms. Wall bắt đầu sau ready, không lấy CPU/wall làm CPU% truyền thuần. Lượt đầu đo nhầm Oracle launcher được giữ tại [lịch sử](evidence/benchmark/launcher-metrics-first-attempt) và loại khỏi thống kê chính thức. Lượt chính thức dùng java.exe trực tiếp trong JDK.

JAR lượt chính thức: `{b['jarSha256']}`. [Đối chiếu](evidence/integrity.json) xác nhận102 class/web thực khớp JAR trước clean build dù hash bao gói khác.
""")
features='\n'.join(f"| {x['group']} | {x['n']} | {x['pairedMedianRatio']*100:+.2f}% | {x['meanRatio']*100:+.2f}% | {x['stddevRatio']*100:.2f} điểm % |" for x in a['features'])
write('PHAN_TICH_HIEU_NANG.md',f"""# Phân tích hiệu năng CK07.2

Ngày 19/12/2026. [Excel benchmark](KET_QUA_BENCHMARK.xlsx), [Excel tải](KIEM_THU_CHIU_TAI.xlsx), [8 biểu đồ PNG/SVG](bieu-do).

## Chi phí tính năng

Mỗi cặp tính ON/OFF−1 (mTLS/HTTP−1). Median của tỷ lệ từng cặp khác tỷ lệ của hai median. Có warm-up, đảo thứ tự và giữ mọi đầu ra hash đúng.

| Nhóm | n cặp | Median tỷ lệ | Mean tỷ lệ | SD mẫu |
|---|---:|---:|---:|---:|
{features}

HTTP/mTLS:8MiB,JavaA/B/R thật,RR4workers,recordingOFF,không browser, pool đã warm; không tính ghép nối ban đầu. Hai cụm HTTP/bảo mật tồn tại cùng lúc. Có12 lượt gồm2warm+10đo.

Dashboard/Animation:32MiB,recordingOFF,cùng Chrome process. Dashboard OFF mở about:blank; ON mở ứng dụng. Animation so OFF/normal khi Dashboard mở. Mỗi nhóm2warm+10đo, tổng24 lượt. CPU browser lấy mẫu cây tiến trình, giữ CPU renderer đã kết thúc; RSS browser là tổng lấy mẫu.

Recording: kế thừa CK06-FINAL optimized,20cặp32MiB,activeMillis; [CSV lịch sử](../CK06_FINAL/measurements/recording-pairs.csv). Không phải đo mới bằng wall queue/polling CK07.2. Có6warm+40đo. Không gộp các cấu hình hoặc so thời gian tuyệt đối giữa nhóm.

n5 có biến thiên lớn. Animation âm nhỏ chưa chứng minh tăng tốc hoặc zero overhead. Wall có nhịp queue/polling, không quy toàn chênh lệch cho mật mã,render hoặc SSE.

## Tải JVM thật

20ô cơ sở:1S/1R,2S/1R,3S/1R,3S/2R,5S/5R ×maxFiles1–4, mỗi ô n1. Tối đa10JVM, -Xmx128m/JVM. Mỗi receiver tải256KiB,1MiB,2MiB,4MiB =7,25MiB, Adaptive/4workers,giới hạn1MiB/s/R. Tất cả hoàn thành100% và hash đúng. Ba lượt bổ sung5S/5R,queue4 cũng đạt.

So sánh1nguồn/đa nguồn và1tệp/nhiều tệp dựa các ô cùng hạn tốc. Hạn tốc receiver và nhịp queue chi phối kết quả, không chứng minh nhiều nguồn luôn nhanh hơn. Thêm receiver tăng ngân sách hạn tốc tổng nên goodput tổng tăng không chứng minh mở rộng tuyến tính ngoài LAN.

Có CPU,RSS,thread,connection,handle,heap/GC trước-sau,SQLite+WAL+SHM. Heap cuối không phải peak. CPU tổng gồm khoảng jstat trước phiên. Ba lượt bổ sung có chuỗi jobID/tốc độ;20ô cơ sở chỉ có vector tiến độ, không tự gắn ID. Jain đo tiến độ chuẩn hóa tại mẫu giữa, không phải fairness băng thông dài hạn.

## Bộ đo và điều chỉnh

SSE reader1byte:wall15,990s,backendactive max7,468s. Buffer1024byte:wall8,092s,backendactive max7,290s. n1 mỗi cấu hình, giữ dòng bất lợi. Đây là tối ưu harness, không phải sản phẩm nhanh gấp đôi.

CPU/RSS benchmark đầu đo nhầm Oracle launcher. Đã giữ lịch sử và đo lại105lượt bằng JVM JDK. Không sửa Java/Web,không đánh đổi hash,xác thực,checkpoint hoặc replay để tăng tốc. Clean build và282assertions chọn lọc đạt. Source sản phẩm không đổi nên giữ kết quả soak/646assertions CK07.1, không chạy lại vô ích.

## Tái tạo và giới hạn

Các script scripts/ck072_*.py cần Python,requests,psutil,websockets,Pillow; UI dùng Chrome. Build cần Maven/JDK21+; đo heap/GC cần jstat. Không phụ thuộc runtime Portable. Đọc cấu hình trong script/Excel trước khi chạy; từng nhóm tạo sandbox target riêng và dọn finally. Giữ Dtrống≥8GiB. Không có dữ liệu LAN vật lý hoặc NetBeans GUI mới.

Workbook chứa dữ liệu gốc,công thức và biểu đồ native chỉnh sửa được. Đã render/kiểm tra cached value bằng công cụ; chưa mở trực tiếp Excel GUI. Biểu đồ PNG/SVG dùng lại cho báo cáo được.
""")
print('reports generated')
