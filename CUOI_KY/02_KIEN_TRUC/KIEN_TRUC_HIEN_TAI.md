# Kiến trúc giữa kỳ

Ứng dụng chạy một tiến trình cho mỗi nút. Main nạp cấu hình; LanNode đồng thời phục vụ HTTP và phát yêu cầu tới peer. Web HTML/CSS/JavaScript gọi API trạng thái khoảng mỗi 1,2 giây.

```mermaid
flowchart LR
 Web[Web quản trị cục bộ] -->|GET status / POST lệnh| N[LanNode]
 N --> P[LocalFilePicker]
 N --> U[PeerDiscovery]
 U <-->|UDP hỏi và trả lời| S[Nguồn trong LAN]
 N --> J[DownloadJob]
 J --> C[ChunkPlanner và Availability]
 J --> W[Wire.Client và BandwidthLimiter]
 C --> W
 W <-->|HTTP hoặc HTTPS| S
 J --> M[Manifest và SHA-256]
 J --> D[Khối trên đĩa và checkpoint]
 J --> O[Tệp đã ghép]
 T[TlsSettings] --> N
 T --> W
```

## Từ tìm nguồn đến khôi phục

1. PeerDiscovery gửi nonce qua UDP. Nút trả lại nonce, địa chỉ dịch vụ và ID tiến trình. Gộp phản hồi theo ID. ID mới sau restart nên chưa thích hợp làm danh tính ghép nối bền vững.
2. LanNode.discover hỏi /peer/index rồi lấy /peer/manifest. Khi công bố, Manifest.create tính mã băm tệp và từng khối 1 MiB. Manifest đặt giới hạn 100 GiB. Đây là giới hạn kiểm tra đầu vào, chưa phải cam kết đã thử tệp 100 GiB.
3. DownloadJob tìm khối thiếu. Round-robin xoay ứng viên theo chỉ số và vòng thử. Rarest-first lấy /peer/availability, ưu tiên ít bản sao đã biết, hòa thì ưu tiên chỉ số thấp. Bitmap là ảnh chụp trạng thái.
4. Mỗi đợt dùng tối đa bốn tác vụ. Wire.Client GET /peer/chunk với giới hạn byte, timeout kết nối 2 giây, timeout đọc 6 giây. R so hash trước khi lưu. Không còn khối tải được thì vào WAITING và thử lại sau khoảng 2 giây. Pause và cancel có đường dừng riêng.
5. Ghi khối và statistics.properties qua tệp tạm. Bản ghi pending giúp đối chiếu khối và nguồn khi mở lại. validateSaved kiểm dữ liệu đĩa; historyCoverage thể hiện khoảng trống nếu thống kê thiếu. Assemble ghép theo chỉ số và so băm toàn tệp. Độ bền khi mất điện đột ngột vẫn cần thực nghiệm.

## API và tài nguyên

API quản trị gồm GET /api/status, /api/report; các POST thiết lập, nguồn, công bố, điều khiển job và dọn khối. /peer/catalog và /peer/index cung cấp danh mục; manifest, availability và chunk là giao diện lấy dữ liệu. Trang quản trị kiểm tra máy cục bộ và quyền cho thao tác. TLS nạp kho khóa/tin cậy, mTLS có thể yêu cầu chứng thư khách.

LanNode dùng virtual-thread executor và semaphore 16 yêu cầu peer, vượt ngưỡng trả 503. Tối đa 16 nguồn cấu hình, 4 job đang chạy. Với bốn tác vụ mỗi đợt, tải đồng thời có thể tạo áp lực lên đĩa và bộ nhớ dù từng lần đọc bị giới hạn. Nhiều tệp đã có thể chạy song song; thiếu hàng đợi bền vững và chính sách công bằng giữa job. Quản trị cục bộ hiện phù hợp một người điều khiển mỗi nút. Quyền theo thiết bị/người dùng và lịch sử truy vấn dài hạn là khoảng trống.

## Nợ kỹ thuật

LanNode tập trung định tuyến, quyền, lưu trữ, discovery và vòng đời job trong 452 dòng. DownloadJob có 462 dòng gồm I/O, lập lịch, thống kê và phục hồi. Thay đổi chính sách dễ ảnh hưởng đồng thời nhiều đường chạy. Web tập trung HTML, CSS và JavaScript một tệp. Khi số nút tăng, polling và truy vấn manifest lặp có thể tăng chi phí; cần đo trên nhiều máy. Ghi thống kê và khối qua các bước riêng, có xử lý checkpoint-gap. Cần bổ sung test tương thích trước khi thay lược đồ.
