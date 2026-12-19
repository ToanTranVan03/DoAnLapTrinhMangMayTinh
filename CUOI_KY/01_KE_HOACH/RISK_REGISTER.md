# Sổ theo dõi rủi ro

| Tuần | Rủi ro và ứng phó | Chủ trì theo dõi |
|---|---|---|
| 1 | Sai phiên bản local → đối chiếu commit, tệp chưa theo dõi và bản khôi phục trước khi build. | Trần Văn Toàn |
| 2 | Wi-Fi chặn broadcast → dùng địa chỉ nhập tay. Hết hạn chỉ phản ánh quan sát. | Dương Gia Huy |
| 3 | Nhầm chế độ tương thích với quyền truy cập → tách hồ sơ chia sẻ cũ và chế độ ghép nối. | Trần Văn Toàn |
| 4 | Khóa DB hoặc gián đoạn → giao dịch ngắn, thử lại có giới hạn, giữ checkpoint hiện tại làm căn cứ khôi phục. | Nguyễn Dương Trường Vũ |
| 5 | Ít mẫu hoặc đổi lịch liên tục → khởi động luân phiên, làm mượt số đo, giới hạn tần suất đổi. | Nguyễn Chí Tú |
| 6 | SSE gián đoạn → nạp snapshot và dùng polling hiện tại. | Nguyễn Dương Trường Vũ |
| 7 | Thiếu máy thứ ba → chạy hai máy và ghi rõ phạm vi; bố trí lượt ba máy bổ sung. | Dương Gia Huy |
| 8 | Thiếu runtime hoặc thời gian → dùng portable có runtime đã kiểm chứng, ưu tiên tính năng qua cổng nghiệm thu. | Trần Văn Toàn |

Ưu tiên cao cho quyền truy cập, toàn vẹn dữ liệu, khôi phục, tương thích giao thức và đủ máy thử. Khi phát hiện lỗi làm mất dữ liệu, dừng nghiệm thu tính năng liên quan, lưu ca tái hiện đã loại dữ liệu riêng rồi chạy hồi quy trên bản sửa.
