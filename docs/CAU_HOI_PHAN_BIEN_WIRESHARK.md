# 17 câu hỏi từ bản thu thực tế

Xem [bộ lọc và khung hình](GIAI_THICH_17_ANH_WIRESHARK.md). Tự trả lời trước khi đọc phần giải thích.

## Ảnh 01. Vì sao không đếm bốn máy?

**Nói ngắn** — Cần gộp các câu trả lời trùng của cùng node.

**Giải thích** — Ở ảnh bổ sung, 60180 gửi 51 byte dữ liệu tới 19381 và 19382. Frame 3 trả 86 byte về 60180. Bảng udp.csv cho thấy mã đối chiếu giống nhau. Bốn phản hồi đến từ hai định danh. Mã đối chiếu giúp ghép lượt hỏi, không xác thực danh tính.

**Đối chiếu** — 01-udp-discovery.pcapng, frame 1–2, 3–6. [PeerDiscovery.find](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java), [PeerDiscovery.listen](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java)

## Ảnh 02. Vì sao Ack bằng 1 khi SYN không mang dữ liệu?

**Nói ngắn** — SYN chiếm một vị trí trong không gian số thứ tự.

**Giải thích** — Cổng 58744 gửi SYN tới 19481. Ở frame 2, SYN/ACK có Seq=0, Ack=1 theo số tương đối. ACK ở frame 3 đi trước GET ở frame 4. TCP thiết lập luồng trước yêu cầu. Bắt tay thành công chưa bảo đảm máy chủ trả đúng tệp.

**Đối chiếu** — 04-multisource.pcapng, frame 1 → 2 → 3 → 4. [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java), [LanNode.start](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## Ảnh 03. 200 ở đây đã tải xong chưa?

**Nói ngắn** — Đây là phản hồi danh mục, chưa phải dữ liệu khối.

**Giải thích** — Đọc cột Info. GET /peer/index dùng HTTP/1.1. Frame 8 trả 200 OK, kiểu text/plain. Phần chi tiết của ảnh gốc cho biết Wireshark đã ghép hai đoạn TCP. Nguồn trả được danh mục ID. Cần hỏi tiếp manifest để biết cấu trúc tệp.

**Đối chiếu** — 04-multisource.pcapng, frame 4 → 8. [LanNode.discover](../src/main/java/vn/doan/laptrinhmang/LanNode.java), [LanNode.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## Ảnh 04. Hai tên tệp giống nhau đã đủ để gộp chưa?

**Nói ngắn** — R đối chiếu ID nội dung và kiểm tra manifest.

**Giải thích** — Đọc tham số id trong GET /peer/manifest. Phản hồi 200 có phần thân 885 byte theo bản thu. Bản gốc hiển thị các hash khối của tệp 12 MiB. R lấy được thông tin đối chiếu. Nếu chưa tin nguồn, chỉ kiểm hash theo manifest này chưa đủ xác thực tác giả.

**Đối chiếu** — 04-multisource.pcapng, frame 10 → 14. [LanNode.remoteManifest](../src/main/java/vn/doan/laptrinhmang/LanNode.java), [Manifest.decode](../src/main/java/vn/doan/laptrinhmang/Manifest.java)

## Ảnh 05. Bitmap có thay SHA-256 được không?

**Nói ngắn** — Bitmap giúp lập lịch, còn hash kiểm nội dung sau khi nhận.

**Giải thích** — GET có format=bitmap. Sau LANFILE-AVAIL/1 và ID là số 12 và /w8=. Giải mã Base64 được FF 0F. BitSet của Java đọc 12 bit đầu đều bật. Nguồn báo có đủ 12 khối tại lúc hỏi. Bitmap có thể cũ hoặc khác dữ liệu thật khi R tải.

**Đối chiếu** — 04-multisource.pcapng, frame 37 → 43. [Availability.decode](../src/main/java/vn/doan/laptrinhmang/Availability.java), [ChunkPlanner.refresh](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)

## Ảnh 06. Vì sao gói cuối nhỏ hơn 1 MiB?

**Nói ngắn** — Wireshark gắn kết quả ghép của nhiều đoạn vào frame hoàn tất.

**Giải thích** — GET chỉ rõ index=0. Frame 204 dài 52 byte nhưng Content-Length là 1.048.576 byte. Chi tiết tái lắp và chunks.csv cho biết có 26 đoạn TCP. Wireshark hiển thị phản hồi đã ghép ở gói cuối. Bảng khối xác nhận hash trên đĩa, riêng HTTP 200 chưa chứng minh điều này.

**Đối chiếu** — 04-multisource.pcapng, frame 50 → 204. [DownloadJob.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [Manifest.length](../src/main/java/vn/doan/laptrinhmang/Manifest.java)

## Ảnh 07. Dấu hiệu nào cho thấy tải đồng thời?

**Nói ngắn** — Hai khoảng yêu cầu giao nhau và có phản hồi hợp lệ từ hai nguồn.

**Giải thích** — Đọc Destination Port của các GET. A dùng 19481, B dùng 19482. Frame 61 hỏi khối 1. Theo chunks.csv, B trả xong trước khi A trả xong khối 0. Bảng hash xác nhận A và B mỗi bên sáu khối. Lọc GET chỉ cho thấy phía yêu cầu. Không suy ra tốc độ tăng gấp đôi.

**Đối chiếu** — 04-multisource.pcapng, frame 50 → 204 và 61 → 154. [DownloadJob.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [ChunkPlanner.candidates](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)

## Ảnh 08. Một RST có chứng minh người dùng tắt máy?

**Nói ngắn** — Không. Phải đối chiếu thời điểm và sự kiện ở tiến trình.

**Giải thích** — A ở cổng 19481 trả RST. GET 287 tới 19482 có index=5, phản hồi 357 là 200 OK. Nhật ký ghi dừng A lúc 11:13:05 và số khối từ B tiếp tục tăng. Kết hợp nhật ký với yêu cầu thành công ở B cho thấy chuyển nguồn. RST riêng lẻ không giải thích vì sao kết nối bị đóng.

**Đối chiếu** — 05-failover.pcapng, frame 195–196, 256–257, 275–276, 287 → 357. [DownloadJob.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java)

## Ảnh 09. Có thể lọc trực tiếp WAITING trong TCP không?

**Nói ngắn** — Không. Đối chiếu các lần thử kết nối với trạng thái của R.

**Giải thích** — Hai cổng 19481 và 19482 đều có SYN rồi RST/ACK. Đợt kế tiếp cách khoảng hai giây. timeline.csv ghi 6/12 khối, bộ đếm retry tăng từ 9 lên 17. WAITING do ứng dụng ghi. Số lần thử lại của job không phải số lần TCP truyền lại đoạn bị mất.

**Đối chiếu** — 05-failover.pcapng, frame 368–369, 372–373, 386–389. [DownloadJob.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)

## Ảnh 10. Tại sao R chưa cần bấm Tiếp tục?

**Nói ngắn** — Job đang WAITING nên vòng thử lại vẫn hoạt động.

**Giải thích** — Request in frame dẫn về 424. Request URI có index=8. Từ cổng 19482, B trả 1.048.576 byte. Nhật ký ghi B bật lại lúc 11:13:19 và R đạt 7/12 lúc 11:13:29. Tiến độ tăng thêm một khối sau khi B trở lại. Lúc này R vẫn đang chạy, chưa có bước mở lại từ đĩa.

**Đối chiếu** — 05-failover.pcapng, frame 424 → 551. [DownloadJob.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.checkpoint](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)

## Ảnh 11. Có cần ghép theo thứ tự GET không?

**Nói ngắn** — Không. Khi đủ khối, R ghép theo chỉ số tăng dần.

**Giải thích** — R kiểm lại 0–5 và 8, ở PAUSED với 7/12. Sau Resume, năm GET hỏi 9, 7, 6, 10 và 11. Phần chi tiết của 758 chỉ rõ index=11, phản hồi ở 794. Năm chỉ số là phần bù của bảy khối đã lưu. Kết luận dựa cả vào journal.csv và timeline.csv. Gói tin không cho biết trực tiếp nội dung ổ đĩa.

**Đối chiếu** — 05-failover.pcapng, frame 594, 596, 676, 678, 758 → 794. [DownloadJob.validateSaved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.start](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [DownloadJob.assemble](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)

## Ảnh 12. Tám GET có nghĩa tám khối không?

**Nói ngắn** — Có một GET danh mục, hai GET manifest và năm GET khối.

**Giải thích** — Ở cổng 19581 có tám GET đọc được. Frame 22 chứa /peer/chunk và index=3. Năm yêu cầu khối phục vụ tệp 4.194.323 byte. Bộ lọc này chỉ hiện yêu cầu. Cần xem phản hồi và kết quả băm riêng. Không gộp số liệu với lượt 12 MiB.

**Đối chiếu** — http.pcapng, frame 4, 10, 16, 22, 33, 35, 37, 187. [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java), [LanNode.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## Ảnh 13. Vì sao có dòng TLS 1.2?

**Nói ngắn** — Đó là trường phiên bản tương thích. Đọc lựa chọn trong phần mở rộng của ServerHello.

**Giải thích** — Luồng 0 có ClientHello rồi ServerHello. Mở supported_versions tại frame 6. Giá trị 0x0304 chọn TLS 1.3, Cipher Suite 0x1302 là TLS_AES_256_GCM_SHA384. Trường tương thích 0x0303 có thể gây nhầm. Cặp Hello chưa chứng minh phiên truyền đã hoàn tất.

**Đối chiếu** — https.pcapng, frame 4 → 6. [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java), [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java)

## Ảnh 14. Không nhìn thấy GET có nghĩa không có tải?

**Nói ngắn** — Không. Đối chiếu kết quả hoàn thành và hash ở hai đầu.

**Giải thích** — Luồng 0 cổng 19582 hiển thị Application Data. Trường ngoài opaque_type bằng 23. Vẫn thấy thời gian, cổng và kích thước nhưng không đọc được URI khi chưa giải mã. TLS 1.3 cũng có thể bọc thông điệp bắt tay đã mã hóa dưới loại này. Không đếm bản ghi loại 23 thành số khối.

**Đối chiếu** — https.pcapng, frame 10, 14, 16, 18, 20, 22. [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java), [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java)

## Ảnh 15. Có phải máy chủ trả 403 không?

**Nói ngắn** — Không có mã HTTP quan sát được trong phép thử này.

**Giải thích** — Cổng 60035 kết nối tới 19583. Sau hai Hello có FIN/ACK rồi RST/ACK. Client thử không gửi chứng thư ghi RemoteDisconnected trước khi nhận mã HTTP. Việc thiếu chứng thư được xác định từ cấu hình lần thử và log client. Không đọc được nguyên nhân xác thực từ RST.

**Đối chiếu** — mtls.pcapng, frame 4, 6, 16, 19. [LanNode khởi tạo HTTPS](../src/main/java/vn/doan/laptrinhmang/LanNode.java), [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java)

## Ảnh 16. Vì sao phải xem nhật ký client?

**Nói ngắn** — Hai phép thử đều có ServerHello nhưng chỉ lần có chứng thư nhận được HTTP 200.

**Giải thích** — Luồng 1 từ 60036 tới 19583, ServerHello chọn TLS 1.3. Client dùng chứng thư được tin cậy nhận HTTP 200 theo nhật ký phép thử. Kết quả 200 do client ghi nhận. Ảnh chỉ thể hiện trao đổi Hello, không cho thấy bản rõ chứng thư client hoặc mã HTTP.

**Đối chiếu** — mtls.pcapng, frame 23 → 25. [TlsSettings.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java), [LanNode.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java)

## Ảnh 17. Mười luồng mTLS có phải mười khối không?

**Nói ngắn** — Hai luồng đầu là phép thử client. Số khối lấy từ manifest và kết quả của job.

**Giải thích** — Luồng 2 từ 60038 đến 19583 mở đầu lượt Java. tls15_handshakes.csv tách luồng 0 và 1 khỏi các luồng truyền. tls15_summary.csv ghi 5 khối, 2.199 ms và COMPLETED. Hash của toàn job khớp hai chế độ kia. Không gán cả tệp cho một luồng hoặc dùng hash làm bằng chứng mã hóa.

**Đối chiếu** — mtls.pcapng, frame 48 → 50. [Wire.Client.get](../src/main/java/vn/doan/laptrinhmang/Wire.java), [DownloadJob.assemble](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [Manifest.hashFile](../src/main/java/vn/doan/laptrinhmang/Manifest.java)
