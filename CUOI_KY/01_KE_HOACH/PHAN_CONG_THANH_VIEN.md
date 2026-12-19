# Phân công trách nhiệm

25% mỗi người là tỷ lệ kế hoạch. Dùng bốn phần việc có trọng số bằng nhau mỗi tuần. Ghi giờ thực tế và điều chỉnh sau mỗi buổi nghiệm thu.

| Thành viên | Trách nhiệm lập trình | Kiểm thử và minh chứng |
|---|---|---|
| Trần Văn Toàn | Kiến trúc, quyền truy cập, tích hợp, đóng gói | Ma trận quyền, build máy sạch |
| Dương Gia Huy | Discovery, danh tính thiết bị, bản tin và kết nối | Ca hết hạn, tái xuất hiện; bản tin đã ẩn dữ liệu |
| Nguyễn Chí Tú | Điều phối tải, hàng đợi, lập lịch và phục hồi | So hash, lưu tham số benchmark và mẫu lỗi |
| Nguyễn Dương Trường Vũ | Web, lịch sử SQLite, kiểm thử và tài liệu | Migration DB, ảnh luồng người dùng và báo cáo |

| Tuần | Phân bổ nhiệm vụ dự kiến |
|---|---|
| 1 | Toàn điều phối kiến trúc và khôi phục bản sao. Huy lập sơ đồ API và Discovery. Tú đối chiếu lịch tải và recovery. Vũ chuẩn hóa checklist, Gantt và kết quả chạy thử. |
| 2 | Huy thiết kế định danh thiết bị bền vững, bản tin UDP tương thích, lastSeen và TTL. Toàn duyệt phạm vi thông tin công bố. Tú viết kiểm thử đồng hồ giả. Vũ hiển thị tên, địa chỉ và thời điểm quan sát. |
| 3 | Toàn phụ trách xác thực và quyền theo thiết bị. Huy thiết kế thông điệp yêu cầu. Tú kiểm thử hết hạn, từ chối và tiếp tục phiên hợp lệ. Vũ tạo hộp xác nhận và danh sách quyền. |
| 4 | Tú phụ trách hàng đợi có giới hạn, hủy và tiếp tục. Huy định nghĩa danh sách mục trong thư mục. Vũ triển khai SQLite với phiên bản lược đồ. Toàn duyệt chuẩn hóa đường dẫn và chính sách trùng tên. |
| 5 | Tú định nghĩa phép đo tốc độ khối, thời gian đáp ứng và tỷ lệ lỗi theo nguồn. Huy thu số liệu yêu cầu. Vũ vẽ bảng so sánh. Toàn duyệt điều kiện bật và quay về lịch cũ. |
| 6 | Vũ phụ trách giao diện và bản đồ mạng. Huy phát sự kiện trạng thái. Tú giới hạn tần suất tiến độ, Toàn tích hợp SSE với API quản trị. |
| 7 | Huy phối hợp A, B, R trên các máy riêng. Tú chạy benchmark và thử phục hồi. Toàn kiểm tra ghép nối, thu hồi và TLS. Vũ đối chiếu lỗi với hồ sơ nghiệm thu. |
| 8 | Toàn chốt phiên bản và gói Windows. Huy viết hướng dẫn LAN. Tú chốt số đo, giới hạn và phục hồi. Vũ hoàn thiện Word, PowerPoint và video, cả nhóm tổng duyệt. |
