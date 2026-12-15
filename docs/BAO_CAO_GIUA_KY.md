# Báo cáo giữa kỳ Nhóm 1
## Trang bìa
**Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối**

Môn Lập trình mạng máy tính. Bản kỹ thuật ngày 15/12/2026. Thành viên Trần Văn Toàn, Dương Gia Huy, Nguyễn Chí Tú, Nguyễn Dương Trường Vũ. Thông tin đề tài/thành viên theo Excel đã cung cấp.

## Bài toán lý do và mục tiêu
Một tệp có thể tồn tại ở nhiều máy LAN. Khi máy nguồn mất kết nối, hệ thống cần giữ phần dữ liệu hợp lệ và tận dụng nguồn khác. Đề tài nhằm truyền cùng tệp từ nhiều node, xác minh toàn vẹn và tiếp tục qua sự cố. Tốc độ tăng bao nhiêu cần đo theo mạng cụ thể.

## Phạm vi và yêu cầu giữa kỳ
Phạm vi Java 21+, mạng LAN IPv4, node ngang hàng, giao diện quản trị localhost. Excel yêu cầu tên đề tài, lý do, thành viên, phân công, timeline, phác thảo, chức năng, công nghệ/kỹ thuật, giao thức web, HTTPS và luồng dữ liệu. Ghi âm nhấn mạnh giải thích cơ chế và vị trí áp dụng giao thức. AI có thể hỗ trợ phác giao diện, không có yêu cầu tích hợp AI vào sản phẩm. Lịch và đóng góp cá nhân còn cần nhóm xác nhận.

## Chức năng hệ thống
Công bố tệp, tìm node UDP/nhập URL, danh mục gộp ID, tải song song, tạm dừng/tiếp tục, failover/WAITING, khôi phục sau restart, chia sẻ khối hợp lệ, auto-seed, dọn chunk có hash, ngừng chia sẻ, hủy/xóa phiên. Chính sách gồm rarest-first/round-robin và cap download tổng. HTTPS/mTLS là tùy chọn đã có mã và kiểm thử.

## Công nghệ và mô hình TCP IP
Java dùng HttpServer/HttpsServer, HttpURLConnection, DatagramSocket, SSLContext, virtual threads và tệp cục bộ. Frontend HTML/CSS/JavaScript offline. Maven giữ khả năng mở NetBeans/VS Code. Tầng ứng dụng có HTTP và LANFILE, TLS tùy chọn. Tầng vận chuyển có TCP cho byte tệp và UDP cho discovery. IP/Ethernet/Wi-Fi thuộc các tầng dưới do hệ thống mạng xử lý.

## Cơ sở lý thuyết và vị trí code
TCP cung cấp luồng byte trong kết nối. Bắt tay, ACK, truyền lại và cửa sổ do OS thực hiện. Wire đặt connect/read timeout, ứng dụng còn cần hash/checkpoint qua nhiều kết nối. UDP discovery gửi nonce, nhận URL có cổng/instance. HTTP định nghĩa request/response, method, header, status. HTTPS bảo vệ HTTP bằng TLS, chứng thư và trust/hostname. mTLS thêm chứng thư client.
Đọc [kiến thức mạng](KIEN_THUC_LAP_TRINH_MANG.md) và [đối chiếu code](DOI_CHIEU_GIAO_THUC_VA_CODE.md) cho cơ chế, đầu vào/đầu ra, nhánh lỗi và ví dụ đầy đủ.

## Kiến trúc và sơ đồ
Mỗi node có server peer, client tải, downloader, discovery và storage. Không có tracker trung tâm. UI chỉ quản trị tại localhost. Node R hỏi A/B và cũng phục vụ phần đã xác minh cho node khác.
[Sơ đồ hệ thống](SO_DO_HE_THONG.md) có 13 sơ đồ kiến trúc, triển khai, phân tầng, TCP/UDP/TLS, trạng thái và luồng dữ liệu.

## Giao thức trao đổi và manifest
GET /peer/index trả ID theo dòng. /peer/catalog trả JSON. /peer/manifest trả LANFILE/1 gồm ID, tên Base64 UTF-8, size, chunkSize và hash từng khối. /peer/availability trả JSON hoặc bitmap. /peer/chunk trả byte với X-Chunk-SHA256. API quản trị dùng token/loopback/Host và form.
[Danh sách đầy đủ endpoint](KIEN_THUC_LAP_TRINH_MANG.md) đối chiếu trực tiếp LanNode.handle/handlePeer. Không gửi đường dẫn đĩa nội bộ tới peer.

## Thuật toán đa nguồn và luồng dữ liệu
Tìm URL qua UDP/nhập thủ công, hỏi danh mục và manifest, chọn thiếu khối. ChunkPlanner hỏi availability, rarest-first ưu tiên ít bản sao đã biết rồi xoay nguồn ứng viên. DownloadJob chạy tối đa 4 worker mỗi đợt, nhận byte, kiểm size/hash và ghi nguyên tử. Đủ khối thì ghép và hash toàn tệp. Nguồn legacy có fallback và vẫn phải kiểm hash.

## Phục hồi và toàn vẹn
Một nguồn lỗi thì thử ứng viên tiếp theo. Không tiến triển thì WAITING và thử lại sau 2 giây. Khối hợp lệ vẫn giữ. Mở lại receiver cùng data thì hash lại chunk, loại hỏng, chờ Tiếp tục. TCP không lưu tiến độ ứng dụng sau process chết. Một khối 1 MiB có thể qua nhiều segment/IP packet. SHA-256 kiểm nội dung theo manifest, không mã hóa hoặc xác thực người gửi.

## Thiết kế giao diện và quan sát
UI có cấu hình nguồn, công bố tệp, danh mục và phiên tải. Dashboard mới hiện bind/IP/cổng, HTTP/HTTPS, TLS/mTLS, tổng byte hợp lệ và tốc độ trung bình phiên. Sơ đồ node dựa trên yêu cầu thực tế gần nhất, lưới tối đa 256 ô có tooltip khoảng khối, bảng byte/lỗi theo nguồn và log lọc từ khóa.
Byte/lỗi theo nguồn, retry/failover và thời gian được lưu tích lũy qua checkpoint. Có counters theo tiến trình riêng. Nguồn gốc từng khối và trạng thái yêu cầu vẫn theo tiến trình hiện tại. Lịch sử cũ hoặc thiếu checkpoint được ghi historyCoverage. Khôi phục từ đĩa có màu riêng. Chưa có tốc độ tức thời từng nguồn hoặc heartbeat liên tục. Không giả lập packet TCP trên UI.

![Giao diện thử nghiệm loopback](images/ui-network-demo.png)

Hình 1. Giao diện thật từ phiên thử nghiệm cùng máy, HTTP, có giới hạn tải.

## Triển khai và giải thích source
[GIAI_THICH_SOURCE_CODE.md](GIAI_THICH_SOURCE_CODE.md) giải thích các lớp và luồng xử lý. [DOI_CHIEU_GIAO_THUC_VA_CODE.md](DOI_CHIEU_GIAO_THUC_VA_CODE.md) có số dòng. Comment bổ sung tập trung vào dữ liệu quan sát, phạm vi và giới hạn DOM.
Giữ Maven release 21, nbactions.xml và launch.json Main. Benchmark là entry riêng cần source-a/source-b/id. Chạy song song hai IDE dùng cổng/data riêng, ví dụ NetBeans 8080 và VS Code 8084.

## Lưu thống kê và tính nhất quán
Bản mới giữ downloadedBytes, thời gian active, khối theo nguồn và thêm sourceBytes/sourceFailures, retry/failover, bitmap attempted và recoveryCount. Format nền vẫn đọc phiên cũ, telemetryVersion=2 cho phần bổ sung. Dữ liệu cũ thiếu trường được ghi legacy-partial, dữ liệu thống kê hỏng không làm mất chunk đã xác minh. Snapshot khối/byte/nguồn được cập nhật cùng monitor. Không cộng lại byte khi chỉ khôi phục/resume khối còn đúng.

Chunk và checkpoint chưa có transaction/fsync chung. Khi phát hiện byte lịch sử nhỏ hơn byte dữ liệu đã xác minh, historyCoverage là checkpoint-gap. Không tự đoán nguồn để lấp thiếu. Các số tổng hợp có thể thiếu phần sau checkpoint khi tiến trình chết đột ngột.

## Kết quả kiểm thử
Mốc trước nghiệm thu đạt 282 assertion trong 6 suite. Sau nghiệm thu đạt 342 assertion trong 7 suite, gồm 60 assertion hồi quy cho lưu thống kê, đọc dữ liệu cũ/hỏng, retry sau restart, khóa ghi Windows và phản hồi status khi manifest chậm. Assertion là điều kiện kiểm tra, không phải số test case. Các suite dùng socket HTTP/UDP và HTTPS/mTLS trên cùng máy, có fault injection.
Kiểm thử timeout benchmark cố ý có một trial FAIL để xác nhận ghi lỗi trung thực, toàn suite DeploymentTest vẫn PASS.

## Thực nghiệm và bằng chứng
Có công cụ Benchmark đo A/B/A+B nhiều lượt, receiver/thư mục riêng, hash độc lập và median có điều kiện. Kết quả loopback không đại diện LAN vật lý. Số liệu nghiệm thu mới được ghi ở NGHIEM_THU_DO_AN_GIUA_KY.md và KET_QUA_BENCHMARK_NGHIEM_THU.json. Chưa có PCAP tại máy này. [Hướng dẫn Wireshark](HUONG_DAN_WIRESHARK.md) chuẩn bị filter và ảnh cần chụp.

## Phân công và timeline đề xuất
Theo [KE_HOACH_NHOM.md](KE_HOACH_NHOM.md), Toàn kiến trúc/HTTP, Huy manifest/hash, Tú downloader/phục hồi, Vũ UI/tài liệu/demo, có review chéo. Đây là đề xuất, cần thay bằng đóng góp thực tế.
Timeline tương đối 6 tuần gồm phân tích, truyền một nguồn, đa nguồn, phục hồi/báo cáo, LAN đo đạc và hoàn thiện. Chưa ấn định ngày từ âm thanh.

## Hạn chế và hướng phát triển
Chưa xác nhận LAN nhiều máy, chưa capture Wireshark, không có cam kết fsync chống mất điện. Broadcast giới hạn subnet, cap chỉ download chunk. Tối đa 16 nguồn/4 phiên/4 worker, tệp 100 GiB, ổ đĩa cần thêm chỗ cho chunk và tệp ghép. Mốc cuối kỳ ưu tiên đo thực tế, tối ưu theo nút thắt, chính sách tài nguyên, nguồn gốc từng khối và heartbeat. WAN cần thiết kế NAT/trust/quyền truy cập riêng.

## Kết luận
Bản giữa kỳ có nền truyền đa nguồn và phục hồi để giải thích kiến thức mạng bằng code và demo. Nội dung báo cáo tập trung cơ chế TCP/UDP/HTTP/TLS, luồng khối và sự khác biệt giữa độ tin cậy kết nối với checkpoint ứng dụng. Nhóm cần luyện trả lời và thử LAN vật lý trước buổi báo cáo.

## Tài liệu tham khảo
Xem liên kết RFC và Java trong KIEN_THUC_LAP_TRINH_MANG.md, Excel đề tài, DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md và source project.

## Nghiệm thu và hướng dẫn LAN

Đã chạy E2E tiến trình thật với UDP, mất nguồn, WAITING, mở lại nguồn, restart receiver, hash toàn tệp và chia sẻ lại. Đây là loopback, chưa có ba máy vật lý hoặc PCAP. Xem [biên bản nghiệm thu](NGHIEM_THU_DO_AN_GIUA_KY.md), [ba máy Windows](HUONG_DAN_LAN_BA_MAY_WINDOWS.md), [15 câu hỏi trọng tâm](15_CAU_HOI_QUAN_TRONG_NHAT.md).

Giới hạn tài nguyên bổ sung gồm tối đa16 phản hồi peer đang xử lý, quá tải trả503. Đây là quyết định triển khai, không phải yêu cầu giảng viên hay bảo đảm chống mọi kiểu DoS.
