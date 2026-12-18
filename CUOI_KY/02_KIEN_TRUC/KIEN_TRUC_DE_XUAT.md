# Kiến trúc cuối kỳ dự kiến

Giữ LanNode làm điểm vào tương thích và tách từng trách nhiệm qua interface nhỏ. Chỉ chuyển một đường gọi mỗi lần, chạy hồi quy rồi mới mở đường gọi mới.

```mermaid
flowchart LR
 Web[Web quản trị] <-->|Snapshot và SSE| API[API cục bộ]
 API --> DEV[Danh bạ thiết bị và TTL]
 UDP[UDP Discovery tương thích] --> DEV
 API --> PAIR[Ghép nối và quyền]
 PEER[Peer API] --> PAIR
 API --> Q[Hàng đợi và duyệt yêu cầu]
 Q --> JOB[DownloadJob hiện tại]
 JOB --> SCH[Round-robin / rarest / adaptive]
 SCH --> W[Wire.Client]
 JOB --> DISK[Khối và checkpoint]
 Q --> DB[(SQLite lịch sử và hàng đợi)]
 PAIR --> DB
 JOB --> EVT[Sự kiện trạng thái]
 DEV --> EVT
 EVT --> API
```

Tuần 2 tách registry khỏi listener, giữ nonce và đường nhập IP. Dùng deviceId bền và instanceId theo lần chạy; lastSeen là quan sát có thời hạn. Tuần 3 thực thi quyền ở đầu phục vụ dữ liệu, ràng buộc yêu cầu vào thiết bị và tệp, kiểm lại trước khi mở khối. Quản trị luôn cục bộ.

Tuần 4 lưu metadata hàng đợi, quyền và lịch sử trong SQLite, dùng migration đánh phiên bản. Giữ cơ chế kiểm tra đĩa làm căn cứ cho khối hợp lệ. Sau restart, tải metadata, kiểm nguồn dữ liệu trên đĩa rồi đồng bộ tiến độ. Xử lý trùng tên theo chính sách người nhận, giữ liên hệ với ID nội dung. Tuần 5 đặt các lịch tải sau cùng một giao diện chọn khối/ứng viên; cho phép cấu hình quay về round-robin. Tuần 6 phát sự kiện khi trạng thái thay đổi, có snapshot khi trình duyệt mất sự kiện.

Thiết kế này hướng tới nhiều thiết bị độc lập. Mỗi nút quản lý dữ liệu và quyền riêng. Hàng đợi giới hạn số phiên và tổng I/O. Cần benchmark tải tổng, công bằng giữa phiên, thời gian chờ và mức dùng bộ nhớ trước khi nâng giới hạn.

## Ràng buộc kế thừa giao thức CK03.2–CK08

Giữ các lớp giao thức giữa kỳ để tiếp tục thuyết trình và thực nghiệm. Chế độ HTTP học tập được chọn rõ ràng, dùng kho dữ liệu mẫu riêng và bind loopback mặc định. Chế độ bảo mật tự tạo khóa riêng theo node, dùng J-PAKE xác thực cấp tin cậy ban đầu, rồi truyền dữ liệu qua HTTPS/TLS và mTLS. Kênh bootstrap J-PAKE chỉ chứa chứng minh công khai và chứng thư, không phục vụ tệp hoặc gửi mã 6 số dưới dạng rõ. Trang quản trị của chế độ tự động ở loopback riêng; nó chuyển tiếp tới backend mTLS có kiểm chứng chứng thư.

UDP, TCP/bắt tay ba bước, HTTP, HTTPS/TLS 1.3/mTLS, SHA-256, Manifest/Availability Bitmap, round-robin/rarest-first, đa luồng, checkpoint/retry/failover/recovery và Wireshark tiếp tục là nội dung nghiệm thu CK04–CK08. Chế độ bảo mật từ chối khi xác thực thất bại, không chuyển sang HTTP. Ghi riêng thực nghiệm một máy và LAN vật lý, chỉ dùng số liệu đã quan sát.


## Hiện thực CK04 — SQLite và hàng đợi

Đã tách TransferStore, TransferQueue và TransferApi. SQLite mỗi node lưu metadata; checkpoint/chunk SHA-256 vẫn là căn cứ phục hồi. Schema có migration 1→2→3 và thời điểm bắt đầu thực, không suy diễn timestamp cũ. Không di chuyển khóa/pin/quyền CK03.2 vào bảng metadata để tránh thay đổi căn cứ xác thực. Xem [ERD và kiến trúc](../CK04/KIEN_TRUC_SQLITE.md), [trạng thái/phục hồi](../CK04/TRANG_THAI_VA_PHUC_HOI.md), [API](../CK04/API_CK04.md).


<!-- CK05 CURRENT -->
## Hiện thực CK05
SchedulingStrategy tách chọn khối/nguồn; SourceMetrics EWMA, SourcePool chung và PerformanceTelemetry hữu hạn. SQLite schema4 lưu snapshot JSON hợp lệ, checkpoint/journal vẫn xác minh đĩa. [Công thức và sơ đồ](../CK05/KIEN_TRUC_VA_THUAT_TOAN.md) · [API](../CK05/API_VA_MIGRATION.md). Giữ toàn bộ các lớp giao thức giữa kỳ và xác thực, không tự hạ HTTPS. CK06 chưa thực hiện.
