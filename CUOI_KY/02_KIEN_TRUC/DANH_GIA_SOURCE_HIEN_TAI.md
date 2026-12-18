# Kiểm kê nguồn và phiên bản

Ngày 18/12/2026. Local main và origin/main qua git ls-remote cùng trỏ đến `f601af770b0eb4b214b64efda3448f784053cc38`. Git diff HEAD và danh sách untracked trống đối với src, cấu hình build, NetBeans và VS Code đã kiểm tra. Chức năng chọn tệp nằm trong commit này. Trước CK01 có 30 tệp tracked thay đổi, gồm 17 xóa cục bộ, cùng nhiều thư mục untracked như bộ nộp, video và demo. Một số tài liệu cũ và nhật ký đã được người dùng chỉnh. Danh sách trạng thái tracked đầu phiên ở [minh chứng](../05_MINH_CHUNG/GIT_BASELINE.txt).

## Cây dự án

- src/main/java có 14 lớp chính. src/main/resources/web chứa giao diện và tài nguyên thương hiệu. src/test/java có tám chương trình hồi quy cùng công cụ MidtermEvidence.
- pom.xml, nbactions.xml, .vscode, build.ps1 và các script chạy hỗ trợ Maven, F6 và CLI. Các profile RunDefault, RunSourceA, RunSourceB, RunReceiverR chọn bind, cổng, kho riêng. Main là vn.doan.laptrinhmang.Main. F6 gọi process-classes rồi exec.
- target và .build dành cho đầu ra cục bộ. data*, demo-data, demo-practice, benchmark-results và evidence chứa dữ liệu chạy, tách khỏi bản nguồn.
- FINAL_V4 trong docs gồm Word V11 45 trang, PowerPoint V13 38 slide, kịch bản 40 trang, hướng dẫn demo, tài liệu ôn và minh chứng. NOP_BAI_GIUA_KY_NHOM_6_FINAL lưu bộ nộp giữa kỳ.
- Hai JAR Portable có kích thước khác nhau. V1 thiếu lớp LocalFilePicker. V2 có lớp này và web/index.html khớp từng byte với tài nguyên local. LanNode bảo vệ POST /api/pick-file bằng quyền quản trị, Origin và Sec-Fetch-Site. Người dùng xác nhận công bố qua /api/share.

## Phiên bản và đường lui

[Danh sách băm](../05_MINH_CHUNG/SHA256SUMS.txt) bao phủ 81 tệp từ cây làm việc, gồm Java, Web, test, cấu hình, công cụ build, script và các launcher có trong phạm vi sao lưu. [Kho lưu nguồn](../05_MINH_CHUNG/SOURCE_GIUA_KY.zip) đã giải nén vào thư mục thử độc lập và đối chiếu toàn bộ. Để khôi phục, giải nén vào thư mục trống, kiểm SHA256SUMS.txt rồi chạy build.ps1 -Test ở đó. Bản sao chỉ nhằm khôi phục mã và cấu hình; dữ liệu vận hành, runtime và chứng thư triển khai được quản lý riêng.

Đề xuất tag `midterm-group6-v1` tại commit trên và nhánh `feature/final-project` bắt đầu từ cùng commit. Khi triển khai tuần 2, dùng worktree riêng để giữ công việc local đang dang dở. CK01 mới ghi nhận đề xuất.

## Thành phần
| Lớp | Trách nhiệm |
|---|---|
| Main | Đọc tham số bind, port, data, TLS; khởi tạo nút và đăng ký dừng tiến trình. |
| LanNode | Điều phối HTTP/HTTPS, quản trị, peer, danh mục chia sẻ và phiên tải; một nút vừa cung cấp vừa nhận. |
| DownloadJob | Điều hành lấy khối, pause/resume, checkpoint, thống kê nguồn và ghép tệp. |
| PeerDiscovery | Phát và nghe UDP, ghép nonce với lượt hỏi, gộp phản hồi theo ID tiến trình. |
| Manifest | Mã tệp, kích thước, danh sách băm khối, kiểm tra kích thước và băm toàn tệp. |
| Availability | Mã hóa, giải mã và truy vấn bản đồ bit của các khối có sẵn. |
| ChunkPlanner | Hỏi availability, sắp khối ít bản sao trước, xoay nguồn ứng viên theo chỉ số và vòng. |
| Wire | HTTP client có giới hạn đọc, chuẩn hóa địa chỉ, ghi tệp tạm rồi thay thế và tạo JSON. |
| BandwidthLimiter | Điều tiết lượng byte đọc theo chính sách tốc độ trên nút. |
| TransferPolicy | Quản lý, kiểm tra và lưu thiết lập tốc độ, thuật toán. |
| SharingPreferences | Lưu lựa chọn công bố hoặc ẩn tệp theo mã tệp. |
| TlsSettings | Nạp thông tin khóa và tin cậy, cấu hình TLS, tùy chọn xác thực máy khách. |
| LocalFilePicker | Mở hộp thoại Windows qua AWT, xử lý hủy và ngăn mở đồng thời. |
| Benchmark | Điều phối lượt thử có tham số, xuất kết quả và xử lý lượt lỗi khi so sánh. |
