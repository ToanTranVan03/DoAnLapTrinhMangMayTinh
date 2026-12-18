# CK06-FINAL — Kiểm toán, tối ưu ghi phiên và lưu mốc
Ngày 18/12/2026. Mục tiêu: kiểm chứng CK06 đã duyệt, tối ưu có đo và lưu trên feature/final-project; không mở rộng CK07.

Đã triển khai kết nối SQLite tái sử dụng, rollback/đóng tài nguyên, health counters và 10 assertions mới; giữ FULL/per-frame commit. Cập nhật Maven clean không quét dữ liệu lạ trong target, build.ps1 chạy đủ CK06. Chuẩn hóa README, kiến trúc, hướng dẫn và script tái tạo không xuất video.

Kết quả thực tế: clean build 646 Java; các bộ UI/API/secure đạt, 128/128 khối và SHA-256, ba lượt restart bổ sung. Một timeout UI đầu tiên chưa xác định nguyên nhân, chạy lại đạt; [chi tiết](../../CUOI_KY/CK06_FINAL/KIEM_THU.md). [Hiệu năng](../../CUOI_KY/CK06_FINAL/HIEU_NANG_RECORDING.md): 20 cặp/pha, overhead +5,28% → +3,32%, CPU không cải thiện, 0 mất sự kiện, 92 hash khớp. Phạm vi CLI/Chrome/loopback, không LAN vật lý/F6 GUI.

[Tệp thay đổi](../../CUOI_KY/CK06_FINAL/DANH_SACH_COMMIT.md), [kiến trúc](../../CUOI_KY/CK06_FINAL/KIEN_TRUC_CK06.md), [hạn chế và bước tiếp CK07](../../CUOI_KY/CK06_FINAL/GIOI_HAN_VA_CK07.md). Bảo toàn thay đổi cục bộ ngoài phạm vi, hồ sơ giữa kỳ và minh chứng lịch sử. Không tạo ZIP, Portable, worktree hay backup toàn dự án. Dữ liệu kiểm thử tạm riêng được dọn sau khi lưu tổng hợp; raw evidence giữ tại máy.

Quan sát trực tiếp là trình duyệt tự động/ảnh trạng thái; kiểm thử tự động không thay cho nghiệm thu nhiều laptop. Giới hạn: benchmark nhỏ, chưa chứng minh lợi ích tuyệt đối; cần nghiệm thu CK07. Không tạo video/giọng đọc/kịch bản video trong FINAL/CK07; chỉ kiểm thử chuyển động trong ứng dụng và chụp ảnh cần thiết. CK08 mới sản xuất video chính thức.

Dung lượng ổ D: trước 16.260 GiB, sau dọn 16.158 GiB. Đã xóa 34 thư mục kiểm thử mới và JAR baseline tạm (~1,65 GiB dung lượng logic; có hardlink). Số trống toàn ổ còn chịu tác động build/cache và tiến trình khác; không coi chênh lệch toàn ổ là lượng dọn riêng. Giữ nguyên thư mục target có từ trước, JAR mới và minh chứng.
