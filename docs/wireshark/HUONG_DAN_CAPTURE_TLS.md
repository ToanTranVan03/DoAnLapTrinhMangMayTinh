# Đọc bản thu HTTP, HTTPS và mTLS · Giai đoạn 15

Dùng **File → Open** trong Wireshark 5.0.0, không khởi động capture mới. Tệp chỉ có trên laptop trong thư mục **evidence/tls15/** ở gốc project. Đối chiếu tên, dung lượng và SHA-256 với [bảng tổng hợp](tls15_summary.csv). Xem [18 cặp Hello](tls15_handshakes.csv) và [nhật ký kết quả](../progress/PROMPT_15_CAPTURE_TLS.md).

1. Mở đúng tệp bên dưới. Mỗi tệp đánh số frame và TCP stream riêng. Nếu Wireshark không nhận giao thức, chọn gói TCP → Analyze → Decode As → TCP port, đặt 19581 thành HTTP hoặc 19582/19583 thành TLS theo tệp.
2. Mở Transmission Control Protocol, nhấp phải Stream index → Apply as Column. Giữ cột No., Time, Protocol, Info. Dán bộ lọc vào Display Filter và nhấn Enter. Dùng Ctrl+G để chọn số frame nếu cần.
3. Chụp danh sách gói và phần chi tiết đã mở bằng Snipping Tool. Ẩn Packet Bytes, đường dẫn máy và mọi chi tiết định danh thừa. Không công khai tệp thô. Các dòng bên dưới là hướng dẫn chụp, chưa phải ảnh đã chụp.

## Ảnh 1 · http.pcapng · cổng 19581

~~~text
http.request
~~~

Kết quả lọc — 4, 10, 16, 22, 33, 35, 37, 187. Chọn frame 22 → Hypertext Transfer Protocol → Request URI.

**Lời trình bày** — Em đọc được GET và đường dẫn /peer/chunk. Hai yêu cầu manifest và năm yêu cầu khối đều hiện rõ.

## Ảnh 2 · https.pcapng · cổng 19582

~~~text
tcp.stream == 0 && (tls.handshake.type == 1 || tls.handshake.type == 2)
~~~

Kết quả lọc — 4, 6. Mở Transport Layer Security → Handshake Protocol: Client Hello tại 4, rồi Server Hello tại 6. Mở Cipher Suite và Extension: supported_versions.

**Lời trình bày** — Client đề xuất các lựa chọn. ServerHello chọn TLS 1.3 và TLS_AES_256_GCM_SHA384. Không đọc phiên bản từ trường tương thích 0x0303.

## Ảnh 3 · https.pcapng · cổng 19582

~~~text
tcp.stream == 0 && tls.record.opaque_type == 23
~~~

Kết quả lọc — 10, 14, 16, 18, 20, 22, 1184, 1186, 1190. Chụp danh sách Application Data và phần TLS Record Layer.

**Lời trình bày** — Em vẫn thấy cổng và thời điểm. Khi không giải mã, em không thể gán từng bản ghi cho một chunk. Loại ngoài 23 còn có thể chứa thông điệp bắt tay hoặc cảnh báo.

## Ảnh 4 · mtls.pcapng · cổng 19583

~~~text
tcp.stream == 0 && frame.number in {4,6,16,19}
~~~

Kết quả lọc — 4, 6, 16, 19. Hiện cả hai Hello, FIN và RST. Đặt cạnh dòng no_client_cert trong CSV và kết quả client trong nhật ký 15.

**Lời trình bày** — Client thiếu chứng thư vẫn nhận ServerHello rồi kết nối đóng trước khi có phản hồi HTTP. Riêng FIN hoặc RST không chỉ ra lý do xác thực.

## Ảnh 5 · mtls.pcapng · cổng 19583

~~~text
tcp.stream == 1 && tls.handshake.type in {1,2}
~~~

Kết quả lọc — 23, 25. Mở ServerHello, giữ cột tcp.stream. Đối chiếu hàng trusted_client_cert và kết quả HTTP 200 từ client.

**Lời trình bày** — Em thử lại cùng máy chủ, cùng đường dẫn, lần này có chứng thư tin cậy. Client đọc được đúng ID. HTTP 200 đến từ phép thử ứng dụng, không đọc từ bản mã.

## Ảnh 6 · mtls.pcapng · cổng 19583

~~~text
tcp.stream == 2 && tls.handshake.type in {1,2}
~~~

Kết quả lọc — 48, 50. Chụp cổng client 60038 và cổng nguồn 19583. Ghép với dòng mtls trong bảng tổng hợp.

**Lời trình bày** — Sau hai phép thử đối chứng là phiên Java tải tệp. Máy nhận hoàn thành năm khối, hash đầu ra khớp nguồn. Stream 2 chỉ là một phần của lượt tải.

## Giải thích bảng CSV

Mỗi hàng handshakes ghi một stream, frame của hai Hello, cổng, thời gian chênh giữa hai Hello theo mili giây, trường phiên bản tương thích, phiên bản chọn, bộ mã và số frame có loại ngoài 23, FIN hoặc RST. delta_hello_ms không đo toàn bộ thời gian xác thực. scenario lấy từ thứ tự chạy client, không phải trường của TLS. Bảng summary đếm theo frame, không theo số bản ghi TLS. Cột receiver là cổng dịch vụ điều khiển của R, khác cổng tạm khi R làm client.
