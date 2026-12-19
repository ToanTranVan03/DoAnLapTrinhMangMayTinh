# CK05 — Kiến trúc lập lịch và điều khiển băng thông

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).

Ngày: 18/12/2026. Phạm vi: LAN Transfer Pro – Nhóm 6; không triển khai CK06.

## Hai quyết định độc lập
**Chọn khối** và **chọn nguồn cho khối** là hai bài toán khác nhau. Rarest-first ưu tiên khối có ít bản sao theo bitmap, không đồng nghĩa chọn nguồn nhanh nhất.
- Round-robin: giữ thứ tự khối và xoay danh sách ứng viên cũ.
- Rarest-first: giữ ChunkPlanner.order/candidates hiện hành, ưu tiên số bản sao; tương thích peer cũ.
- Adaptive: thứ tự khối theo chỉ số; chỉ chọn trong knownHolders có bitmap xác nhận. Peer không cung cấp bitmap dùng hai chế độ cũ.
- SchedulingStrategy tách order/rank. SourcePool chung toàn node, PerformanceTelemetry riêng phiên; không thay thuật toán SHA-256, journal hoặc giao thức.

~~~mermaid
flowchart TD
 Q[Hàng đợi SQLite] --> J[DownloadJob]
 J --> O[SchedulingStrategy chọn khối]
 O --> H[ChunkPlanner: holder đã biết]
 H --> R[Chiến lược xếp nguồn]
 R --> P[SourcePool: quyền, backoff, capacity]
 P --> W[Wire: HTTP hoặc HTTPS mTLS]
 W --> L[Giới hạn theo phiên và toàn node trước mỗi lần đọc]
 L --> S[SHA-256 từng khối]
 S --> C[Checkpoint và journal]
 C --> M[Metrics và lịch sử SQLite]
 C --> F[Ghép tệp, xác minh và lưu đầu ra]
~~~

## Công thức heuristic, không phải AI
EWMA mới = 0,25 × mẫu mới + 0,75 × EWMA cũ.
Điểm thuộc [0,1]:
- 0,35 × v/(v + 4 MiB/s).
- 0,15 × 1/(1 + thời gian phản hồi/100 ms).
- 0,20 × (thành công+1)/(thành công+thất bại+2).
- 0,15 × 1/(1+tác vụ đang chạy).
- 0,05 × 1/(1+độ lệch tương đối EWMA).
- 0,10 × 1/(1+số lỗi liên tiếp).

Chưa có mẫu tốc độ/độ trễ dùng 0,5; không chia cho 0. Đây là trọng số kinh nghiệm, không chứng minh tối ưu.
Thời gian phản hồi tính từ lúc gọi HTTP đến nhận header, gồm kết nối/TLS/xử lý máy chủ; **không phải TCP RTT**.
Tốc độ/độ ổn định quan sát chịu ảnh hưởng giới hạn phía nhận và chi phí xử lý; không đại diện năng lực NIC độc lập.

## Thăm dò, lỗi và giới hạn tải
Mỗi 8 lựa chọn thăm dò holder đủ điều kiện lâu chưa được giao; nguồn chưa từng được giao có cơ hội sớm. Điểm chênh dưới 0,05 được xoay để giảm thiên lệch, không cam kết công bằng thời gian tuyệt đối.
Tối đa 2 yêu cầu khối/nguồn/node. Khi có nhiều tệp hoạt động, tối đa 1/tệp/nguồn; khi chỉ một tệp thì 2. Chính sách bảo thủ có thể chưa tận dụng hết nguồn riêng biệt của từng tệp.
503/429 là bận; lỗi thường backoff tăng từ 250 ms đến 8 s. 404/410 đánh dấu thiếu khối tạm 4 s. 401/403/TLS/chứng thư chặn tự thử tiếp; thao tác tiếp tục/đổi peer/ghép nối đã chấp nhận mới cho thử xác thực lại, backend vẫn kiểm tra đầy đủ.
Không tự hạ HTTPS xuống HTTP, không gán khối cho nguồn không có bitmap xác nhận.
Adaptive cấp việc theo tác vụ vừa hoàn thành; RR/Rarest giữ bounded batches cũ. Vì vậy benchmark Adaptive đo cả thay đổi pipeline, không chỉ công thức điểm.
SourcePool đồng bộ cấp/trả lease; finally trả suất. Hàng đợi flow theo tệp tránh nhiều worker của một tệp chiếm mọi lượt.

## Token bucket
Đọc body tối đa 16 KiB/lần sau khi lấy token theo phiên rồi toàn node. Bucket tối đa min(64 KiB, rate/10), tối thiểu 1 byte. Hoàn token chưa dùng khi EOF; cấu hình mới đánh thức luồng đang chờ. Rate 0 nghĩa không giới hạn.
Giới hạn là mức trần, không cam kết đạt tốc độ đặt. Cửa sổ ngắn có sai số burst/định thời hệ điều hành; cần đối chiếu cửa sổ đo thực thay vì tốc độ tức thời một poll.

## Định nghĩa đo lường
- Throughput payload: byte body HTTP nhận thực, kể cả tải lại; không gồm header/TCP/TLS overhead.
- Goodput: byte khối mới đã xác minh và commit; khối đọc lại từ đĩa không phải mạng.
- Retry bytes: body đọc lại cho chỉ số khối từng thử; không phải mọi byte TCP retransmission.
- Cửa sổ trượt 5 s; peak cửa sổ 1 s chỉ có sau khi đủ thời gian đo.
- Trạng thái RESPONDED là đã quan sát phản hồi, không chứng minh node hiện online.
- assigned có thể gồm lần hủy; hủy không tăng thành công/thất bại. Không ép tổng request khớp bằng số giả.
- Lịch sử cũ thiếu metrics ghi chưa có dữ liệu. Counter phiên và counter tiến trình tách riêng sau restart; điểm SourcePool học lại.
- Trace tối đa 128 sự kiện, bảng nguồn 128, tombstone thiếu khối 2048. Checkpoint vượt ngưỡng metadata chỉ cắt trace tùy chọn và đánh dấu; không cắt journal/accounting.

## Tương thích
SQLite schema 3 nâng lên 4, thêm transfer_metrics JSON hợp lệ trong giao dịch; giữ dữ liệu lịch sử. Checkpoint cũ không có perf.* vẫn đọc được.
FAILED dù đủ khối không có nghĩa dữ liệu mạng sai: đầu ra chưa lưu hợp lệ. Chỉ COMPLETED sau kiểm tra đầu ra; không ghi đè tệp đích khác.

## Mã giả ba chiến lược
~~~text
RoundRobin:
  blocks = missingIndicesInOriginalOrder
  for each bounded batch:
    for block in batch:
      peers = planner.candidates(block, rotatedOffset)
      acquire permitted source lease
      read bounded body, verify hash, commit, release lease

RarestFirst:
  blocks = planner.order(missing) // số holder tăng dần, fallback legacy
  for each bounded batch:
    peers = planner.candidates(block, rotatedOffset)
    acquire permitted source lease
    read, verify, commit, release

Adaptive:
  missing = original index order
  keep at most workers requests in flight
  while missing or inFlight:
    fill free slots:
      holders = planner.knownHolders(block)
      eligible = holders excluding auth denied, backoff and known missing
      rank = score + periodic probe + equivalent-score rotation
      acquire node-wide source lease and per-file source allowance
      submit bounded read, SHA validation, checkpoint commit
    consume completion, update real EWMA/counters and return lease
    if no usable source: retain checkpoint, bounded wait and refresh
~~~
Không tính capacity như quyền truy cập: quyền vẫn phải được Wire/mTLS và backend xác nhận.

## Trình tự một lần chọn nguồn
~~~mermaid
sequenceDiagram
 participant J as DownloadJob
 participant C as ChunkPlanner
 participant P as SourcePool
 participant W as Wire
 participant N as Peer
 participant D as Checkpoint
 J->>C: Holder cho chỉ số khối
 C-->>J: Bitmap đã quan sát
 J->>P: Xếp hạng và xin lease
 P-->>J: Nguồn đủ điều kiện + lý do
 J->>W: chunk + observer + limiter
 W->>N: HTTP hoặc HTTPS/mTLS request
 N-->>W: Header và body thật
 W-->>J: Callback thời gian/byte và body
 J->>J: SHA-256 từng khối
 alt Hợp lệ
 J->>D: Commit chunk + journal
 J->>P: VALID và trả lease
 else Lỗi
 J->>P: Phân loại lỗi, backoff/auth gate, trả lease
 end
~~~

## Dữ liệu chuẩn bị CK06
performance.decisions là ring sự kiện có time, kind, source, fileId, chunk, reason. REQUEST ghi thời điểm giao, VALID sau hash/commit, INVALID/AUTH/TIMEOUT/BUSY/IO ghi kết quả thực. NO_ELIGIBLE_SOURCE chỉ có nghĩa không có holder đủ điều kiện ở thời điểm chọn, không khẳng định máy đã tắt.
Failover có counter và chuỗi request thực; recovery nằm journal/events và chunkBins.restored. Không biến một poll im lặng thành sự kiện mất kết nối. CK06 phải phối hợp timestamp/counter hiện hành với phạm vi quan sát và không coi ring hữu hạn là lịch sử đầy đủ.

### Đọc đúng cửa sổ và lịch sử
Goodput ghi ở thời điểm khối được SHA-256/commit, body bytes ghi khi đọc; vì độ trễ giữa đọc và commit, một cửa sổ ngắn có thể có goodput lớn hơn throughput. Không suy ra hệ thống tạo thêm dữ liệu; kiểm tra tổng byte/counter và hash cuối.
Goodput trung bình trong chi tiết lịch sử chỉ dùng validBytes từ metrics đã thu thập / activeMillis; thiếu metrics thì chưa có dữ liệu. Thẻ lịch sử cũ ghi TB tiến độ (received / activeMillis), không gọi là tốc độ mạng độc lập. Số liệu checkpoint cũ chỉ là phạm vi quan sát còn lại, không tái tạo lịch sử thiếu.
TLS bị reset có SocketException/EOFException/timeout bên trong được phân loại lỗi vận chuyển có thể retry; CertificateException/AuthFailure/SSLPeerUnverifiedException vẫn là AUTH. TLS failure không có bằng chứng lỗi vận chuyển giữ fail-closed. Không thay cơ chế kiểm tra chứng thư hoặc mTLS.

### Giới hạn quan sát phía nguồn giả lập
Số handler còn trong vùng phục vụ của Python có thể bao gồm thời gian sleep điều tốc sau byte cuối. Receiver đã nhận đủ có thể trả lease trước khi handler đó thoát; số handler không đồng nhất với số request đang chiếm lease ở client. Benchmark cuối lưu cả sourceActiveTasks từ receiver, observedMaxSourceActiveTasks và maxActiveHandlerSections của emulator; không sửa hoặc ép số handler thành2. Counter/trace checkpoint tùy chọn khôi phục tối đa32 nguồn mỗi phiên; thống kê nguồn/journal chính vẫn là lớp riêng, không tự suy diễn phần metrics thiếu.
