# Đối chiếu yêu cầu giữa kỳ

Đã đọc trực tiếp hai trang tính của detaidoanlaptrinhmang.xlsx. Trang tính1 dùng D1 cho yêu cầu slide, A2:C5 cho nhóm và đề tài. Trang tính2 chỉ nêu **nội dung trình bày 50%, trình bày và trả lời câu hỏi 30%, làm việc nhóm 20%**. Đây là trọng số giảng viên ghi, không phải điểm tự chấm. Không có MSSV trong các ô nhóm. Ngày báo cáo 17/12/2026 theo lịch nhóm cung cấp.

Tên đề tài chính thức là **Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối**.

Bảng dưới chia yêu cầu thành 20 mục để nhóm tra cứu. Mục tiêu, các giao thức cụ thể, minh chứng, demo và giới hạn giúp giải thích các nội dung ở D1. Không coi từng dòng là một tiêu chí chấm riêng. [Trích yêu cầu](../../YEU_CAU_GIUA_KY.md) · [Đối chiếu ghi âm](../../DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md) · [Java](../../../src/main/java/vn/doan/laptrinhmang/) · [Web](../../../src/main/resources/web/index.html) · [Maven](../../../pom.xml) · [Kiểm thử](../../../multi-node.py)

| Yêu cầu | Nội dung đã thực hiện | Mã hoặc căn cứ | Trang V8 | Slide V10 | Trạng thái | Giới hạn |
|---|---|---|---|---|---|---|
|Tên đề tài|Giữ nguyên tên trong Excel|README và Main.main|1|1|Khớp|Tên sản phẩm rút gọn là LAN Transfer|
|Lý do chọn|Khi nguồn duy nhất rời mạng, tệp đang nhận bị gián đoạn|DownloadJob.run|5|5|Có|Không đo tần suất sự cố thực tế|
|Mục tiêu|Tìm nguồn, chia tải, kiểm tra và khôi phục|LanNode.discover, DownloadJob.assemble|5|6|Có|Điều kiện là còn nguồn giữ phần thiếu|
|Thành viên|Bốn tên khớp B2:B5|Excel và bảng 1, không áp dụng mã Java|1, 5|3|Khớp|Excel không có MSSV nhóm|
|Phân công|Toàn làm trưởng nhóm, mỗi thành viên 25%|Bảng 1 và kế hoạch nhóm|5|3|Có|Tỷ lệ kế hoạch, không quy đổi thành số commit|
|Timeline|Gantt sáu tuần|Kế hoạch nhóm, không áp dụng mã Java|6|4|Có|Không tự gán ngày cho từng tuần|
|Phác thảo AI|Luồng từ nguồn đến chọn tệp và theo dõi tiến độ|web/index.html, LanNode.handle|5, 12, 17|7|Có giải thích|Ảnh Web là giao diện thật, không gọi là ảnh do AI tạo|
|Chức năng|Chia sẻ, tải, dừng, tiếp tục và kiểm tra|LanNode.handle, DownloadJob.pause|5, 11–12|6–7, 19–22|Có|Không mô tả tính năng ngoài mã|
|Công nghệ|Java release 21, JDK 22, NetBeans 22, Maven|pom.xml, Main.main|13, 22|8|Có|JDK chạy khác mức biên dịch|
|Kiến trúc mạng|Mỗi node có thể phục vụ và yêu cầu dữ liệu|LanNode.handlePeer, Wire.Client.get|7|9|Có|Cùng một máy|
|Giao thức|Tách giao thức tìm nguồn và yêu cầu tệp|PeerDiscovery, Wire, Manifest|8–9|10–14|Có|API riêng của hệ thống|
|UDP Discovery|Ghép mã hỏi đáp, gộp định danh|PeerDiscovery.find, listen|8, 26, 31|11|Đã quan sát|Không quy UDP cho riêng phiên F6|
|TCP và HTTP|SYN, SYN/ACK, ACK rồi GET và phản hồi|Wire.Client.get, LanNode.handlePeer|7–9, 31–33|12–15|Đã quan sát|TCP do hệ điều hành xử lý|
|Web|Trình duyệt gọi API quản trị cục bộ|web/index.html, LanNode.handle|12, 17–21|7, 26–30|Đã quan sát|Không chiếu mã quản trị|
|HTTPS và mTLS|TLS bảo vệ kênh, có đối chứng thiếu chứng thư khách|TlsSettings.load, Main.tlsSettings|16, 26, 37–39|23–25|Đã thử|ServerHello riêng chưa chứng minh mTLS|
|Luồng dữ liệu|ID, manifest, bitmap, khối, kiểm tra, ghép|ChunkPlanner.order, DownloadJob.run|7–11, 29|9–10, 14–17|Có|Bitmap có thể cũ|
|Wireshark|17 minh chứng và ảnh UDP bổ sung|PeerDiscovery.listen, Wire.Client.get|14–16, 31–39|11–15, 18–25|Đã đối chiếu|Không giải mã nội dung TLS|
|Thực nghiệm|F6 128 MiB, ma trận T01–T08, lịch tải và toàn vẹn|multi-node.py, DownloadJob.validateSaved|17–26|17, 26–32, 35|Có số đo|Không cộng phép hồi quy với số ca|
|Demo|Ba cấu hình F6 và minh chứng dự phòng|pom.xml, nbactions.xml, Main.main|17–21, 28|26–30, sau 33|Đã chạy trước|Chưa diễn trên lớp|
|Giới hạn và hướng phát triển|Kiểm tra LAN, độ trễ và khả năng chịu sự cố|DownloadJob.checkpoint, Wire.atomicWrite|26–27|33–34|Đã nêu|Chưa xác minh mất điện hay LAN vật lý|

## Phác thảo giao diện có AI hỗ trợ

| Vùng thao tác | Dữ liệu người dùng nhìn thấy | Thao tác tiếp |
|---|---|---|
| Nguồn trong LAN | Địa chỉ A và B | Tìm node hoặc nhập URL, lưu nguồn |
| Tệp có sẵn | Một mục cho mỗi ID, số nguồn cùng chia sẻ | Xem kích thước, chọn lịch và tốc độ |
| Phiên tải | Tiến độ từng khối, trạng thái và số liệu nguồn | Tạm dừng, tiếp tục hoặc kiểm tra kết quả |

Đây là bố cục chức năng để diễn giải slide 7. AI hỗ trợ phác thảo giao diện. Các thao tác truyền và xác minh do Java thực hiện.

## Cách tự kiểm tra theo trọng số

- Nội dung. Đi từ một câu hỏi mạng đến mã, khung gói hoặc số liệu và nêu giới hạn.
- Trình bày và trả lời. Tự bấm giờ, luyện [80 câu](../06_PHAN_BIEN/PHAN_BIEN_FINAL.md) và thử phương án dự phòng.
- Làm việc nhóm. Mỗi người trình bày đúng vai, chỉ được bằng chứng liên quan và biết chuyển câu hỏi cho người phụ trách. Không dùng tỷ lệ phân công làm chứng nhận hoàn thành.
