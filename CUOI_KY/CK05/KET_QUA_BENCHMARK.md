# CK05 — Kết quả benchmark thực tế

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).

Ngày 18/12/2026.

Phạm vi: one laptop: controlled Python source emulators + independent Java receiver JVM per run; isolated HTTP, not physical LAN or secure-mode throughput

Seed 20261218. JAR SHA-256: e14e8c70822c8a3880bf2e306e02f074da24e44a3b8655b961afba29f87cbad5

**150/150 lượt thành công**, ngoài 3 warmup. Mean/median tính lượt thành công, không xóa lượt lỗi khỏi raw JSONL.

| Ca | RR median (s) | Rarest median (s) | Adaptive median (s) | Adaptive so RR | Lỗi RR/RF/A |
|---|---:|---:|---:|---:|---|
| B01 | 0.750 | 0.760 | 0.818 | -9.0% | 0/0/0 |
| B02 | 1.498 | 1.507 | 1.004 | +33.0% | 0/0/0 |
| B03 | 1.247 | 1.255 | 0.868 | +30.4% | 0/0/0 |
| B04 | 0.807 | 0.811 | 0.870 | -7.8% | 0/0/0 |
| B05 | 6.680 | 6.710 | 6.706 | -0.4% | 0/0/0 |
| B06 | 3.152 | 0.811 | 0.808 | +74.4% | 0/0/0 |
| B07 | 1.943 | 1.930 | 1.306 | +32.8% | 0/0/0 |
| B08 | 0.784 | 0.734 | 0.741 | +5.5% | 0/0/0 |
| B09 | 4.551 | 4.534 | 4.521 | +0.7% | 0/0/0 |
| B10 | 3.448 | 3.445 | 3.448 | -0.0% | 0/0/0 |

Dấu dương nghĩa median Adaptive nhanh hơn RR. Dấu âm là chậm hơn; không suy nguyên nhân chỉ từ tổng thời gian.

## Điều kiện
- 8 MiB, chunk1MiB; B08 bốn tệp2MiB+1byte. 4worker/file, source cap2/node; cap1/file/source khi nhiều file. Không giới hạn trừ B09=2048KiB/s.
- Mỗi lượt receiver JVM, checkpoint/kho mới. Cùng nội dung/hash, nguồn, giới hạn, HTTP auth. Warmup làm nóng OS/fixture, không phải JIT của cùng JVM.
- Xáo150 lượt theo seed. Không chạy hồi quy nặng cùng ma trận cuối; không có CPU/network isolation cấp OS.
- B06 bitmap khác nhau thật nên Rarest đổi thứ tự khối; các ca khác index order. Adaptive completion-driven, RR/Rarest giữ batch. So sánh toàn bộ cách điều phối, không riêng công thức điểm.
- B04/05/10 tạo HTTP503 ở chunk endpoint; metadata vẫn sống. Không phải mất điện/rút cáp. B05 A trở lại sau1,2s; B10 cả hai503 trong0,7s rồi A trở lại.
- recoverySeconds là từ lỗi đầu đến khi nguồn emulator ghi xong body thành công đầu, không phải SLA LAN.
- Delay/rate chi tiết trong results.json/config và script benchmark. Rate emulator áp dụng từng response body, không mô phỏng trần NIC tổng hợp của máy nguồn.

## Nhận xét
Adaptive thắng median: B02, B03, B06, B07, B08, B09.
Adaptive không thắng median: B01, B04, B05, B10.
Chi phí lấy mẫu, chấm điểm và lease có thể bất lợi khi nguồn tương đương/tệp nhỏ; chưa profile riêng nên không quy mọi chênh lệch cho overhead. Xem cả độ lệch chuẩn và từng lượt.
SourcePool cap2 được đối chiếu bằng activeTasks ở receiver; maxActiveHandlerSections tại emulator gồm cả sleep sau byte cuối và giai đoạn thu hồi handler, nên có thể lớn hơn2 mà không đồng nghĩa receiver vượt lease.
Rate là trần, tốc độ thực có thể thấp hơn. CPU/RSS chỉ receiver, không gồm Python nguồn. diskBytes là dung lượng kho cuối lượt, không phải tổng write amplification.

## Giữ dữ liệu bất lợi
150 lượt đầu nằm evidence/benchmark_initial; sau sửa token bucket và chia suất theo file đã chạy lại150 lượt, không gộp phiên bản vào cùng thống kê.
Lượt đo cap nối tiếp bị dừng sau70 dòng (69PASS,1FAIL phép đo B08) giữ tại evidence/benchmark_nonatomic_observer; đã sửa API/UI/observer dùng snapshot nguồn toàn node dưới khóa và chạy lại đủ150.
CK02 lần đầu bị nhiễu discovery do chạy cùng UI; chạy lại riêng thành công. Bài bandwidth ban đầu dùng nhầm trường recoveredChunks; sửa dùng chunkBins.restored và giữ log diagnostics. Không tính lỗi công cụ thành lỗi truyền dữ liệu.

## Dữ liệu
[CSV tổng hợp](ket-qua/summary.csv) · CSV từng lượt (cục bộ: evidence/benchmark/runs.csv) · Nguồn (cục bộ: evidence/benchmark/source-observations.csv) · SHA-256 (cục bộ: evidence/benchmark/sha256.csv) · Chuỗi thời gian (cục bộ: evidence/benchmark/timeseries.csv) · JSON (cục bộ: evidence/benchmark/results.json) · JSONL (cục bộ: evidence/benchmark/runs.jsonl)
![Thời gian](ket-qua/01_completion.png)
![Tài nguyên](ket-qua/02_resource_goodput.png)
