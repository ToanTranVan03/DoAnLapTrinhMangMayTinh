# Đánh giá độc lập • 15/12/2026

Bắt đầu từ [ma trận yêu cầu và mã](FINAL_REVIEW.md) và [trạng thái](PROJECT_STATUS.md). V4 là bản rà soát giữa kỳ. Không thay đổi logic Java.

|Giai đoạn|Đã kiểm tra|Còn thiếu|
|---|---|---|
|16|[17 bộ lọc và frame](docs/wireshark/CHECKLIST_17_ANH.md), sửa cách truyền dấu nháy ở mục 7|Điều khiển Windows không kết nối được. 0/17 ảnh Wireshark|
|17–18|[Maven CLI và JDI](docs/progress/PROMPT_17_NETBEANS_DEMO.md), 342 assertion trong 7 bộ, 4 JVM HTTP 200, 4 MiB chia 2+2 đúng hash|IDE, bật lại laptop và LAN nhiều máy|
|19|[Word](docs/BAO_CAO_GIUA_KY_V4.docx) · [PDF 16 trang](docs/BAO_CAO_GIUA_KY_V4.pdf)|Ảnh bản thu, mẫu khoa|
|20|[PowerPoint](docs/slides/BAO_CAO_GIUA_KY_V4.pptx) · [PDF 21 slide](docs/slides/BAO_CAO_GIUA_KY_V4.pdf), sửa chiều rộng chữ slide 8|Phân công thực tế, máy chiếu|
|21|[Tra mã và lời thoại](docs/ON_TAP_V4.md) · [60 câu](docs/PHAN_BIEN_V4.md) · [Demo](docs/DEMO_NETBEANS_V4.md)|[Thực hành](CHECKLIST_BAO_CAO.md) · [Việc thủ công](DANH_SACH_VIEC_CAN_LAM_THU_CONG.md)|

## Câu hỏi dành cho người đánh giá

1. Dùng [CSV khối](docs/wireshark/chunks.csv) và [báo cáo 12 MiB](docs/wireshark/BAO_CAO_THUC_NGHIEM.md) để kiểm hai khoảng GET giao nhau và phần bù của bảy khối sau restart. Kết luận nào cần thêm nhật ký?
2. Đối chiếu [TLS](docs/wireshark/tls15_summary.csv) và [Hello](docs/wireshark/tls15_handshakes.csv). Có chỗ nào nhầm bằng chứng client với nội dung nhìn thấy trên dây hoặc suy tốc độ từ hai lượt khác điều kiện?
3. So [đề bài](docs/YEU_CAU_GIUA_KY.md) với V4, nêu rõ trang hoặc slide còn thiếu, ưu tiên vấn đề ảnh hưởng khả năng bảo vệ. Không coi ảnh demo 128 MiB là bằng chứng của phép đo 12 MiB hoặc TLS 4.194.323 byte.
