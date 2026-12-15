# Chụp ảnh thật từ bản thu đã lưu

Mở File → Open trong Wireshark. Không cần bắt lại. Dùng U = evidence/ws-midterm-01/01-udp-discovery.pcapng, M = evidence/ws-midterm-02/04-multisource.pcapng, F = evidence/ws-midterm-02/05-failover.pcapng.

Với M/F, nếu chưa thấy HTTP, chọn Analyze → Decode As, đặt TCP port 19481 và 19482 thành HTTP trong phiên xem. Bật ghép TCP và HTTP body nếu cần. Giữ cột No., Time, Protocol, Info, thêm cổng và Stream Index bằng Apply as Column. Dán bộ lọc, Enter, chọn frame trong danh sách hoặc Ctrl+G. Thời gian tương đối tính từ frame đầu tệp. UTC+7 dùng cho timeline.

Kéo rộng phần chi tiết. Ẩn Packet Bytes và thân nhị phân, cắt thanh tiêu đề nếu có đường dẫn cá nhân. Dùng Snipping Tool chọn đúng vùng. Mỗi mục dưới ghi nội dung cần giữ và chú thích. Đối với WAITING và restart, chụp thêm hàng tương ứng trong timeline.csv hoặc journal.csv vì trạng thái nằm ở ứng dụng.

## 01. Tìm node · U

~~~text
udp && udp.port == 60180
~~~

Frame 1–6. Mở rộng UDP, Data (ASCII).

*Hai yêu cầu mang cùng nonce, hai instance trả lời. Các phản hồi lặp không làm tăng số nguồn.*

## 02. Bắt tay · M

~~~text
tcp.stream == 0 && frame.number <= 4
~~~

Frame 1–4 · stream 0. Mở rộng TCP → Flags, Sequence, Acknowledgment.

*Ba bước SYN, SYN-ACK, ACK hoàn tất trong 52,7 µs trước GET đầu tiên.*

## 03. Danh sách tệp · M

~~~text
frame.number in {4,8}
~~~

Frame 4, 8 · stream 0. Mở rộng HTTP → Host, Request URI, Response Code.

*R đọc ID trước khi lấy mô tả tệp.*

## 04. Manifest · M

~~~text
frame.number in {10,14}
~~~

Frame 10, 14 · stream 0. Mở rộng HTTP → Content-Length, Line-based text data.

*Manifest 885 byte mô tả 12 khối và hash dùng kiểm tra.*

## 05. Khối sẵn có · M

~~~text
frame.number in {37,43}
~~~

Frame 37, 43 · stream 0. Mở rộng HTTP → URI, Content-Type.

*R hỏi bitmap của A để chọn khối theo rarest-first.*

## 06. Ghép chunk · M

~~~text
frame.number in {50,204}
~~~

Frame 50, 204 · stream 0. Mở rộng TCP → Reassembled TCP Segments, HTTP → Content-Length.

*Một khối 1 MiB đi qua 26 đoạn trong bản thu này.*

## 07. Hai nguồn · M

~~~text
http.request && http.request.uri contains "/peer/chunk"
~~~

Frame 50 A · stream 0, 61 B · stream 3. Mở rộng TCP → Destination Port, HTTP → Request URI.

*Hai cổng đích cấp các khối khác nhau. Đối chiếu phản hồi 204 và 154 với bảng hash.*

## 08. Đổi nguồn · F

~~~text
frame.number in {195,196,256,257,275,276,287,357}
~~~

Frame 195/196 · 3/0, 256/257 · 4, 275/276 · 5, 287/357 · 7. Mở rộng TCP → Flags, HTTP → URI.

*A bị ngắt. Nhật ký nối lỗi khối 5 với GET thành công từ B.*

## 09. Chờ và thử lại · F

~~~text
frame.number in {368,369,372,373,386,387,388,389}
~~~

Frame 368–369 · 8, 372–373 · 10, 386–389 · 17/18. Mở rộng TCP → Flags, Time, Source/Destination Port.

*Cả hai cổng từ chối kết nối. Hai nhóm thử cách nhau khoảng 2 giây, khớp log WAITING.*

## 10. B trở lại · F

~~~text
frame.number in {424,551}
~~~

Frame 424, 551 · stream 30. Mở rộng HTTP → URI, Response Code.

*Khối 8 từ B được giữ trong checkpoint, tiến độ tăng lên 7/12.*

## 11. Sau restart · F

~~~text
frame.number in {594,596,676,678,758,794}
~~~

Frame 594 · 31, 596 · 33, 676 và 758/794 · 35, 678 · 36. Mở rộng TCP → Stream Index, HTTP → URI.

*R chỉ yêu cầu năm khối 9, 7, 6, 10, 11 sau Resume. Đối chiếu timeline và SHA-256 cuối.*
