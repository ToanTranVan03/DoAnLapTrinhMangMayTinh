# CK04 — Giới hạn, bảo mật và nội dung video

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Không đánh đồng nhiều JVM một laptop với nhiều máy vật lý.

## Phạm vi và giới hạn

- F6 GUI và LAN vật lý CK03.2/CK04 đang tạm hoãn, chưa nghiệm thu. Kết quả CLI và trình duyệt headless là phạm vi đã thực hiện.
- SQLite lưu metadata, không chứa payload/chunk, khóa, mã ghép nối, token, mật khẩu hoặc keystore. Metadata/tên/đường dẫn là dữ liệu quản trị riêng, không đưa database lên Git.
- Các file quyền/pin/truststore của CK03.2 tiếp tục là căn cứ bảo mật; node_metadata không được cấp quyền cho peer. Thu hồi không tự bỏ TLS và không tự đổi HTTP.
- Xác thực ở đầu mỗi yêu cầu dữ liệu; request đã được chấp nhận trước thu hồi có thể hoàn tất. Sau thu hồi, yêu cầu mới bị từ chối và nguồn còn hợp lệ mới có thể cung cấp dữ liệu.
- Lịch sử là một phiên logic theo SHA-256, gồm các lần tiếp tục/recovery; không tạo một bản ghi giả cho mỗi lần bấm nút. Tên khác cùng nội dung được gộp; Lưu tên khác là thao tác rõ ràng.
- Nguồn hiển thị endpoint quan sát, không tự gán tên/UUID/khóa chưa được xác minh. Detail có thông tin receiver cục bộ khi có.
- Snapshot khoảng 500 ms; checkpoint có thể mới hơn database sau crash. Khối phải qua SHA-256 thực tế. Nhật ký đọc cửa sổ sự kiện giới hạn, không phải audit log đầy đủ từng request.
- startedAt của dữ liệu cũ thiếu bằng chứng giữ 0/Chưa có. ETA chỉ có khi tốc độ thực đủ dữ liệu. Tốc độ từng phiên có burst tới kích thước chunk; không phải giới hạn theo từng gói.
- Thay thế đích cần xác nhận; tránh ghi đè khi đích đã thay đổi. Trên hệ thống tệp không có atomic move có fallback move thường. Giới hạn độ dài đường dẫn còn phụ thuộc Windows.
- Mở thư mục cần Desktop trên máy chạy node; môi trường headless có thể từ chối và trả thông báo. Đường dẫn do node chọn, API không nhận lệnh thực thi.
- Chưa benchmark nhiều laptop, độ bền khi mất điện vật lý hoặc nhiều tiến trình đồng thời cố dùng cùng một data root. Mỗi node phải có kho và DB riêng.
- Không xuất Word/PDF/PPTX, không tạo Portable/ZIP CK04. Các ZIP giữa kỳ/CK03.2 và FINAL_V4 giữ nguyên.
- Chưa triển khai CK05. Cần nghiệm thu LAN/F6 vào giai đoạn phù hợp, không đánh dấu xong vì CLI thành công.

## Nội dung có thể dùng cho video cuối kỳ

1. Quay thật: checkbox nhiều tệp, hàng đợi 10 tệp, 1/2/4 phiên, thay ưu tiên và nhường slot WAITING.
2. Quay thật: lịch sử, bộ lọc, chi tiết nguồn, xuất CSV/JSON và sự khác biệt Ẩn lịch sử/Bỏ mục hoàn tất.
3. Quay thật: dừng nguồn, WAITING, restart JVM, RECOVERY và SHA-256. Chú thích rõ đây là mô phỏng gián đoạn tiến trình, không phải mất điện.
4. Animation được gắn nhãn Mô phỏng: slot cấp cho tệp; 4 worker lấy chunk; checkpoint/SQLite khác nhau; kiểm SHA từng khối; J-PAKE chỉ ghép nối, mTLS bảo vệ dữ liệu.
5. Đặt cạnh nhau HTTP học tập/Wireshark và HTTPS/TLS/mTLS thật. Không dùng hoạt cảnh thay cho bằng chứng packet hoặc tạo số tốc độ/khối giả.
6. Dùng ảnh trong evidence và JSON cùng lượt chạy. Che mã/token trước khi chia sẻ; không đưa database, private key hoặc capture thô lên GitHub.

Chưa tạo video CK04; nội dung này là gợi ý sử dụng chức năng đã có, không phải minh chứng một video đã xuất.
