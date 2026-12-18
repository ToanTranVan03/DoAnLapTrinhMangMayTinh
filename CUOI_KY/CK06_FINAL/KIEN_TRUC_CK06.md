# Kiến trúc CK06
Ngày 18/12/2026. LAN Transfer Pro – Nhóm6 – HUTECH.

~~~mermaid
flowchart LR
 J[DownloadJob / scheduler / checkpoint] --> B[RealtimeEvents]
 N[LanNode / Discovery / DTO allowlist] --> B
 B -->|SSE local có token| W[Live Dashboard / Network Animation]
 B -->|opt-in / queue256| A[SessionArchive worker]
 A --> D[(SQLite replay)]
 D -->|GET chỉ đọc| R[Session Replay]
 L[12 Protocol Lab] --> C[Canvas/SVG]
 W --> C
 R --> C
 L --> G[Guided Demo20chương]
 D -->|archive đã chọn| G
~~~

## CK06.1
Dashboard và SSE có X-Lan-Token, guard loopback/Host/Origin, heartbeat, epoch/Last-Event-ID/resync. Slot8/client queue32/ring512 tối đa2MiB. Counter từ snapshot, không cộng từ sprite. Gateway mTLS giữ stream trên15s nhưng vẫn kiểm chứng chứng thư và giới hạn slot.

## CK06.2
Network Animation dùng sự kiện thật; sprite tối đa48, gộp/bỏ animation không thay counter. Rời trang/ẩn tab dừng RAF/timer. Mười hai bài UDP, TCP, HTTP, TLS, mTLS, J-PAKE, manifest/bitmap, RR, Rarest, Adaptive, SHA-256 và Recovery tách hoàn toàn khỏi Live.

## CK06.3
Ghi phiên opt-in theo job, SQLite riêng session-replay.db; không dùng SSE ring làm archive. Frame ID duy nhất/thứ tự/thời gian logic/snapshot định kỳ, quota20.000frame,64KiB/frame, tổng payload32MiB;24phiên/30ngày theo chính sách start/prune. Replay có seek snapshot trước mốc, pause/tốc độ/mốc/chi tiết, không gọi API truyền. Crash/overflow đánh dấu gap, không dựng dữ liệu bù. Không lưu body, tên/path cá nhân, credential hoặc khóa.

## CK06.4
TCP có đúng3thông điệp, ESTABLISHED là trạng thái. HTTP đủ cặp request/response; TLS/mTLS tách message và xử lý nội bộ; J-PAKE exchange khác MAC confirmation. Alias mới lưu bền theo phiên/route và deviceId quan sát, instanceId thay không tự thành thiết bị mới. Không gộp route khác vì UUID tự khai báo. Không có bằng chứng thì chỉ gọi nguồn logic; quyền vẫn do backend mật mã quyết định. Counter lũy kế tách process. Archive cũ không đủ mapping được giữ nguyên/cảnh báo.

Guided20chương có nhãn kiến thức, riêng chương19 đọc archive thật được chọn. Không POST queue/download/stop. Fullscreen, sáng/tối và1366×768/1920×1080. Mọi giao thức giữa kỳ và CK01–CK05 giữ nguyên: UDP/TCP/HTTP học tập, HTTPS/TLS/mTLS/J-PAKE, manifest/bitmap, ba scheduler, đa luồng, SHA-256/retry/failover/checkpoint/recovery và khả năng Wireshark. Không hạ HTTPS hoặc nới CSP.

## CK06-FINAL
Một JDBC connection thuộc worker thay mở/đặt PRAGMA từng frame; lease rollback khi lỗi, đóng ở executor termination. Vẫn một transaction/frame và synchronous FULL; không batching hay giảm nhịp snapshot để đổi độ bền lấy tốc độ. Test mới kiểm FULL/autoCommit/rollback/gap/đóng file. Tài nguyên frontend giữ byte-identical với JAR CK06.4 đã duyệt.

API quản trị: GET /api/dashboard, /api/events, /api/replay, /api/replay/frames?id=...; POST /api/replay/start(job), /stop, /delete(id). POST Replay bắt buộc Origin; token không đặt trên URL. Không endpoint Replay thực thi tải tệp.
