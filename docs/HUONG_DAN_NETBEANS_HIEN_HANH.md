# Mở source mới từ GitHub bằng NetBeans

Cần Windows, JDK21+ đầy đủ và Maven; lần build đầu cần Internet tải dependency. Không cần khóa, database, target hoặc Portable từ máy cũ.

1. Clone nhánh `feature/final-project` theo README. Không clone main để thay cho nhánh cuối kỳ.
2. NetBeans22 → File → Open Project → chọn thư mục chứa pom.xml; xác nhận Maven project.
3. Properties → Build → Compile → Java Platform: JDK21/22 đầy đủ. Source encoding UTF-8.
4. Clean and Build; Maven chạy suite Java có bộ đếm assertions riêng. Chờ BUILD SUCCESS.
5. Chọn RunDefault trên thanh cấu hình, F6. Bootstrap chung gọi DesktopMain, biên dịch Launcher từ tools/portable-final/Launcher.java vào target/desktop-classes và mở Launcher; không tự khởi động node.
6. Chọn Loopback, chạy A/B/R rồi Mở quản trị. Các node có dữ liệu riêng ở target/desktop/data/A,B,R. Không dùng chung thư mục dữ liệu giữa hai node.
7. Chế độ LAN riêng dùng địa chỉ IPv4 của card mạng. Chỉ mở Web quản trị bằng localhost trên chính máy; peer dùng HTTPS và ghép nối trước khi chia sẻ.
8. HTTP học tập là nút riêng; không thay thế chế độ bảo mật và không dùng dữ liệu cá nhân khi bắt gói.
9. Dừng bằng nút Dừng/Dừng tất cả của Launcher. Không dùng taskkill toàn bộ Java. Nếu cổng bận, kiểm tra tiến trình sở hữu trước; không tự dừng ứng dụng khác.

RunSourceA/B/ReceiverR là profile tương thích cũ; ID không có khoảng trắng. RunDefault là luồng khuyến nghị. Working directory là thư mục project; không nhập lại đường dẫn D cố định vào profile.

Launcher hỗ trợ đường dẫn có dấu/khoảng trắng qua bootstrap junction ASCII có kiểm tra owner/đích; không sao chép khóa/runtime từ máy khác. Nếu thiếu JDK, đặt JAVA_HOME trỏ JDK đầy đủ rồi mở lại NetBeans; không trỏ JRE tối giản.

Hồi quy CLI/component/Chrome headless khác nghiệm thu GUI trực tiếp. Người dùng báo đã chạy F6 và A/B/R; bộ tự động chưa quan sát NetBeans GUI vì kênh desktop không khả dụng. LAN nhiều laptop cần kiểm tra riêng, đặc biệt Firewall và Wi-Fi cô lập thiết bị; không tự tắt bảo mật Windows.
