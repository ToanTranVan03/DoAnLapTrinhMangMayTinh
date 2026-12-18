# CK04 — Trạng thái, hàng đợi và phục hồi

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Luồng đã triển khai; dừng JVM không phải thử mất điện vật lý.

~~~mermaid
stateDiagram-v2
 [*] --> QUEUED: Manifest hợp lệ và ghi DB
 QUEUED --> DOWNLOADING: Cấp slot
 DOWNLOADING --> WAITING: Không có khối tải được
 WAITING --> DOWNLOADING: Cấp lại slot / nguồn trở lại
 DOWNLOADING --> VERIFYING: Đủ khối
 VERIFYING --> COMPLETED: SHA256 toàn tệp khớp
 VERIFYING --> FAILED: Lỗi ghép / xung đột đích
 DOWNLOADING --> FAILED: Lỗi không thể tiếp tục
 QUEUED --> PAUSED: Người dùng dừng
 DOWNLOADING --> PAUSED: Người dùng dừng
 WAITING --> PAUSED: Người dùng dừng
 PAUSED --> QUEUED: Tiếp tục rõ ràng
 FAILED --> QUEUED: Thử lại rõ ràng
 QUEUED --> CANCELLED: Hủy
 DOWNLOADING --> CANCELLED: Hủy
 WAITING --> CANCELLED: Hủy
 DOWNLOADING --> RECOVERY: Restart, kiểm đĩa
 COMPLETED --> RECOVERY: Đầu ra thiếu / không hợp lệ
 RECOVERY --> QUEUED: Người dùng tiếp tục
 COMPLETED --> [*]: Bỏ khỏi hàng đợi, giữ lịch sử và tệp
~~~

PAUSED/CANCELLED là ý định bền vững, không tự chạy khi restart/nguồn trở lại. RECOVERY chờ Tiếp tục. QUEUED chưa bắt đầu có thể được scheduler cấp lượt sau restart. Worker đang dừng có thể còn running=true ngắn hạn; ý định hủy đã chặn công bố khối mới/chia sẻ phiên đó. WAITING chờ nguồn khác QUEUED chờ slot.

~~~mermaid
flowchart TD
 A[Tick khoảng 500 ms] --> B[Ghi thay đổi SQLite]
 B --> C{DB thành công?}
 C -- Không --> E[Hiện lỗi, không cấp slot mới, giữ checkpoint]
 C -- Có --> D[Đếm worker tệp]
 D --> F[Chọn READY theo aging, priority, position]
 F --> G{Còn slot 1..4?}
 G -- Có --> H[DownloadJob.start kiểm lại đĩa]
 H --> I[Wire.Client tải chunk có xác thực]
 I --> J{Có tiến độ?}
 J -- Không --> K[WAITING trả slot, đặt lịch thử lại]
 J -- Có --> L[Ghi chunk/checkpoint, tiếp tục hoặc verify]
 G -- Không --> A
 K --> A
 L --> A
~~~

~~~mermaid
sequenceDiagram
 participant App
 participant DB as SQLite
 participant Disk as Checkpoint và đĩa
 participant Peer as Nguồn có quyền
 App->>DB: Migration, quick_check, đọc queue
 App->>Disk: Đọc manifest/checkpoint cũ
 App->>Disk: Kiểm độ dài và SHA256 từng chunk
 App->>Disk: Kiểm SHA256 đầu ra nếu có
 Disk-->>App: Chỉ các khối hợp lệ
 App->>DB: Đồng bộ thực tế, giữ priority/order/intent
 Note over App: PAUSED/CANCELLED không tự chạy; RECOVERY chờ người dùng
 App->>Peer: Tiếp tục khi có yêu cầu và còn quyền
 Peer-->>App: Chỉ khối thiếu / hỏng
 App->>Disk: Ghép và kiểm SHA256 toàn tệp
 App->>DB: COMPLETED, thời gian và thống kê
~~~

Checkpoint cũ chưa có DB được nhập một lần, giữ ý định hủy. DB có manifest nhưng thư mục phiên thiếu thì dựng metadata và kiểm đĩa, không lấy received trong DB để đánh dấu khối. Khối mất/hỏng được tải lại. Tệp hoàn tất thiếu chuyển RECOVERY; tệp đích có nội dung khác không tự ghi đè.

Tên bị giới hạn trong downloads, chặn traversal, đường dẫn tuyệt đối, tên thiết bị Windows và symlink đích. Tiền tố SHA tránh cùng tên khác nội dung. Cùng nội dung khác tên gộp phiên; Lưu tên khác giữ bản cũ. Thay thế cần confirm=true, đích vẫn đúng hash đã xác nhận; thay đổi sau đó bị từ chối. Lưu bản khác dùng tệp tạm, kiểm SHA rồi move. Hệ thống tệp không hỗ trợ atomic move có fallback move thường đã được xác nhận.

Sự kiện trong DB là nhật ký ứng dụng, không thay capture Wireshark; snapshot định kỳ đọc cửa sổ log giới hạn, không tuyên bố là audit log không mất sự kiện.
