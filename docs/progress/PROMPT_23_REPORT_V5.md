# 23 · Báo cáo và trình chiếu V5

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Đánh giá](../../CHATGPT_REVIEW.md)

## Mục tiêu và thay đổi

Tích hợp [ảnh đã kiểm tra](PROMPT_22_WIRESHARK_IMAGES.md) vào [Word](../BAO_CAO_GIUA_KY_V5.docx) và [PowerPoint](../slides/BAO_CAO_GIUA_KY_V5.pptx). Thêm sơ đồ TCP, trạng thái DownloadJob, timeline F, 17 mục gắn với bộ lọc, mã Java và giới hạn. Giữ bản cũ. Bổ sung [lời thoại](../KICH_BAN_THUYET_TRINH_V5.md), [cách đọc ảnh](../GIAI_THICH_17_ANH_WIRESHARK.md) và [phản biện](../CAU_HOI_PHAN_BIEN_WIRESHARK.md). Đồng bộ mục lục, đánh giá và checklist.

## Kiểm tra thực tế

- Word cập nhật mục lục và xuất [28 trang](../BAO_CAO_GIUA_KY_V5.pdf). Kiểm số trang từ mục lục đến trang cuối, 8 bảng Word gồm một biểu đồ ô, 17 hình B01–17 tại trang 20–28.
- PowerPoint mở và xuất [25 slide](../slides/BAO_CAO_GIUA_KY_V5.pdf) 16:9, đủ 25 ghi chú tiếng Việt. Đã rút chữ vào khung slide 4 và thêm cặp yêu cầu, trả lời UDP. Đo lại trong PowerPoint không thấy chữ vượt chiều cao hoặc chiều rộng khung quá 1 point.
- Kết xuất và xem bản thu nhỏ từng trang và slide. Đọc PDF kiểm tra đánh số, ký tự lỗi và kiểm gói Office. So SHA-256 pixel RGB của cả 23 vùng ảnh Wireshark với ảnh nhúng trong từng tệp Office, đủ 23/23 ở mỗi tệp. Đây là kiểm tra tài liệu, không chạy lại 342 assertion hoặc đo lại truyền tệp.

## Giới hạn và bước tiếp

Ảnh chỉ là phần trích, chú thích slide có thể sửa độc lập. Xem PNG khi cần đọc chữ nhỏ. Không giải mã TLS, không công bố PCAPNG. Xác nhận người phụ trách, ngày thực tế, mẫu khoa và trình chiếu tại phòng. Thử LAN ba máy trước khi đánh giá hiệu năng. [Mã nguồn giữ nguyên](../../src/main/java/vn/doan/laptrinhmang/).
