# Quyết định công nghệ đề xuất

| Công nghệ | Lợi ích, chi phí và rủi ro | Mốc quyết định |
|---|---|---|
| Java 21 | Giữ mức biên dịch 21 và virtual threads. Chi phí thấp, kiểm tra trên runtime đóng gói và JDK dùng bởi F6. | CK01 và tuần 8 |
| Maven, NetBeans | Giữ profile RunSourceA/B/ReceiverR và RunDefault, cấu hình exec có UTF-8. Đối chiếu Maven với build.ps1 mỗi khi thêm dependency, nhất là JDBC. | Tuần 1–4 |
| SQLite | Phù hợp lịch sử cục bộ và hàng đợi. Thêm JDBC tăng dung lượng và cần migration, giao dịch, kiểm tra DLL Windows. Một writer và kết nối đọc ngắn. Giữ khối lớn trên đĩa. | Thử nhỏ tuần 3, quyết định tuần 4 |
| Server-Sent Events | Ưu tiên luồng trạng thái một chiều từ node đến Web. Giữ POST cho lệnh. Cần xử lý reconnect, snapshot, bộ đệm hữu hạn và client chậm. | Tuần 6 |
| WebSocket | Hữu ích khi cả hai chiều cần tương tác liên tục. Tăng chi phí thư viện, vòng đời kết nối và kiểm thử trên HTTP server hiện tại. Chỉ xét nếu SSE không đạt yêu cầu đo được. | Dự phòng |
| HTML, CSS, JavaScript | Giữ giao diện hiện tại và tài nguyên offline. Tách hàm trạng thái, hiển thị, gọi API thành module theo từng thay đổi; kiểm tra đóng gói resource. | Tuần 2–6 |
| React, TypeScript, Tailwind CSS | React có lợi khi nhiều màn hình dùng chung trạng thái; TypeScript giảm nhầm kiểu API; Tailwind thống nhất style. Đổi cả ba đòi toolchain Node và kiểm tra lại theme, CSP, F6. Có thể áp dụng kiểm tra kiểu từng phần sau khi ổn định API. | Hoãn chuyển toàn bộ trong tám tuần |
| jlink, jpackage | jlink tạo runtime kèm java.desktop cho hộp thoại và các module cần cho HTTP, TLS, SQLite. jpackage thuận tiện tạo app-image/installer. Kiểm tra điều kiện đóng gói và chạy máy sạch; giữ ZIP portable làm phương án dự phòng. | Tuần 8 |
| UDP Discovery, mDNS | Giữ UDP riêng với phiên bản bản tin và nhập IP tay. mDNS hỗ trợ tìm dịch vụ chuẩn nhưng thêm thư viện, multicast và khác biệt card mạng. Chỉ thử tùy chọn sau khi UDP đạt nghiệm thu. | Tuần 2 |
| TLS, mTLS | Tái dùng TLS bảo vệ kênh. mTLS phù hợp thiết bị được quản lý có chứng thư. Ghép nối và quyền chia sẻ vẫn cần chính sách ứng dụng, lưu tin cậy và thu hồi. Tránh phát tán khóa dùng chung cho mọi máy. | Tuần 3, 7 |
