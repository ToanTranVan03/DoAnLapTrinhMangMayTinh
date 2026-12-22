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


## Launcher Final: mở ba trang quản trị

Sau Clean and Build, F6 mở Launcher từ source hiện tại. Chọn Loopback khi thử một laptop; bấm **Chạy A / B / R trên máy này**, chờ ba trạng thái sẵn sàng, rồi bấm **Mở tất cả trang quản trị**. Nút chỉ mở các vai trò sẵn sàng thuộc đúng Launcher; không tự bật node, không mở HTTP học tập hay cổng TLS/ghép nối. Có thể mở riêng bằng **Mở quản trị** trên từng thẻ.

Nút bị vô hiệu khi không có vai trò phù hợp; nhấp liên tục trong cùng đợt không tạo thêm yêu cầu trùng. Khi trình duyệt báo lỗi, sao chép URL trong hộp thoại và mở thủ công. Trình duyệt mặc định quyết định tab/cửa sổ; giữ một tab mỗi node để tránh nhiều kết nối SSE cùng nguồn làm yêu cầu HTTP chờ. Không cần đóng hoặc dừng ứng dụng khác.

Kiểm thử tự động component/CLI không thay thế nghiệm thu F6 GUI. Nếu GUI tự động không khả dụng, sinh viên tự xác nhận ba bước F6 → Chạy A/B/R → Mở tất cả, kiểm tra cả thao tác mở riêng, dừng từng node và khởi động lại.

## Phạm vi xác minh FINAL-VERIFY

Clean build dùng JDK 21 và Maven, RunDefault gọi bootstrap chung; kiểm tra CLI, component Swing, Unicode và Java CPU hints được ghi riêng. NetBeans F6 GUI, hộp thoại chọn tệp, Windows Explorer/default association và DPI Windows native vẫn cần thao tác trực tiếp vì kênh desktop tự động không khả dụng. Không dùng kết quả component/headless để thay PASS GUI.

Sau khi pull nhánh `feature/final-project`, chọn **Clean and Build → RunDefault → F6**. Chờ Launcher, chọn Loopback, chạy A/B/R, mở tất cả trang quản trị. Kiểm tra chọn/hủy tệp, đường dẫn có dấu, mở thư mục nhận và mở tệp bằng ứng dụng Windows. Nếu lỗi quyền NTFS xuất hiện, cấp lại quyền chỉ cho thư mục dữ liệu liên quan rồi nhấn Tiếp tục; các khối đã xác minh được giữ lại.
