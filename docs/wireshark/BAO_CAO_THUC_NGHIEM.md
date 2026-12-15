# Kết quả truyền 12 MiB và phục hồi khi mất nguồn

**Câu hỏi:** Có bằng chứng A và B thực sự cung cấp khối, và R có giữ phần đã kiểm tra sau gián đoạn hay không? [Sơ đồ và cách chạy](README.md) · [Phân tích giao thức](PHAN_TICH_TCP_UDP_HTTP.md)

## Chất lượng phép đo

| Lượt | PCAPNG | Byte | Frame | TCP | UDP | HTTP | GET | Phản hồi | FIN | RST | TCP retrans. | Rơi khi thu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 01-udp-discovery.pcapng | 1388 | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 01 | 04-multisource.pcapng | 10340960 | 463 | 463 | 0 | 39 | 23 | 16 | 8 | 0 | 0 | 74 |
| 01 | 05-failover.pcapng | 20007696 | 872 | 872 | 0 | 48 | 24 | 24 | 0 | 38 | 0 | 0 |
| 02 | 04-multisource.pcapng | 12642564 | 559 | 559 | 0 | 46 | 23 | 23 | 8 | 0 | 0 | 0 |
| 02 | 05-failover.pcapng | 17903792 | 800 | 800 | 0 | 44 | 22 | 22 | 3 | 38 | 0 | 0 |

Ba tệp chính U/M/F có **1.365 frame** gồm 1.359 TCP và 6 UDP, 90 frame được nhận diện HTTP trong TCP. Toàn bộ 5 tệp có **2.700 frame** gồm 2.694 TCP và 6 UDP, 177 frame HTTP. Không cộng HTTP lần thứ hai. Đếm theo frame chứa lớp http sau Decode As và ghép TCP. Cột retrans. đếm cờ phân tích tcp.analysis.retransmission. Gói rơi trong bộ thu không phải bằng chứng mất dữ liệu trên TCP. Lượt M thay thế bản 04 đầu bị rơi gói, không dùng bản thiếu để tính tỷ lệ. [Chi tiết](captures.csv)

## Tệp và đối chứng

lab12.bin · 12.582.912 byte · 12 khối × 1.048.576 byte. SHA-256 hai bản nguồn, ID manifest và hai kết quả nhận M/F khớp nhau.

~~~text
f584e58c7d83b42956ae43a3e650a95e71aa3a13126182bff513fa53bc162e9e
~~~

| Lượt | A | B | Thời gian hoạt động của job | Từ gọi tải đến quan sát hoàn tất |
|---|---|---|---:|---:|
| M | 6 MiB · 50% | 6 MiB · 50% | 8,969 s | 9,143 s |
| F | 2 MiB · 16,67% | 10 MiB · 83,33% | 47,671 s | 48,356 s |

Mốc hoạt động có tính thời gian chờ nguồn khi job vẫn chạy. Thời gian thực gồm gọi API, thăm dò, tạm dừng và khởi động lại nếu có. Không dùng hai lượt khác cấu hình này để kết luận lịch tải nào nhanh hơn. Lượt đầu 19381/19382 cho 6/6 và 1/11 khối, cả hai tệp nhận cũng khớp SHA-256.

## M · Ghép từng yêu cầu với phản hồi

| Khối | Nguồn | Cổng máy chủ | Stream | GET | HTTP 200 | Giờ GET | Giờ ghép xong | Byte | Hash đĩa |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | A | 19481 | 0 | 50 | 204 | 11:12:37.751441 | 11:12:37.761217 | 1048576 | Khớp |
| 1 | B | 19482 | 3 | 61 | 154 | 11:12:37.752138 | 11:12:37.757789 | 1048576 | Khớp |
| 2 | A | 19481 | 2 | 59 | 164 | 11:12:37.752069 | 11:12:37.757963 | 1048576 | Khớp |
| 3 | B | 19482 | 1 | 49 | 193 | 11:12:37.751441 | 11:12:37.761024 | 1048576 | Khớp |
| 4 | B | 19482 | 1 | 222 | 302 | 11:12:40.724303 | 11:12:40.732355 | 1048576 | Khớp |
| 5 | A | 19481 | 2 | 223 | 266 | 11:12:40.724304 | 11:12:40.730421 | 1048576 | Khớp |
| 6 | B | 19482 | 3 | 228 | 372 | 11:12:40.728990 | 11:12:40.735652 | 1048576 | Khớp |
| 7 | A | 19481 | 0 | 226 | 336 | 11:12:40.727523 | 11:12:40.733402 | 1048576 | Khớp |
| 8 | A | 19481 | 2 | 390 | 484 | 11:12:43.665054 | 11:12:43.670317 | 1048576 | Khớp |
| 9 | B | 19482 | 3 | 394 | 479 | 11:12:43.666547 | 11:12:43.670258 | 1048576 | Khớp |
| 10 | A | 19481 | 0 | 392 | 535 | 11:12:43.665631 | 11:12:43.671372 | 1048576 | Khớp |
| 11 | B | 19482 | 1 | 396 | 528 | 11:12:43.666794 | 11:12:43.671260 | 1048576 | Khớp |

Đối chiếu http.request_in, cổng trả lời và chỉ số URI. Cột phản hồi là frame TShark ghép xong thông điệp. Dashboard báo 6/6, 0 lỗi, 0 retry. Hash từng .chunk trên đĩa đã đối chiếu manifest M frame 14. [Bảng chi tiết](chunks.csv)

## F · Mất nguồn, chờ và phục hồi

| Giờ UTC+7 | Mốc | Trạng thái | Khối | A | B | Retry | Đổi nguồn | Lỗi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 11:12:54.994253 | discover2 |  |  |  |  |  |  |  |
| 11:12:54.994446 | download2 |  |  |  |  |  |  |  |
| 11:13:05.482040 | both | DOWNLOADING | 3 | 2 | 1 | 0 | 0 | 0 |
| 11:13:05.493804 | stop A |  |  |  |  |  |  |  |
| 11:13:16.015809 | B alone | DOWNLOADING | 5 | 2 | 3 | 2 | 2 | 2 |
| 11:13:16.036037 | stop B |  |  |  |  |  |  |  |
| 11:13:16.244298 | waiting | WAITING | 6 | 2 | 4 | 9 | 7 | 13 |
| 11:13:19.658561 | retry | WAITING | 6 | 2 | 4 | 17 | 11 | 21 |
| 11:13:19.864741 | start B |  |  |  |  |  |  |  |
| 11:13:29.015583 | B returned | DOWNLOADING | 7 | 2 | 5 | 23 | 13 | 23 |
| 11:13:29.203673 | paused | PAUSED | 7 | 2 | 5 | 23 | 13 | 23 |
| 11:13:29.250960 | checkpoint |  |  |  |  |  |  |  |
| 11:13:29.264642 | stop R |  |  |  |  |  |  |  |
| 11:13:29.520254 | start R |  |  |  |  |  |  |  |
| 11:13:29.551086 | restored | PAUSED | 7 | 2 | 5 | 23 | 13 | 23 |
| 11:13:29.558041 | resume |  |  |  |  |  |  |  |
| 11:13:43.350797 | finish R2 | COMPLETED | 12 | 2 | 10 | 29 | 16 | 26 |
| 11:13:43.385862 | hash R2 |  |  |  |  |  |  |  |
| 11:13:43.397259 | stop B |  |  |  |  |  |  |  |
| 11:13:43.409012 | stop R |  |  |  |  |  |  |  |

- Sau khi A dừng, log khối 5 báo kết nối tới A bị từ chối lúc 11:13:05.916. R yêu cầu lại từ B ở frame 287, phản hồi 357, xác minh lúc 11:13:15.989. B tăng từ 1 lên 3 khối trước khi bị dừng. Có thêm một khối được xác nhận giữa hai lần đọc trạng thái.
- Hai lần ghi WAITING trong log lúc 11:13:16.209 và 11:13:18.232. Bộ đếm retry tăng 9 → 17 giữa hai lần lấy trạng thái. Khởi động lại B lúc 11:13:19.865, R tự tải tiếp, tiến độ lên 7/12.
- Pause rồi dừng JVM R. Trước và sau khởi động lại, 7 tệp khối 0, 1, 2, 3, 4, 5, 8 giữ nguyên SHA-256. R khôi phục PAUSED, chỉ tiếp tục sau lệnh Resume. Các GET sau đó lấy 9, 7, 6, 10, 11. Đúng 5 khối thiếu. Đầu ra cuối khớp nguồn.
- F có 17 GET chunk cho 12 khối hữu ích. Dữ liệu đã tới ngăn xếp TCP có thể chưa được ứng dụng xác minh khi bị ngắt. Bộ đếm lỗi cũng gồm lần kết nối hỏng trước khi có HTTP GET. [Nhật ký](journal.csv) · [Thời điểm](timeline.csv)

## Giới hạn

Một laptop, cùng đồng hồ và bộ nhớ, địa chỉ 127.0.0.1. Dừng JVM không tương đương rút cáp hay khởi động lại hệ điều hành. Không có thí nghiệm HTTPS. Không đo mất gói Wi-Fi. Khi có ba máy, dùng IP LAN và cổng riêng trên mạng được phép, thử discovery broadcast, lặp A/B/A+B cùng kích thước và giới hạn, ghi trung vị nhiều lần, kiểm tra đóng góp và hash. Tách kết quả đó khỏi loopback.
