# Phạm vi LAN Transfer Pro

| Phạm vi | Mức ưu tiên | Trạng thái và tiêu chí |
|---|---|---|
| Truyền khối, hai lịch hiện tại, phục hồi, SHA-256, TLS, chọn tệp | Bảo toàn | Đã có baseline CLI. Giữ các ca hồi quy. |
| Danh bạ và trạng thái thiết bị | Bắt buộc cho kế hoạch | Đề xuất tuần 2. Hai tiến trình khác nhau trên cùng máy nhận diện đúng. Khởi động lại giữ ID thiết bị. Mất heartbeat quá ngưỡng chuyển sang hết hạn. Thấy lại thì phục hồi trạng thái. |
| Ghép nối và quyền chia sẻ | Bắt buộc cho kế hoạch | Đề xuất tuần 3. Thiết bị mới phải được duyệt trước khi lấy tệp hạn chế. Từ chối, thu hồi, hết hạn mã và khởi động lại đều có kiểm thử. Quản trị chỉ ở máy sở tại. |
| Hàng đợi nhiều tệp, thư mục và lịch sử | Bắt buộc cho kế hoạch | Đề xuất tuần 4. Thử thư mục nhiều cấp, tên tiếng Việt, trùng tên, mục rỗng và khởi động lại lúc chờ. Mọi tệp hoàn tất khớp hash. Chặn đường dẫn vượt thư mục nhận. |
| Lập lịch thích ứng | Thử nghiệm, bật nếu có kết quả | Đề xuất tuần 5. Cùng tệp, giới hạn tốc độ, thứ tự sự cố và số lượt cho ba lịch. Ít nhất ba lượt mỗi cấu hình. Ghi trung vị, phạm vi, retry và hash; giữ cả lượt lỗi. |
| Dashboard theo sự kiện | Bắt buộc cho kế hoạch | Đề xuất tuần 6. Mất luồng sự kiện rồi kết nối lại hiển thị đúng snapshot. Không nhân đôi job hay cộng lặp số khối. Kiểm tra sáng, tối, 1366×768. |
| Thực nghiệm LAN và kiểm tra bảo mật | Bắt buộc cho kế hoạch | Đề xuất tuần 7. Ghi số máy thật, IP đã ẩn khi chia sẻ, phiên bản, lịch ngắt và băm độc lập ở máy nhận. Chạy bộ hồi quy và lưu kết quả cả khi thất bại. |
| Đóng gói và bảo vệ | Bắt buộc cho kế hoạch | Đề xuất tuần 8. Giải nén trên máy Windows x64 thử riêng, chạy không cần IDE, mở hộp thoại chọn tệp, kiểm SHA-256, rà soát dữ liệu riêng và khôi phục bản phát hành. |

Có thể hoãn mDNS, chuyển toàn bộ frontend và bộ cài MSI nếu làm chậm chức năng cốt lõi.
