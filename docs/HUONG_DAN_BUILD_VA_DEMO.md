# Build và vận hành LAN Transfer Pro – Nhóm 6

Cần Windows, JDK 21+ đầy đủ và Maven. Clone nhánh `feature/final-project`; từ thư mục có `pom.xml` chạy `mvn clean package`. Maven tải Bouncy Castle và SQLite theo phiên bản trong pom. Khi cache đầy đủ, dùng `mvn -o clean package`. Không cần sao chép `.build`, runtime, JAR, SQLite, chứng thư hoặc dữ liệu máy cũ.

## NetBeans

File → Open Project, chọn thư mục clone. Chọn RunDefault, JDK đầy đủ, UTF-8. Dừng các node do mình quản lý trước Clean and Build. F6 vào `vn.doan.laptrinhmang.DesktopMain`, mở Launcher dùng chung trong `tools/portable-final`; không dùng Run File trên Main.java để thay F6. Thử nghiệm CLI/component không phải nghiệm thu F6 GUI.

## Dữ liệu bền vững

Launcher phát triển dùng `app-state/desktop`, mỗi vai trò có dữ liệu riêng dưới `data/A`, `data/B`, `data/R`; output nhận ở `data/R/downloads`. `target` là output tái tạo. Không đặt dữ liệu thật trong target/.build; không xóa database/checkpoint hoặc khóa để chữa lỗi. Main trực tiếp hỗ trợ `--data`; chọn thư mục riêng bền vững. Guard canonical path chặn Launcher root thuộc vùng Clean và phát hiện dữ liệu legacy chưa di chuyển.

## Chạy và bảo vệ

Launcher chọn Loopback cho một laptop. Khởi động A/B/R rồi mở tất cả trang quản trị. Cổng mặc định quản trị 8081/8082/8083 chỉ cục bộ; HTTPS/mTLS peer và UDP 18081/18082/18083; ghép nối 28081/28082/28083. `localhost` là máy đang dùng; trên LAN dùng IPv4 thật và cổng peer, không mở quản trị ra mạng. Không tắt Firewall hoặc kiểm tra chứng thư.

Mỗi máy tự sinh danh tính/khóa riêng. Ghép nối bằng mã đối chiếu theo UI hiện hành, chấp nhận ở máy còn lại. Không ghi mã vào log. A/B công bố cùng nội dung, R tìm tệp rồi tải; chỉ khẳng định đa nguồn khi cả hai có số khối hợp lệ >0 và hash đầu ra khớp.

## Demo ngắn và phục hồi

Demo 2 phút: chuẩn bị A/B/R và tin cậy trước, công bố tệp mới 16 MiB, Receiver đặt 1024 KiB/s; tìm hai nguồn, tải, chỉ đóng góp và COMPLETED/SHA-256. Không ngắt nguồn trong kịch bản này. Demo 5/10 phút: 128 MiB ở 1024/512 KiB/s, dừng A ở 20–30%, B ở 40–50%, quan sát WAITING; restart R để minh họa RECOVERY, khởi động nguồn, Tiếp tục. Sau phục hồi có thể đổi hạn mức node thành 0 ngay khi đang chạy. Không dùng Pause thay WAITING.

Dashboard chỉ giữ 8 chi tiết, ưu tiên đang chạy/chưa kết thúc và phiên mới; tổng node vẫn đầy đủ. Mở Truyền tệp/Hàng đợi để xem tất cả. Với nhiều phiên, luôn chọn đúng hash/phiên trước khi đọc trạng thái.

## Phạm vi kiểm chứng

Protocol Lab là mô phỏng kiến thức 12 bài/67 bước; Guided Demo có 20 chương, chương 19 chỉ đọc archive thật đã chọn. Live phản ánh sự kiện ứng dụng; chunk khác packet TCP. Session Replay không tạo phiên tải mới. Capture Wireshark riêng mới là dữ liệu gói thực.

Bộ Word/PDF/Excel hướng dẫn đầy đủ, video và dữ liệu nghiệm thu được giữ local, không phải dependency build. Xem PROJECT_STATUS và nhật ký kỹ thuật trong docs/progress. Native F6/FileDialog/Explorer/DPI và LAN vật lý cần nghiệm thu riêng khi công cụ desktop chưa khả dụng.
