# Phạm vi kỹ thuật dùng khởi tạo ma trận QA CK07.3.6

Đây là đặc tả kỹ thuật công khai, không phải hội thoại hoặc tệp yêu cầu riêng. `scripts/ck0736_run.py setup` dùng mặc định tệp này; có thể chỉ định đặc tả khác bằng LAN_TRANSFER_TEST_REQUIREMENTS. Build ứng dụng không phụ thuộc script ma trận lịch sử.

- Biên dịch Java và Web từ source Git, không dùng JAR ứng dụng cũ.
- Giữ NetBeans F6 qua DesktopMain và nguồn Launcher Swing.
- Khởi động và dừng đúng các node do Launcher quản lý.
- Giữ quản trị cục bộ, token, Origin và Sec-Fetch-Site.
- Phát hiện thiết bị bằng UDP và ghép nối xác thực.
- Truyền đa nguồn qua HTTPS/mTLS, kiểm SHA-256 độc lập.
- Giữ Round-robin, Rarest-first và Adaptive.
- Quan sát failover, WAITING, checkpoint và recovery.
- Kiểm thử Live Network, Protocol Lab và Guided Demo.
- Kiểm thử Recording, Replay phân trang và bản ghi lớn.
- Kiểm tra Unicode, khoảng trắng và bố cục sáng/tối.
- Giữ rõ PASS/FAIL/BLOCKED/NOT RUN cùng receipt thật.
- Giới hạn dữ liệu tạm, dùng runtime chung và dọn sandbox đã kết thúc.

Trong shallow/single-branch clone, main/tag có thể không được fetch; ma trận ghi null thay vì tự tạo/chuyển refs. Kiểm nghiệm Git chính thức phải đối chiếu refs thực tế ở repository nguồn.
