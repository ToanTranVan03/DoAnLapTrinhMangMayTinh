# 17 ảnh Wireshark cần chụp

Danh sách kiểm tra, chưa phải ảnh đã chụp. Từ gốc project chạy lệnh dưới, thay 4 bằng số mục. Thêm -CheckOnly để kiểm tra bộ lọc và frame ngoại tuyến. Máy khác cần có đúng bản thu cục bộ. Script kiểm hash trước khi mở.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\open-wireshark-demo.ps1 -Shot 4
~~~

Giữ cột No., Time, Protocol, Info và TCP Stream Index. Nếu cần, Ctrl+G đến frame ghi bên dưới. Mở cây chi tiết, ẩn Packet Bytes, cắt đường dẫn cá nhân. Lưu vào evidence/screens/ theo tên gợi ý. Kiểm tra chữ ở mức chiếu 100%, ảnh trắng, ảnh trùng, mã frame và nội dung nhạy cảm trước khi chia sẻ. U/M/F dùng số 01–11 của [hướng dẫn mạng](HUONG_DAN_CHUP_MINH_CHUNG.md). Mục 12–17 ứng với 1–6 của [hướng dẫn TLS](HUONG_DAN_CAPTURE_TLS.md).

## 01 · udp.png

- [ ] evidence/ws-midterm-01/01-udp-discovery.pcapng · chọn frame **3**. UDP phát hiện hai instance, dùng nonce ghép đúng lượt.

~~~text
udp && udp.port == 60180
~~~

Frame 1–6. Mở rộng UDP, Data (ASCII).

*Hai yêu cầu mang cùng nonce, hai instance trả lời. Các phản hồi lặp không làm tăng số nguồn.*

## 02 · tcp.png

- [ ] evidence/ws-midterm-02/04-multisource.pcapng · chọn frame **2**. SYN chiếm một số thứ tự. ACK cuối mở đường cho HTTP.

~~~text
tcp.stream == 0 && frame.number <= 4
~~~

Frame 1–4 · stream 0. Mở rộng TCP → Flags, Sequence, Acknowledgment.

*Ba bước SYN, SYN-ACK, ACK hoàn tất trong 52,7 µs trước GET đầu tiên.*

## 03 · index.png

- [ ] evidence/ws-midterm-02/04-multisource.pcapng · chọn frame **8**. Index chỉ chứa định danh.

~~~text
frame.number in {4,8}
~~~

Frame 4, 8 · stream 0. Mở rộng HTTP → Host, Request URI, Response Code.

*R đọc ID trước khi lấy mô tả tệp.*

## 04 · manifest.png

- [ ] evidence/ws-midterm-02/04-multisource.pcapng · chọn frame **14**. Hash mô tả tệp và từng phần.

~~~text
frame.number in {10,14}
~~~

Frame 10, 14 · stream 0. Mở rộng HTTP → Content-Length, Line-based text data.

*Manifest 885 byte mô tả 12 khối và hash dùng kiểm tra.*

## 05 · bitmap.png

- [ ] evidence/ws-midterm-02/04-multisource.pcapng · chọn frame **43**. Bitmap báo khối nào có sẵn.

~~~text
frame.number in {37,43}
~~~

Frame 37, 43 · stream 0. Mở rộng HTTP → URI, Content-Type.

*R hỏi bitmap của A để chọn khối theo rarest-first.*

## 06 · chunk.png

- [ ] evidence/ws-midterm-02/04-multisource.pcapng · chọn frame **204**. TCP truyền luồng byte, ứng dụng tự đặt ranh giới.

~~~text
frame.number in {50,204}
~~~

Frame 50, 204 · stream 0. Mở rộng TCP → Reassembled TCP Segments, HTTP → Content-Length.

*Một khối 1 MiB đi qua 26 đoạn trong bản thu này.*

## 07 · hai-nguon.png

- [ ] evidence/ws-midterm-02/04-multisource.pcapng · chọn frame **61**. Phân biệt cổng dịch vụ với cổng client tạm.

~~~text
http.request && http.request.uri contains "/peer/chunk"
~~~

Frame 50 A · stream 0, 61 B · stream 3. Mở rộng TCP → Destination Port, HTTP → Request URI.

*Hai cổng đích cấp các khối khác nhau. Đối chiếu phản hồi 204 và 154 với bảng hash.*

## 08 · failover.png

- [ ] evidence/ws-midterm-02/05-failover.pcapng · chọn frame **287**. Đổi nguồn là quyết định của DownloadJob.

~~~text
frame.number in {195,196,256,257,275,276,287,357}
~~~

Frame 195/196 · 3/0, 256/257 · 4, 275/276 · 5, 287/357 · 7. Mở rộng TCP → Flags, HTTP → URI.

*A bị ngắt. Nhật ký nối lỗi khối 5 với GET thành công từ B.*

## 09 · waiting.png

- [ ] evidence/ws-midterm-02/05-failover.pcapng · chọn frame **389**. WAITING cần đối chiếu thêm nhật ký.

~~~text
frame.number in {368,369,372,373,386,387,388,389}
~~~

Frame 368–369 · 8, 372–373 · 10, 386–389 · 17/18. Mở rộng TCP → Flags, Time, Source/Destination Port.

*Cả hai cổng từ chối kết nối. Hai nhóm thử cách nhau khoảng 2 giây, khớp log WAITING.*

## 10 · khoi-phuc.png

- [ ] evidence/ws-midterm-02/05-failover.pcapng · chọn frame **551**. Nguồn trở lại cho phép tiến độ tăng.

~~~text
frame.number in {424,551}
~~~

Frame 424, 551 · stream 30. Mở rộng HTTP → URI, Response Code.

*Khối 8 từ B được giữ trong checkpoint, tiến độ tăng lên 7/12.*

## 11 · resume.png

- [ ] evidence/ws-midterm-02/05-failover.pcapng · chọn frame **758**. Khối đúng hash không cần tải lại sau restart.

~~~text
frame.number in {594,596,676,678,758,794}
~~~

Frame 594 · 31, 596 · 33, 676 và 758/794 · 35, 678 · 36. Mở rộng TCP → Stream Index, HTTP → URI.

*R chỉ yêu cầu năm khối 9, 7, 6, 10, 11 sau Resume. Đối chiếu timeline và SHA-256 cuối.*

## 12 · http.png

- [ ] evidence/tls15/http.pcapng · chọn frame **22**. HTTP rõ để lộ URI.

~~~text
http.request
~~~

Kết quả lọc — 4, 10, 16, 22, 33, 35, 37, 187. Chọn frame 22 → Hypertext Transfer Protocol → Request URI.

**Lời trình bày** — Em đọc được GET và đường dẫn /peer/chunk. Hai yêu cầu manifest và năm yêu cầu khối đều hiện rõ.

## 13 · tls-hello.png

- [ ] evidence/tls15/https.pcapng · chọn frame **6**. Phiên bản chọn nằm trong supported_versions.

~~~text
tcp.stream == 0 && (tls.handshake.type == 1 || tls.handshake.type == 2)
~~~

Kết quả lọc — 4, 6. Mở Transport Layer Security → Handshake Protocol: Client Hello tại 4, rồi Server Hello tại 6. Mở Cipher Suite và Extension: supported_versions.

**Lời trình bày** — Client đề xuất các lựa chọn. ServerHello chọn TLS 1.3 và TLS_AES_256_GCM_SHA384. Không đọc phiên bản từ trường tương thích 0x0303.

## 14 · ban-ma.png

- [ ] evidence/tls15/https.pcapng · chọn frame **10**. Loại ngoài 23 có thể chứa cả thông điệp bắt tay.

~~~text
tcp.stream == 0 && tls.record.opaque_type == 23
~~~

Kết quả lọc — 10, 14, 16, 18, 20, 22, 1184, 1186, 1190. Chụp danh sách Application Data và phần TLS Record Layer.

**Lời trình bày** — Em vẫn thấy cổng và thời điểm. Khi không giải mã, em không thể gán từng bản ghi cho một chunk. Loại ngoài 23 còn có thể chứa thông điệp bắt tay hoặc cảnh báo.

## 15 · thieu-chung-thu.png

- [ ] evidence/tls15/mtls.pcapng · chọn frame **16**. ServerHello không đảm bảo client qua xác thực.

~~~text
tcp.stream == 0 && frame.number in {4,6,16,19}
~~~

Kết quả lọc — 4, 6, 16, 19. Hiện cả hai Hello, FIN và RST. Đặt cạnh dòng no_client_cert trong CSV và kết quả client trong nhật ký 15.

**Lời trình bày** — Client thiếu chứng thư vẫn nhận ServerHello rồi kết nối đóng trước khi có phản hồi HTTP. Riêng FIN hoặc RST không chỉ ra lý do xác thực.

## 16 · co-chung-thu.png

- [ ] evidence/tls15/mtls.pcapng · chọn frame **25**. Đối chứng HTTP 200 phải lấy từ client.

~~~text
tcp.stream == 1 && tls.handshake.type in {1,2}
~~~

Kết quả lọc — 23, 25. Mở ServerHello, giữ cột tcp.stream. Đối chiếu hàng trusted_client_cert và kết quả HTTP 200 từ client.

**Lời trình bày** — Em thử lại cùng máy chủ, cùng đường dẫn, lần này có chứng thư tin cậy. Client đọc được đúng ID. HTTP 200 đến từ phép thử ứng dụng, không đọc từ bản mã.

## 17 · tai-mtls.png

- [ ] evidence/tls15/mtls.pcapng · chọn frame **50**. Hash của tệp nhận kiểm tra độc lập với mã hóa.

~~~text
tcp.stream == 2 && tls.handshake.type in {1,2}
~~~

Kết quả lọc — 48, 50. Chụp cổng client 60038 và cổng nguồn 19583. Ghép với dòng mtls trong bảng tổng hợp.

**Lời trình bày** — Sau hai phép thử đối chứng là phiên Java tải tệp. Máy nhận hoàn thành năm khối, hash đầu ra khớp nguồn. Stream 2 chỉ là một phần của lượt tải.
