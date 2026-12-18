# CK05 — Báo cáo triển khai và kiểm chứng

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).

Ngày 18/12/2026. LAN Transfer Pro – Nhóm 6. Branch feature/final-project. Không commit/push, không triển khai CK06.

## Kết quả
Đã tích hợp Adaptive theo EWMA/độ tin cậy/tải, tách chọn khối và chọn nguồn, SourcePool chung nhiều file; giữ RR/Rarest, HTTP học tập và HTTPS/mTLS. Giới hạn băng thông đọc streaming16KiB, công bằng theo file flow; thay đổi giới hạn trực tiếp. Thêm trang Hiệu năng và biểu đồ thật, quyết định hữu hạn; chi tiết lịch sử có cấu trúc, JSON kỹ thuật riêng, SVG và menu hàng đợi gọn.

## Lỗi CK04 và sửa chữa
FAILED100% được tái hiện bằng tệp đích thử nghiệm khác nội dung: nhận đủ khối nhưng không lưu được đầu ra, không phải mất chunk. Backend giữ tệp đích, trả phase/outputVerified; UI phân biệt tỷ lệ khối và thành công đầu ra. Test tự động và ảnh FAILED xác nhận.
Sửa SVG biểu đồ bị CSS icon thu nhỏ, thêm kiểm tra kích thước đọc được và nhiều mẫu thời gian thật. Sửa gộp EWMA để nguồn có mẫu không bị phiên chưa có mẫu che mất; thiếu dữ liệu không dựng số. Byte đọc đĩa không tính vào tốc độ mạng.
Sửa phân loại TLS: SocketException/EOF/timeout bên trong TLS là lỗi vận chuyển có backoff; lỗi chứng thư/pin/quyền vẫn chặn. Thực nghiệm kill đúng JVM nguồn thử rồi bật lại cho máy nhận tự hoàn tất, không nhấn Resume/reset quyền.

## Kiểm thử thực tế
| Nhóm | Kết quả | Phạm vi |
|---|---:|---|
| Java (526 cũ +57 CK05) | 583/583 | build.ps1 trước TLS:578; Maven cuối583 |
| CK02 tích hợp | 3 nhóm PASS | CK02 LIVE PASS sources {'http://127.0.0.1:51998': 6, 'http://127.0.0.1:51999': 6} restored 4 sha256 f5bea278349fe4a2122fc9033bc16a747b5103e3f7402fb7be9bf3d218ceccf1 |
| Core CK04 | 66 PASS | 3 JVM, queue/history/crash/SQLite/browser |
| UI CK05 (giữ9 kiểm tra cũ) | 22 PASS | sáng/tối,1366/1920,FAILED,history,benchmark thật,console |
| mTLS/runtime | 8 PASS | thu hồi giữa2file, recovery khối thiếu, integrity |
| CK03.2 tương thích | 51 PASS | J-PAKE,TTL/lock thật,TLS1.3,UDP,HTTP |
| Nguồn mTLS bị kill/trở lại | 5 PASS | tự tải tiếp không reset quyền/không downgrade |
| Cửa sổ băng thông | 118 PASS | không cộng lẫn với assertions Java |
| Benchmark bản cuối | 150/150 | B01–B10 ×3 thuật toán ×5; thêm3 warmup |

Không cộng các loại assertions/cửa sổ/kịch bản thành một tổng ca giả. [Manifest xác minh](evidence/final-validation.json), [log](evidence/validation), [ma trận](KET_QUA_BENCHMARK.md). JAR cuối SHA-256: e14e8c70822c8a3880bf2e306e02f074da24e44a3b8655b961afba29f87cbad5.
Maven biên dịch release21; chạy CLI, không khẳng định NetBeans F6. Maven583 và mTLS/runtime được chạy trước sửa riêng kích thước SVG; byte Java class cuối được đối chiếu khớp java-regression-build.json. UI cuối và150 benchmark dùng đúng JAR cuối. Không tuyên bố mọi lượt trước đó trùng từng byte JAR. Ảnh lấy Chrome headless thật và dữ liệu backend thật.
Capture Wireshark loopback mới có UDP/HTTP/TCP handshake/TLS1.3; raw capture giữ riêng ignored, không thay minh chứng giữa kỳ. Không suy ra LAN vật lý.

## Benchmark và lựa chọn
Xem [bảng median/mean/SD, CSV, JSON và biểu đồ](KET_QUA_BENCHMARK.md). Cả150 lượt cuối dùng đúng JAR trên, cùng fixture/limit/chunk/workers/auth và seed; warmup tách riêng.
RR phù hợp nguồn gần tương đương và cần cơ chế đơn giản. Rarest-first phù hợp bitmap có khối hiếm. Adaptive cần đánh giá theo workload dị biệt; không luôn thắng, không phải AI và không cam kết tối ưu. Không ép50/50.
Giữ hai ma trận thăm dò150 lượt trong evidence/benchmark_initial và evidence/benchmark_before_tls_transport. Lượt quan sát tiếp theo dừng sau70 dòng (69PASS,1FAIL phép đo B08) được giữ nguyên ở evidence/benchmark_nonatomic_observer; không trộn vào thống kê bản cuối.

## Thay đổi mã so với bản sao tối thiểu CK05
- [build.ps1](../../build.ps1)
- [pom.xml](../../pom.xml)
- [.gitignore](../../.gitignore)
- [BandwidthLimiter.java](../../src/main/java/vn/doan/laptrinhmang/BandwidthLimiter.java)
- [ChunkPlanner.java](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)
- [DownloadJob.java](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)
- [LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java)
- [TransferPolicy.java](../../src/main/java/vn/doan/laptrinhmang/TransferPolicy.java)
- [TransferStore.java](../../src/main/java/vn/doan/laptrinhmang/TransferStore.java)
- [Wire.java](../../src/main/java/vn/doan/laptrinhmang/Wire.java)
- [index.html](../../src/main/resources/web/index.html)
- [QueueStoreTest.java](../../src/test/java/vn/doan/laptrinhmang/QueueStoreTest.java)
- [SourceMetrics.java](../../src/main/java/vn/doan/laptrinhmang/SourceMetrics.java)
- [SourcePool.java](../../src/main/java/vn/doan/laptrinhmang/SourcePool.java)
- [SchedulingStrategy.java](../../src/main/java/vn/doan/laptrinhmang/SchedulingStrategy.java)
- [PerformanceTelemetry.java](../../src/main/java/vn/doan/laptrinhmang/PerformanceTelemetry.java)
- [AdaptiveSchedulingTest.java](../../src/test/java/vn/doan/laptrinhmang/AdaptiveSchedulingTest.java)
- [ck05_analyze.py](../../scripts/ck05_analyze.py)
- [ck05_bandwidth_acceptance.py](../../scripts/ck05_bandwidth_acceptance.py)
- [ck05_benchmark.py](../../scripts/ck05_benchmark.py)
- [ck05_secure_acceptance.py](../../scripts/ck05_secure_acceptance.py)
- [ck05_tls_return_acceptance.py](../../scripts/ck05_tls_return_acceptance.py)
- [ck05_ui_acceptance.py](../../scripts/ck05_ui_acceptance.py)
Các thay đổi CK03.2/CK04 và tài liệu xóa có từ trước vẫn giữ cục bộ, không nhận là thay đổi CK05. QueueStoreTest chỉ cập nhật kỳ vọng schema3→4; kiểm thử migration v3 bảo toàn phiên được bổ sung, không bỏ assertion cũ. Tài liệu cập nhật riêng: CUOI_KY/CK05/*.md, PROJECT_STATUS.md, README.md, CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN_V2.md, CUOI_KY/02_KIEN_TRUC/KIEN_TRUC_DE_XUAT.md và docs/progress/PROMPT_CK05_ADAPTIVE_BENCHMARK.md.

### Sửa thống kê active đồng thời
B08 từng bị công cụ báo3 trong khi cap2: cộng counter từng job chụp tuần tự, có chuyển giao lease giữa hai thời điểm nên phép cộng không phải snapshot đồng thời. Unit tái hiện hai quan sát2 và1 tạo tổng3 khi pool thực chỉ1; không tăng cap hoặc ép số.
Đã thêm SourcePool.snapshot dưới cùng khóa cấp/trả lease, trả qua /api/performance.sources; UI và benchmark dùng snapshot node thay vì cộng active của job. Giữ nguyên70 dòng/lượt lỗi, chạy lại đủ150 trên JAR sửa này.

## Dữ liệu, dung lượng và bảo toàn
Chỉ sao lưu tối thiểu tại .build/ck05-source-before; không full backup/worktree/ZIP/Portable/Office. Tái sử dụng một runtime thử, đã dọn sau xác minh. [Nhật ký dọn](evidence/cleanup.json): giải phóng 4.47GiB dữ liệu thử tạm; còn 11.32GiB trên D, so với 11.44GiB trước CK05.
main và tag giữa kỳ giữ f601af770b0eb4b214b64efda3448f784053cc38; ZIP CK03.2 hash không đổi; FINAL_V4, dữ liệu demo và minh chứng lịch sử không sửa. Không stage/commit/push; Git còn thay đổi cũ và CK05.

## Sự cố được giữ lại
- CK02 lần đầu bị nhiễu danh sách do chạy đồng thời UI. Đã chạy riêng thành công; log diagnostics giữ nguyên.
- Bài đo bandwidth ban đầu tham chiếu sai trường API; sửa test dùng chunkBins.restored, không sửa số liệu backend; giữ log gốc.
- Bộ giới hạn đầu đạt thấp hơn mức trần, sửa nhịp đợi và bucket rồi đo lại, giữ ma trận cũ.
- Guard runtime từng dừng bước chuẩn bị do bắt chuỗi đường dẫn quá rộng; kiểm tra lại không có JVM dùng probe, thu hẹp theo executable; không dừng tiến trình lạ.

## Tài liệu và bước tiếp
[Kiến trúc, công thức, EWMA, mã giả, sơ đồ](KIEN_TRUC_VA_THUAT_TOAN.md) · [API/migration](API_VA_MIGRATION.md) · [giao thức và24 câu phản biện](GIAO_THUC_VA_PHAN_BIEN.md) · [demo/giới hạn](HUONG_DAN_DEMO_VA_GIOI_HAN.md).
[Ảnh tổng hợp](evidence/ui/Tong_hop.png), [sáng1366](evidence/ui/Performance_1366_Light.png), [tối1366](evidence/ui/Performance_1366_Dark.png), [lịch sử](evidence/ui/14_History_Detail.png), [FAILED](evidence/ui/13_FAILED.png), [benchmark](evidence/ui/15_Benchmark_Imported.png).
Đủ nền tảng dữ liệu để bắt đầu thiết kế CK06; chưa triển khai CK06. Cần tự kiểm tra NetBeans GUI/F6, máy chiếu và LAN nhiều máy; điểm số là heuristic, trace hữu hạn, bitmap cũ dùng chế độ legacy, benchmark nguồn Python HTTP loopback không đại diện tốc độ mTLS/LAN vật lý.
