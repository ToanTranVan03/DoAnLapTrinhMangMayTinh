# Prompt 33 Hoàn thiện tài liệu giữa kỳ

Ngày 15/12/2026. Chuẩn bị báo cáo ngày 17/12/2026 trên cơ sở [kết quả đo nhiều node](PROMPT_32_NHIEU_NODE.md) và [phiên F6](PROMPT_31_NETBEANS_F6_V9.md). Đóng băng chức năng. Không thay đổi Java, Web, cấu hình IDE, dữ liệu hay phiên bản trước. Không chạy lại bộ thử hoặc benchmark.

## Sản phẩm

- [Chỉ mục FINAL](../FINAL_BAO_CAO_GIUA_KY/README.md) phân chia tám thư mục. Word V8 có 39 trang. PowerPoint V10 giữ nhận diện HUTECH với 34 slide chính và một phụ lục. Ảnh tổng quan, Office và PDF giữ tại máy.
- [Đối chiếu yêu cầu](../FINAL_BAO_CAO_GIUA_KY/08_CHECKLIST/DOI_CHIEU_YEU_CAU.md) dựa trên hai trang tính gốc. Đã kiểm tra tiêu đề RFC 768, 9293, 9110 và 8446 trực tiếp từ RFC Editor. Không thêm MSSV, không tự chấm điểm.
- [Bộ 80 câu](../FINAL_BAO_CAO_GIUA_KY/06_PHAN_BIEN/PHAN_BIEN_FINAL.md), kịch bản thuyết trình, kịch bản demo trực tiếp và dự phòng, phiếu A4 của Toàn và bốn tài liệu cá nhân. [Chỉ mục minh chứng](../FINAL_BAO_CAO_GIUA_KY/07_MINH_CHUNG/README.md) dùng lại tài liệu và CSV sẵn có.
- Cập nhật [trạng thái](../../PROJECT_STATUS.md) và [hồ sơ đánh giá](../../CHATGPT_REVIEW.md). Không đưa dữ liệu cá nhân ngoài nội dung nhóm, bản Excel, khóa, JSON thô, capture hay tài liệu Office vào Git.

## Kiểm tra và xử lý vấn đề

[Phiếu chất lượng](../FINAL_BAO_CAO_GIUA_KY/08_CHECKLIST/KIEM_TRA_CHAT_LUONG.md) ghi chi tiết. Đối chiếu bảy CSV, năm biểu đồ, 25 ca, 44 đầu ra, 24 lượt thuật toán, chín lần mở lại và log hồi quy 352 phép. Đã tính lại SHA-256 ba tệp F6. Không đổi số gốc. Thay mốc cũ 342 trong bảng Word bằng 352, cập nhật AcceptanceRegression từ 60 lên 70. Không so tốc độ bằng hai lượt 12 MiB có hạn mức khác nhau.

Bản V10 bị khóa khi trình chiếu. Chuẩn bị biểu đồ chỉnh sửa được ở bản tạm, cập nhật khi tệp đóng. PowerPoint chạy thử slide 10 trong cửa sổ, quan sát chỉ số 1–6 trước khi sang 11. Sau khi thoát, lời gọi đóng lại đối tượng báo đối tượng không còn tồn tại. Đã kiểm tra lại PPTX và PDF. Xuất phiếu từ vùng tạm bị treo nên chuyển sang đường dẫn tài liệu và xác minh đúng một trang A4. Đã kết xuất và xem lại 136 trang và slide, so nội dung 35 Notes với kịch bản và tài liệu cá nhân.

## Giới hạn và bước tiếp

Thời lượng 180 giây mỗi người là kế hoạch. Chưa bấm giờ, chiếu trên máy chiếu hay thử LAN vật lý. Kiểm tra lại ID trước buổi diễn, chỉ dùng mẫu mới nếu chưa có ở R. Tập phương án B khi không có dữ liệu phù hợp. Không đóng ZIP ở giai đoạn này.
