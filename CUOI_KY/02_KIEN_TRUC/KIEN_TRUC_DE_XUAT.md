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
