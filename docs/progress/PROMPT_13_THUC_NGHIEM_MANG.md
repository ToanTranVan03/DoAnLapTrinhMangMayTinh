# 13 · Thực nghiệm mạng trên loopback

15/12/2026 · [Trạng thái chung](../../PROJECT_STATUS.md)

## 1. Mục tiêu

Kiểm tra chuỗi tìm node, tải đa nguồn và khôi phục qua dấu vết mạng, trạng thái ứng dụng và SHA-256.

## 2. Công việc đã thực hiện

Chạy JVM riêng, chỉ thu NPF_Loopback với hai đầu 127.0.0.1 và cổng nguồn thử. UDP dùng 19381/19382, TCP chính dùng 19481/19482. Không thu cổng quản trị của R. Đã dừng các tiến trình thử, ba node gốc vẫn HTTP 200 sau phiên.

## 3. Tệp tạo hoặc sửa

Sáu tài liệu và bảy CSV trong [wireshark](../wireshark/README.md). Năm PCAPNG và mẫu 12 MiB giữ ngoài Git.

## 4. Kết quả kiểm thử

Bắt tay stream 0 ở frame 1–3 của M trong 52,7 µs. M ghép đủ 23 cặp HTTP và kiểm hash 12 khối. F giữ 7 khối qua restart và chỉ tải 5 khối thiếu. Đã chạy 11 bộ lọc theo frame.

## 5. Số liệu

Ba bản chính U/M/F có 1.365 frame, 1.359 TCP, 6 UDP và 90 HTTP nằm trong TCP. Năm bản thu có 2.700 frame. M đạt 6/6 khối trong 8,969 s hoạt động. F đạt 2/10 trong 47,671 s hoạt động.

## 6. Minh chứng kỹ thuật

F ở WAITING khi đã nhận 6/12 khối. Retry tăng 9 → 17. B trở lại, tiến độ tăng lên 7. Sau restart R khôi phục PAUSED. Resume lấy 9, 7, 6, 10, 11. Hai đầu ra khớp ID dưới đây.

~~~text
f584e58c7d83b42956ae43a3e650a95e71aa3a13126182bff513fa53bc162e9e
~~~

## 7. Vấn đề phát hiện

Bản 04 đầu rơi 74 gói tại bộ thu. Có phản hồi UDP lặp. Không quan sát /peer/catalog.

## 8. Khắc phục

Thu lại TCP với bộ đệm 64 MiB. U/M/F đều báo 0 gói rơi. Giữ riêng thống kê lượt đầu, không suy ra mất gói đường truyền.

## 9. Hạn chế

Loopback, không có TLS trong các bản thu. Chưa có ảnh Wireshark. Bảng CSV cho phép kiểm tra chéo nhưng không thay thế PCAP khi cần phân tích độc lập từng byte.

## 10. Kiểm tra thủ công

Chụp các frame theo [hướng dẫn](../wireshark/HUONG_DAN_CHUP_MINH_CHUNG.md), đối chiếu UTC trong journal với UTC+7 của timeline.

## 11. Bước tiếp theo tại thời điểm đó

Lập kế hoạch thực nghiệm TLS riêng và LAN ba máy khi có đủ thiết bị.

## 12. Tài liệu và mã nguồn

[Phân tích giao thức](../wireshark/PHAN_TICH_TCP_UDP_HTTP.md) · [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) · [Wire](../../src/main/java/vn/doan/laptrinhmang/Wire.java) · [Số liệu](../wireshark/captures.csv)
