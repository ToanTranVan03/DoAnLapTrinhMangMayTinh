# Cách đọc 17 ảnh Wireshark

Ảnh là phần trích giữ nguyên pixel. Bấm vào ảnh để phóng to. Mỗi mục ghi frame chọn màu xanh, bộ lọc và các frame liên quan. Cột No. là số thứ tự trong từng bản thu, Time là thời gian tương đối, Delta là độ chênh, Length tính cả phần đầu được thu. Destination Port chỉ máy phục vụ khi đọc chiều GET. Phần Info có thể bị rút gọn. Mở cây HTTP và trường Request URI trong bản gốc khi cần.

[UDP](wireshark/udp.csv) · [Khối](wireshark/chunks.csv) · [Lịch sự kiện UTC+7](wireshark/timeline.csv) · [Nhật ký UTC](wireshark/journal.csv) · [TLS](wireshark/tls15_handshakes.csv) · [Kết quả truyền](wireshark/tls15_summary.csv) · [Phép thử client](wireshark/HUONG_DAN_CAPTURE_TLS.md)

Tất cả trên loopback. Ảnh 01 thuộc lượt tìm nguồn. 02–07 và 08–11 thuộc hai lượt 12 MiB khác nhau. 12–17 thuộc đối chứng 4.194.323 byte. Demo NetBeans 128 MiB không dùng các số frame này. Với bản thu cục bộ, chạy ./open-wireshark-demo.ps1 -Shot 1 và thay số tùy mục. Đọc lại bằng TShark với -CheckOnly nếu cần.

## 01. Tìm nguồn bằng UDP

Nhận diện hai dịch vụ trên cùng địa chỉ. Bản thu **01-udp-discovery.pcapng**, chọn **3**, đọc 1–2, 3–6.

~~~text
udp && udp.port == 60180
~~~

![Tìm nguồn bằng UDP 01](images/wireshark-v5/01.png)

![Tìm nguồn bằng UDP 01a](images/wireshark-v5/01a.png)

Ở ảnh bổ sung, 60180 gửi 51 byte dữ liệu tới 19381 và 19382. Frame 3 trả 86 byte về 60180. Bảng udp.csv cho thấy mã đối chiếu giống nhau.

**Kết luận và giới hạn** — Bốn phản hồi đến từ hai định danh. Mã đối chiếu giúp ghép lượt hỏi, không xác thực danh tính.

**Tra mã** — [PeerDiscovery.find](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java), [PeerDiscovery.listen](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java)

## 02. Bắt tay ba bước TCP

Xác định kết nối trước HTTP. Bản thu **04-multisource.pcapng**, chọn **2**, đọc 1 → 2 → 3 → 4.

~~~text
tcp.stream == 0 && frame.number <= 4
~~~

![Bắt tay ba bước TCP 02](images/wireshark-v5/02.png)

Cổng 58744 gửi SYN tới 19481. Ở frame 2, SYN/ACK có Seq=0, Ack=1 theo số tương đối. ACK ở frame 3 đi trước GET ở frame 4.

**Kết luận và giới hạn** — TCP thiết lập luồng trước yêu cầu. Bắt tay thành công chưa bảo đảm máy chủ trả đúng tệp.

**Tra mã** — [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java), [LanNode.start](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## 03. Danh mục HTTP

Ghép một yêu cầu với phản hồi. Bản thu **04-multisource.pcapng**, chọn **8**, đọc 4 → 8.

~~~text
frame.number in {4,8}
~~~

![Danh mục HTTP 03](images/wireshark-v5/03.png)

Đọc cột Info. GET /peer/index dùng HTTP/1.1. Frame 8 trả 200 OK, kiểu text/plain. Phần chi tiết của ảnh gốc cho biết Wireshark đã ghép hai đoạn TCP.

**Kết luận và giới hạn** — Nguồn trả được danh mục ID. Cần hỏi tiếp manifest để biết cấu trúc tệp.

**Tra mã** — [LanNode.discover](../src/main/java/vn/doan/laptrinhmang/LanNode.java), [LanNode.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## 04. Manifest của tệp

Kiểm tra mô tả mà R dùng để kiểm khối. Bản thu **04-multisource.pcapng**, chọn **14**, đọc 10 → 14.

~~~text
frame.number in {10,14}
~~~

![Manifest của tệp 04](images/wireshark-v5/04.png)

Đọc tham số id trong GET /peer/manifest. Phản hồi 200 có phần thân 885 byte theo bản thu. Bản gốc hiển thị các hash khối của tệp 12 MiB.

**Kết luận và giới hạn** — R lấy được thông tin đối chiếu. Nếu chưa tin nguồn, chỉ kiểm hash theo manifest này chưa đủ xác thực tác giả.

**Tra mã** — [LanNode.remoteManifest](../src/main/java/vn/doan/laptrinhmang/LanNode.java), [Manifest.decode](../src/main/java/vn/doan/laptrinhmang/Manifest.java)

## 05. Bitmap khối sẵn có

Đọc thông báo nguồn có thể cấp khối nào. Bản thu **04-multisource.pcapng**, chọn **43**, đọc 37 → 43.

~~~text
frame.number in {37,43}
~~~

![Bitmap khối sẵn có 05](images/wireshark-v5/05.png)

![Bitmap khối sẵn có 05b](images/wireshark-v5/05b.png)

GET có format=bitmap. Sau LANFILE-AVAIL/1 và ID là số 12 và /w8=. Giải mã Base64 được FF 0F. BitSet của Java đọc 12 bit đầu đều bật.

**Kết luận và giới hạn** — Nguồn báo có đủ 12 khối tại lúc hỏi. Bitmap có thể cũ hoặc khác dữ liệu thật khi R tải.

**Tra mã** — [Availability.decode](../src/main/java/vn/doan/laptrinhmang/Availability.java), [ChunkPlanner.refresh](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)

## 06. Một khối qua nhiều đoạn TCP

Phân biệt độ dài gói với độ dài khối. Bản thu **04-multisource.pcapng**, chọn **204**, đọc 50 → 204.

~~~text
frame.number in {50,204}
~~~

![Một khối qua nhiều đoạn TCP 06](images/wireshark-v5/06.png)

![Một khối qua nhiều đoạn TCP 06b](images/wireshark-v5/06b.png)

GET chỉ rõ index=0. Frame 204 dài 52 byte nhưng Content-Length là 1.048.576 byte. Chi tiết tái lắp và chunks.csv cho biết có 26 đoạn TCP.

**Kết luận và giới hạn** — Wireshark hiển thị phản hồi đã ghép ở gói cuối. Bảng khối xác nhận hash trên đĩa, riêng HTTP 200 chưa chứng minh điều này.

**Tra mã** — [DownloadJob.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [Manifest.length](../src/main/java/vn/doan/laptrinhmang/Manifest.java)

## 07. Hai nguồn cùng truyền

Xác định máy cấp dữ liệu và thời gian giao nhau. Bản thu **04-multisource.pcapng**, chọn **61**, đọc 50 → 204 và 61 → 154.

~~~text
http.request && http.request.uri contains "/peer/chunk"
~~~

![Hai nguồn cùng truyền 07](images/wireshark-v5/07.png)

Đọc Destination Port của các GET. A dùng 19481, B dùng 19482. Frame 61 hỏi khối 1. Theo chunks.csv, B trả xong trước khi A trả xong khối 0.

**Kết luận và giới hạn** — Bảng hash xác nhận A và B mỗi bên sáu khối. Lọc GET chỉ cho thấy phía yêu cầu. Không suy ra tốc độ tăng gấp đôi.

**Tra mã** — [DownloadJob.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [ChunkPlanner.candidates](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)

## 08. Chuyển nguồn khi mất A

Theo dõi yêu cầu gửi lại tới B. Bản thu **05-failover.pcapng**, chọn **287**, đọc 195–196, 256–257, 275–276, 287 → 357.

~~~text
frame.number in {195,196,256,257,275,276,287,357}
~~~

![Chuyển nguồn khi mất A 08](images/wireshark-v5/08.png)

A ở cổng 19481 trả RST. GET 287 tới 19482 có index=5, phản hồi 357 là 200 OK. Nhật ký ghi dừng A lúc 11:13:05 và số khối từ B tiếp tục tăng.

**Kết luận và giới hạn** — Kết hợp nhật ký với yêu cầu thành công ở B cho thấy chuyển nguồn. RST riêng lẻ không giải thích vì sao kết nối bị đóng.

**Tra mã** — [DownloadJob.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java)

## 09. Chờ và thử lại

Liên hệ các lần kết nối lỗi với WAITING. Bản thu **05-failover.pcapng**, chọn **389**, đọc 368–369, 372–373, 386–389.

~~~text
frame.number in {368,369,372,373,386,387,388,389}
~~~

![Chờ và thử lại 09](images/wireshark-v5/09.png)

Hai cổng 19481 và 19482 đều có SYN rồi RST/ACK. Đợt kế tiếp cách khoảng hai giây. timeline.csv ghi 6/12 khối, bộ đếm retry tăng từ 9 lên 17.

**Kết luận và giới hạn** — WAITING do ứng dụng ghi. Số lần thử lại của job không phải số lần TCP truyền lại đoạn bị mất.

**Tra mã** — [DownloadJob.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)

## 10. B hoạt động trở lại

Kiểm tra khả năng tiếp tục sau thời gian chờ. Bản thu **05-failover.pcapng**, chọn **551**, đọc 424 → 551.

~~~text
frame.number in {424,551}
~~~

![B hoạt động trở lại 10](images/wireshark-v5/10.png)

![B hoạt động trở lại 10b](images/wireshark-v5/10b.png)

Request in frame dẫn về 424. Request URI có index=8. Từ cổng 19482, B trả 1.048.576 byte. Nhật ký ghi B bật lại lúc 11:13:19 và R đạt 7/12 lúc 11:13:29.

**Kết luận và giới hạn** — Tiến độ tăng thêm một khối sau khi B trở lại. Lúc này R vẫn đang chạy, chưa có bước mở lại từ đĩa.

**Tra mã** — [DownloadJob.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.checkpoint](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)

## 11. Khôi phục từ checkpoint

Đối chiếu tập khối còn thiếu sau restart. Bản thu **05-failover.pcapng**, chọn **758**, đọc 594, 596, 676, 678, 758 → 794.

~~~text
frame.number in {594,596,676,678,758,794}
~~~

![Khôi phục từ checkpoint 11](images/wireshark-v5/11.png)

![Khôi phục từ checkpoint 11b](images/wireshark-v5/11b.png)

R kiểm lại 0–5 và 8, ở PAUSED với 7/12. Sau Resume, năm GET hỏi 9, 7, 6, 10 và 11. Phần chi tiết của 758 chỉ rõ index=11, phản hồi ở 794.

**Kết luận và giới hạn** — Năm chỉ số là phần bù của bảy khối đã lưu. Kết luận dựa cả vào journal.csv và timeline.csv. Gói tin không cho biết trực tiếp nội dung ổ đĩa.

**Tra mã** — [DownloadJob.validateSaved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.start](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.assemble](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)

## 12. HTTP đọc được đường dẫn

Lập đối chứng cho hai chế độ mã hóa. Bản thu **http.pcapng**, chọn **22**, đọc 4, 10, 16, 22, 33, 35, 37, 187.

~~~text
http.request
~~~

![HTTP đọc được đường dẫn 12](images/wireshark-v5/12.png)

Ở cổng 19581 có tám GET đọc được. Frame 22 chứa /peer/chunk và index=3. Năm yêu cầu khối phục vụ tệp 4.194.323 byte.

**Kết luận và giới hạn** — Bộ lọc này chỉ hiện yêu cầu. Cần xem phản hồi và kết quả băm riêng. Không gộp số liệu với lượt 12 MiB.

**Tra mã** — [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java), [LanNode.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## 13. Phiên bản và bộ mã TLS

Đọc lựa chọn của máy chủ HTTPS. Bản thu **https.pcapng**, chọn **6**, đọc 4 → 6.

~~~text
tcp.stream == 0 && (tls.handshake.type == 1 || tls.handshake.type == 2)
~~~

![Phiên bản và bộ mã TLS 13](images/wireshark-v5/13.png)

![Phiên bản và bộ mã TLS 13b](images/wireshark-v5/13b.png)

Luồng 0 có ClientHello rồi ServerHello. Mở supported_versions tại frame 6. Giá trị 0x0304 chọn TLS 1.3, Cipher Suite 0x1302 là TLS_AES_256_GCM_SHA384.

**Kết luận và giới hạn** — Trường tương thích 0x0303 có thể gây nhầm. Cặp Hello chưa chứng minh phiên truyền đã hoàn tất.

**Tra mã** — [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java), [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java)

## 14. Bản ghi HTTPS được bảo vệ

So với GET rõ ở ảnh 12. Bản thu **https.pcapng**, chọn **10**, đọc 10, 14, 16, 18, 20, 22.

~~~text
tcp.stream == 0 && tls.record.opaque_type == 23
~~~

![Bản ghi HTTPS được bảo vệ 14](images/wireshark-v5/14.png)

Luồng 0 cổng 19582 hiển thị Application Data. Trường ngoài opaque_type bằng 23. Vẫn thấy thời gian, cổng và kích thước nhưng không đọc được URI khi chưa giải mã.

**Kết luận và giới hạn** — TLS 1.3 cũng có thể bọc thông điệp bắt tay đã mã hóa dưới loại này. Không đếm bản ghi loại 23 thành số khối.

**Tra mã** — [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java), [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java)

## 15. mTLS thiếu chứng thư client

Phân tích phép thử âm ở luồng 0. Bản thu **mtls.pcapng**, chọn **16**, đọc 4, 6, 16, 19.

~~~text
tcp.stream == 0 && frame.number in {4,6,16,19}
~~~

![mTLS thiếu chứng thư client 15](images/wireshark-v5/15.png)

Cổng 60035 kết nối tới 19583. Sau hai Hello có FIN/ACK rồi RST/ACK. Client thử không gửi chứng thư ghi RemoteDisconnected trước khi nhận mã HTTP.

**Kết luận và giới hạn** — Việc thiếu chứng thư được xác định từ cấu hình lần thử và log client. Không đọc được nguyên nhân xác thực từ RST.

**Tra mã** — [LanNode khởi tạo HTTPS](../src/main/java/vn/doan/laptrinhmang/LanNode.java), [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java)

## 16. mTLS với chứng thư hợp lệ

Đối chiếu phép thử dương với luồng 0. Bản thu **mtls.pcapng**, chọn **25**, đọc 23 → 25.

~~~text
tcp.stream == 1 && tls.handshake.type in {1,2}
~~~

![mTLS với chứng thư hợp lệ 16](images/wireshark-v5/16.png)

Luồng 1 từ 60036 tới 19583, ServerHello chọn TLS 1.3. Client dùng chứng thư được tin cậy nhận HTTP 200 theo nhật ký phép thử.

**Kết luận và giới hạn** — Kết quả 200 do client ghi nhận. Ảnh chỉ thể hiện trao đổi Hello, không cho thấy bản rõ chứng thư client hoặc mã HTTP.

**Tra mã** — [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java), [LanNode.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## 17. Phiên truyền Java qua mTLS

Tách lượt truyền khỏi hai lần thăm dò. Bản thu **mtls.pcapng**, chọn **50**, đọc 48 → 50.

~~~text
tcp.stream == 2 && tls.handshake.type in {1,2}
~~~

![Phiên truyền Java qua mTLS 17](images/wireshark-v5/17.png)

Luồng 2 từ 60038 đến 19583 mở đầu lượt Java. tls15_handshakes.csv tách luồng 0 và 1 khỏi các luồng truyền. tls15_summary.csv ghi 5 khối, 2.199 ms và COMPLETED.

**Kết luận và giới hạn** — Hash của toàn job khớp hai chế độ kia. Không gán cả tệp cho một luồng hoặc dùng hash làm bằng chứng mã hóa.

**Tra mã** — [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java), [DownloadJob.assemble](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [Manifest.hashFile](../src/main/java/vn/doan/laptrinhmang/Manifest.java)
