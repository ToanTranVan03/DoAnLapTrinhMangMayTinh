# Checklist nghiệm thu từng tuần

Trưởng nhóm và người kiểm tra chéo ghi người thực hiện, ngày kiểm tra, kết quả, liên kết minh chứng và lỗi còn mở khi duyệt.

## Tuần 1 · Bảo toàn mốc giữa kỳ

- [ ] Khôi phục cây nguồn độc lập, mọi SHA-256 đúng, 8 bộ đạt 411 điều kiện. Có hồ sơ thiết kế sản phẩm và rủi ro.
- [ ] Giới thiệu bản khôi phục, sơ đồ hiện tại và quyết định giữ nền Java.
- [ ] Lưu Manifest SHA-256, log CLI, báo cáo tuần 1.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 2 · Danh bạ và trạng thái thiết bị

- [ ] Hai tiến trình khác nhau trên cùng máy nhận diện đúng. Khởi động lại giữ ID thiết bị. Mất heartbeat quá ngưỡng chuyển sang hết hạn. Thấy lại thì phục hồi trạng thái.
- [ ] Khởi động hai nút, dừng một, quan sát hết hạn rồi chạy lại. Vẫn nhập địa chỉ thủ công được.
- [ ] Lưu Đặc tả phiên bản, test TTL, ảnh danh bạ và log thay đổi trạng thái.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 3 · Ghép nối và quyền chia sẻ

- [ ] Thiết bị mới phải được duyệt trước khi lấy tệp hạn chế. Từ chối, thu hồi, hết hạn mã và khởi động lại đều có kiểm thử. Quản trị chỉ ở máy sở tại.
- [ ] Chấp nhận một máy, từ chối máy khác, thu hồi quyền đã cấp.
- [ ] Lưu Ma trận quyền, kết quả cho phép/từ chối, nhật ký đã loại thông tin riêng.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 4 · Hàng đợi nhiều tệp, thư mục và lịch sử

- [ ] Thử thư mục nhiều cấp, tên tiếng Việt, trùng tên, mục rỗng và khởi động lại lúc chờ. Mọi tệp hoàn tất khớp hash. Chặn đường dẫn vượt thư mục nhận.
- [ ] Đưa hai thư mục có tên tệp trùng vào hàng đợi, khởi động lại và mở lịch sử.
- [ ] Lưu Bảng ca thử, dữ liệu tổng hợp, log migration và hash đầu ra.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 5 · Lập lịch thích ứng

- [ ] Cùng tệp, giới hạn tốc độ, thứ tự sự cố và số lượt cho ba lịch. Ít nhất ba lượt mỗi cấu hình. Ghi trung vị, phạm vi, retry và hash; giữ cả lượt lỗi.
- [ ] So sánh nguồn cân bằng, một nguồn chậm và nguồn tạm dừng. Cho xem lý do chọn nguồn.
- [ ] Lưu CSV cấu hình, kết quả từng lượt, đồ thị và tiêu chí quay lui.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 6 · Dashboard theo sự kiện

- [ ] Mất luồng sự kiện rồi kết nối lại hiển thị đúng snapshot. Không nhân đôi job hay cộng lặp số khối. Kiểm tra sáng, tối, 1366×768.
- [ ] Hiện thiết bị hết hạn, hàng đợi và tiến độ tải trên một màn hình.
- [ ] Lưu Ảnh trước/sau, test mất kết nối, đo tải cập nhật so với polling.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 7 · Thực nghiệm LAN và kiểm tra bảo mật

- [ ] Ghi số máy thật, IP đã ẩn khi chia sẻ, phiên bản, lịch ngắt và băm độc lập ở máy nhận. Chạy bộ hồi quy và lưu kết quả cả khi thất bại.
- [ ] Dừng từng nguồn, khởi động lại R, phục hồi trên mạng thật và đối chiếu quyền.
- [ ] Lưu Nhật ký thử, ảnh sạch, CSV và biên bản thiết bị.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.

## Tuần 8 · Đóng gói và bảo vệ

- [ ] Giải nén trên máy Windows x64 thử riêng, chạy không cần IDE, mở hộp thoại chọn tệp, kiểm SHA-256, rà soát dữ liệu riêng và khôi phục bản phát hành.
- [ ] Chạy gói sạch, demo sự cố và phân công trả lời câu hỏi.
- [ ] Lưu Manifest phát hành, báo cáo, slide, video, checklist ký xác nhận.
- [ ] Người kiểm tra chéo xác nhận hoặc ghi điều kiện cần làm lại.
