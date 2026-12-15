# 24 · Phân công và hồ sơ giữa kỳ V6

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Đánh giá](../../CHATGPT_REVIEW.md)

## Mục tiêu và tệp thay đổi

Áp dụng [phân công của trưởng nhóm](../PHAN_CONG_NHOM.md) và [kế hoạch sáu tuần](../TIMELINE_NHOM.md) theo [yêu cầu giữa kỳ](../YEU_CAU_GIUA_KY.md). Mỗi thành viên nhận 25% trách nhiệm dự kiến. Không suy ra số giờ, tác giả mã hoặc phần việc đã hoàn tất.

- [Word](../BAO_CAO_GIUA_KY_V6.docx) và [PDF](../BAO_CAO_GIUA_KY_V6.pdf) cập nhật bìa, mục lục, danh mục, bảng 1 trang 5 và hình 10 trang 6. Phụ lục Wireshark chuyển sang trang 21–29.
- [PowerPoint](../slides/BAO_CAO_GIUA_KY_V6.pptx) và [PDF](../slides/BAO_CAO_GIUA_KY_V6.pdf) thay phân công ở slide 2. Thêm Gantt riêng ở slide 3 để tránh dồn chữ. Các slide kỹ thuật tăng một số thứ tự. [Kịch bản](../KICH_BAN_THUYET_TRINH_V6.md) dành 180 giây mỗi người, tổng 12 phút ngoài demo.
- [Toàn](../thanh-vien/01_TRAN_VAN_TOAN.md), [Huy](../thanh-vien/02_DUONG_GIA_HUY.md), [Tú](../thanh-vien/03_NGUYEN_CHI_TU.md) và [Vũ](../thanh-vien/04_NGUYEN_DUONG_TRUONG_VU.md) có 12 mục mỗi người. Tổng 28 đoạn giải thích gắn với [mã Java](../../src/main/java/vn/doan/laptrinhmang/) và 60 câu hỏi kèm đáp án. Cập nhật hai trang tổng hợp ở đầu tài liệu này.

## Kiểm tra tự động và quan sát

- Dùng Word cập nhật mục lục, xuất 29 trang. PowerPoint mở và xuất 26 slide. Đo bằng PowerPoint không phát hiện khung chữ vượt chiều rộng hoặc chiều cao quá 1 pt. Kiểm tra thứ tự trang chiếu, 26 ghi chú khớp lời thoại và thời lượng, liên kết trong bảy tài liệu hướng dẫn và số mục theo người.
- Kiểm tra cấu trúc ZIP và đối chiếu SHA-256 trên pixel RGB của [ảnh công khai](../images/wireshark-v5/). Mỗi gói Office khớp 23/23 vùng ảnh, gồm B01–B17 và yêu cầu UDP 01a. So bản kết xuất các slide giữ lại với V5 ngoài phần đầu trang ở tỷ lệ 0,7, không phát hiện khác biệt phần thân.
- Xem từng trang và slide qua bản thu nhỏ, phóng to slide phân công và Gantt. Đọc chữ trích xuất và kiểm tra font PDF gồm Arial, Calibri và Cambria ở báo cáo, Arial và Calibri ở slide. Không phát hiện tràn chữ hoặc chồng hình khi xem. Đã sửa tiêu đề V5 còn trong thuộc tính Word và điều chỉnh đường kẻ Gantt trên slide.

## Phạm vi và bước tiếp

Không sửa V5 hoặc Java. Không chạy lại kiểm thử ứng dụng, Maven CLI, GUI NetBeans hoặc đo mạng trong đợt tài liệu này. Số liệu cũ trên loopback vẫn có giới hạn. Lượt F mất 47,671 giây hoạt động so với M 8,969 giây, khác cả mức giới hạn và sự cố nên chưa thể xếp hạng thuật toán. Xem [bảng khối](../wireshark/chunks.csv) và [diễn biến](../wireshark/timeline.csv).

Tự kiểm tra trên máy chiếu, mở PNG khi cần đọc trường nhỏ, bấm giờ chuyển lời và thử [demo](../DEMO_NETBEANS_V4.md) trước bảo vệ. Chưa có lịch thực tế hoặc thử nghiệm LAN ba máy. Ngày từng tuần và xác nhận đóng góp cá nhân không áp dụng cho kế hoạch này.
