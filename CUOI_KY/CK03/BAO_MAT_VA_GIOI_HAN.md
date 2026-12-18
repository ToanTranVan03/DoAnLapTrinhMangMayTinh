# Bảo mật và giới hạn CK03

- Discovery chỉ phục vụ quan sát. Tên, IP và UUID chưa cấp quyền lấy dữ liệu.
- Ghép nối yêu cầu truststore đã nhận chứng thư hợp lệ của đối tác và mTLS hoạt động. Giai đoạn cấp phát chứng thư ban đầu cần trao đổi ngoài băng có xác minh dấu vân tay. Người dùng so sánh mã và khóa trước khi chấp nhận.
- Quyền gắn với SHA-256 SubjectPublicKeyInfo. Đổi chứng thư giữ cùng khóa vẫn có cùng danh tính. Đổi khóa bị chặn đến khi quản trị thu hồi pin cũ rồi ghép lại.
- Quyền độc lập IP. Chứng thư vẫn phải có SAN khớp IP/DNS endpoint mới và CA/truststore vẫn phải chấp nhận chứng thư.
- Mã tối đa ba lần thử trên mỗi request, có hạn 120 giây. Giới hạn 64 request trong mỗi tiến trình. Chưa có quota theo chứng thư hoặc subnet. Peer có chứng thư được truststore chấp nhận có thể làm đầy hạn mức, khi đó cần xử lý nguồn gửi và restart.
- UUID request đã xử lý không được gửi lại trong tiến trình. Restart xóa request và mã cũ, lần gửi lại tạo mã mới và yêu cầu quản trị xác nhận lại.
- Thao tác ghép nối đồng bộ có thể giữ khóa dịch vụ trong thời gian timeout kết nối, làm chậm kiểm tra quyền trong vài giây khi peer không phản hồi.
- Thu hồi cục bộ có hiệu lực trên request dữ liệu kế tiếp. Khối đã trả hoặc đang gửi có thể hoàn tất. Muốn hủy tin cậy hai chiều cần thao tác ở cả hai máy.
- Chế độ trusted-only lưu bền. Khởi động thiếu mTLS khi policy còn bật sẽ thất bại an toàn.
- Trạng thái UI hiển thị phía node đang mở. Người gửi cần bấm Kiểm tra phản hồi để hoàn tất việc ghi pin máy nhận.
- Chưa có QR, cấp phát CA tự động, phân quyền theo từng tệp, đồng bộ thu hồi hai chiều hoặc vận hành Internet.
- Minh chứng dùng khóa/chứng thư tạm riêng trong target, ảnh che mã xác nhận. ZIP chỉ có ảnh, kết quả và tài liệu kỹ thuật.
- Chrome headless quan sát ứng dụng qua cầu nối quản trị loopback chỉ dùng trong thử nghiệm, cầu nối cung cấp chứng thư client tạm cho backend mTLS. Chưa kiểm chứng chọn chứng thư bằng Chrome người dùng trên hai laptop thật.
