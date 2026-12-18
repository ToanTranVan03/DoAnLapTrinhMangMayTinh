# CK03 · Ghép nối và quản lý thiết bị tin cậy

Ngày 18/12/2026. Project D:\DoAnLapTrinhMang, branch feature/final-project. Mục tiêu tuần 3 là thêm xác nhận cấp quyền giữa các node, giữ luồng chia sẻ giữa kỳ ở chế độ thông thường và thực thi chế độ trusted-only tại backend.

## Kết quả triển khai

PairingService quản lý request, code sáu chữ số, TTL 120 giây, tối đa ba lần nhập sai, từ chối/thu hồi và trạng thái phát lại. Yêu cầu và polling dùng mTLS, chứng thư server kiểm chuỗi và hostname. Mã và quyết định gắn với request, instance cùng khóa peer đã quan sát qua TLS. TrustedDevices được kế thừa, bổ sung kiểm pin chứng thư cho mọi request dữ liệu. Quyền và policy tồn tại sau restart.

LanNode tích hợp API quản trị kiểm token/Origin, peer protocol mTLS và chốt quyền trước mọi API dữ liệu /peer/. Chế độ thường giữ HTTP hiện hành. Trusted-only chỉ bật khi mTLS có hiệu lực, ghi policy an toàn. Backend từ chối startup khi policy yêu cầu mTLS nhưng cấu hình chạy thiếu.

Giao diện giữ nhận diện Nhóm 6, menu Thiết bị trong LAN cạnh Nguồn trong LAN. Bố cục hai cột gồm danh bạ và bảng chi tiết/quyền bên phải, hỗ trợ sáng/tối. Hiển thị bộ đếm quan sát, tin cậy, thông báo pending trên menu ở các trang và hộp thoại nhập mã. Có gửi yêu cầu, từ chối, xem kết quả, thu hồi và thay đổi chế độ chia sẻ. Thiết bị không ONLINE được kiểm tra HTTP(S) trước khi nút thêm nguồn ghi cấu hình. Khi quyền hoặc kết nối chưa hợp lệ, thao tác báo lỗi.

## Kiểm thử

Tám bộ giữa kỳ đạt 411/411 điều kiện cũ. CK02 có 20 ca: 17 check Java và ba ca tích hợp được chạy lại trong thực nghiệm HTTP ba JVM. CK03 có 22 check Java, gồm mã sáu số, sai mã, hết hạn tại biên, phát lại, từ chối, ba lần thử, restart, đổi khóa, thu hồi và ràng buộc instance/chứng thư. Kiểm tra độc lập địa chỉ ở mức quyền theo khóa. Kiểm thử thay IP trên LAN thật còn cần thực hiện.

Thực nghiệm ba JVM mTLS tách biệt dùng cổng động, chứng thư riêng và dữ liệu thử dưới target. Kiểm tra năm endpoint dữ liệu bị 403 trước ghép nối, được chấp nhận sau ghép nối và bị 403 khi thu hồi. Người nhận chấp nhận thông qua hộp thoại Chrome thật. Tệp 12 MiB được tải hai nguồn, dừng Receiver và tiếp tục sau restart, xác minh SHA-256 độc lập. Số liệu lần chạy cuối nằm trong evidence/results.json. Mã EXPIRED được kiểm tra sau chờ 121 giây thực.

Chrome chạy trên một laptop, giao diện truy cập backend mTLS qua cầu nối quản trị loopback riêng của script để trình duyệt headless dùng chứng thư thử. Ảnh tại 1366×768 và 1920×1080 có kiểm tra tràn ngang. Chưa kiểm thử chọn chứng thư bằng giao diện Windows trên laptop khác. [Ảnh tổng hợp](evidence/Tong_hop.png), [Kết quả thực nghiệm](evidence/results.json).

Lần đầu chạy qua localhost gặp thời gian chờ khi kết nối IPv6 tới dịch vụ chỉ bind IPv4. Chuyển địa chỉ thử sang 127.0.0.1 và giữ kiểm SAN, các lượt thử hoàn tất. Dữ liệu bất lợi và giới hạn test được ghi ở đây.

## Dữ liệu và worktree cũ

Worktree D:\DoAnLapTrinhMang_Final vẫn có node NetBeans đang dùng target/classes, nên giữ nguyên. Backup MERGE được xác minh lại theo manifest trong evidence/backup-verification.json. Không xóa dữ liệu hoặc metadata .git. Các junction cache đã được bản MERGE ghi riêng đích liên kết. Thay đổi cũ và untracked/ignored tại Final tiếp tục được giữ ở đó. Quyết định dọn worktree còn chờ node cũ dừng và kiểm tra lại dữ liệu phát sinh sau backup.

## Tệp thay đổi

- src/main/java/vn/doan/laptrinhmang/PairingService.java mới.
- TrustedDevices.java mở rộng kiểm tra quyền theo khóa.
- LanNode.java tích hợp ghép nối và chốt quyền peer.
- src/main/resources/web/index.html bổ sung UI và thông báo.
- src/test/java/vn/doan/laptrinhmang/PairingTest.java mới, build.ps1 chạy bộ mới.
- scripts/ck03_demo.py tái lập ba JVM, mTLS, trình duyệt, recovery và ảnh.
- CUOI_KY/CK03 cập nhật kiến trúc, API, bảo mật, hướng dẫn, báo cáo và minh chứng.
- PROJECT_STATUS.md và docs/progress/PROMPT_CK03_HOAN_THIEN.md ghi kết quả.

## Nghiệm thu và phần còn lại

Chức năng CK03 đã tích hợp và kiểm thử ở phạm vi loopback. Nhóm cần nghiệm thu F6, chứng thư trình duyệt, LAN vật lý, chính sách firewall và kết nối Wi-Fi. Ghép nối yêu cầu cấp phát chứng thư tin cậy từ trước. Thu hồi hai chiều thực hiện trên cả hai máy; khối đang gửi có thể hoàn tất. Khi đầy 64 request cần xử lý nguồn gửi và restart. Chưa có CA tự động hoặc quyền theo từng tệp. [Giới hạn đầy đủ](BAO_MAT_VA_GIOI_HAN.md).

[Kiến trúc, API và sơ đồ trình tự](KIEN_TRUC_API.md) · [Hướng dẫn NetBeans và hai/ba laptop](HUONG_DAN_DEMO.md).

Chưa commit/push, chưa tạo Portable mới. CK04 chưa triển khai.

## Số liệu lần chạy cuối

A/B/R dùng các cổng {'A': 60445, 'B': 60446, 'R': 60447}. Mỗi nguồn cung cấp 6/12 khối; Receiver phục hồi 1 khối sau restart, trạng thái COMPLETED. SHA-256 độc lập là 1eed3e49020b7bdee89748491d7092d1979d3169e64e902137e0afba75dd0493. Mã hết hạn được assert sau 121 giây. Hộp thoại xác nhận đã thao tác thật và ảnh che mã.
