# Phân công và timeline đề xuất

Danh sách thành viên lấy từ Excel. Phân công bên dưới cần nhóm rà soát trước khi báo cáo; không phải biên bản đóng góp thực tế. Tuần tính từ khi nhóm bắt đầu, vì Excel chưa ghi ngày bắt đầu/hạn nộp.

| Thành viên | Phụ trách đề xuất | Đầu ra và tiêu chí bàn giao |
|---|---|---|
| Trần Văn Toàn | Kiến trúc, HTTP server và tích hợp | `LanNode`, đặc tả endpoint, tích hợp chạy trên LAN |
| Dương Gia Huy | Manifest, chia khối, kiểm tra dữ liệu | `Manifest`, phục vụ chunk, đối chiếu SHA-256 đầu/cuối |
| Nguyễn Chí Tú | Tải đa nguồn, checkpoint và phục hồi | `DownloadJob`, kiểm thử rớt nguồn/tải tiếp |
| Nguyễn Dương Trường Vũ | Giao diện web, tài liệu và demo | UI, slide, kịch bản trình bày, kiểm thử thao tác |

Mỗi phần cần một thành viên khác review. Tất cả thành viên cần giải thích được định danh tệp, cơ chế tải tiếp và khác nhau giữa TCP retry với phục hồi cấp ứng dụng.

| Tuần | Mục tiêu | Minh chứng |
|---|---|---|
| 1 | Xác định yêu cầu, phân tích mạng, phác thảo UI | Bảng đối chiếu, kiến trúc, endpoint |
| 2 | Chia sẻ và tải một nguồn | Manifest, chunk, tệp nhận khớp hash |
| 3 | Tải nhiều nguồn | Nhật ký chứng minh ít nhất hai nguồn cấp khối |
| 4 | Phục hồi và báo cáo giữa kỳ | Demo mất nguồn, lưu tiến độ, slide giữa kỳ |
| 5 | Kiểm thử LAN thật và đo đạc | Bảng đo một nguồn/hai nguồn, thời gian phục hồi, điều kiện mạng |
| 6 | Hoàn thiện theo góp ý | Đo LAN, sửa lỗi và hoàn thiện quản lý trust/TLS đã triển khai |

Tuần 4 là **mốc giữa kỳ đề xuất**, không phải lịch chính thức của Thầy. Bản demo hiện tại cung cấp nền cho tuần 1–4; không khẳng định nhóm đã làm việc đủ từng tuần.

## Cách ghi nhận làm việc nhóm

Mỗi buổi thống nhất nhiệm vụ, người thực hiện, người review và kết quả. Commit/issue nên gắn với phần việc thực tế. Trong buổi báo cáo, có thể chia: Toàn giới thiệu/kiến trúc, Huy chia khối/giao thức, Tú phục hồi/demo, Vũ UI/timeline/tổng hợp. Nhóm có thể đổi người để khớp đóng góp thật.

## Vai trò AI

AI hỗ trợ gợi ý thiết kế, tạo bản nháp code, slide và tình huống kiểm thử. Nhóm cần đọc hiểu, chạy thử, sửa và xác nhận kết quả. Không báo cáo nội dung AI tạo là số liệu thực nghiệm hoặc đóng góp cá nhân đã được xác nhận. Ứng dụng không cần gọi dịch vụ AI, không gửi nội dung tệp LAN ra dịch vụ AI khi chạy.
