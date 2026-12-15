# 1 Xây dựng hệ thống truyền tệp
phân tán đa nguồn trong mạng LAN
có khả năng phục hồi
khi mất kết nối

- Báo cáo giữa kỳ · Nhóm 1

Ghi chú trình bày. Tên đầy đủ của đề tài là Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối. Giới thiệu bài toán và phạm vi hiện tại.

---

# 2 Đề tài và thành viên

- Trần Văn Toàn · Dương Gia Huy
- Nguyễn Chí Tú · Nguyễn Dương Trường Vũ
- Mỗi node vừa nhận vừa cung cấp dữ liệu

Ghi chú trình bày. Thông tin thành viên theo Excel. Phân công ở phần cuối là đề xuất, cần khớp đóng góp thật.

---

# 3 Lý do chọn đề tài

- Một tệp có nhiều bản sao trong LAN
- Mất máy nguồn có thể làm gián đoạn tải
- Giữ phần đã nhận để giảm tải lại

Ghi chú trình bày. Phân tích nhu cầu, không tuyên bố mọi ứng dụng một nguồn đều không hỗ trợ resume.

---

# 4 Bài toán và phạm vi

- Tận dụng nhiều nguồn có cùng nội dung
- Kiểm tra toàn vẹn và phục hồi tiến độ
- Java 21+ · LAN IPv4 · quản trị localhost

Ghi chú trình bày. Tốc độ cải thiện cần đo. Bản hiện tại chưa xác nhận LAN nhiều máy vật lý hoặc WAN.

---

# 5 Chức năng và giao diện

- Tìm node, công bố và tìm tệp
- Tải, tạm dừng, tiếp tục và chia sẻ lại
- Dashboard nguồn, lưới khối và nhật ký thật

Ghi chú trình bày. Mở UI ngắn. Byte/lỗi theo nguồn và retry/failover được lưu tích lũy qua checkpoint; process counters tách riêng. Trạng thái nguồn theo yêu cầu mới nhất, không có heartbeat. Bins tối đa 256, nguồn gốc từng khối vẫn theo tiến trình.

---

# 6 Kiến trúc node ngang hàng

- A và B có cùng ID tệp
- R tải và xác minh từng khối
- R có thể cung cấp lại khối hợp lệ

Ghi chú trình bày. Không có tracker trung tâm. UI quản trị mở tại localhost từng máy. Nguồn tham chiếu LanNode, DownloadJob.

---

# 7 Công nghệ và mô hình TCP IP

- Ứng dụng gồm HTTP và giao thức LANFILE
- TCP truyền byte tệp, UDP tìm node
- TLS tùy chọn giữa HTTP và TCP

Ghi chú trình bày. OSI tầng 4 tương ứng TCP/UDP, tầng 3 IP, các tầng dưới Ethernet/Wi-Fi. JDK/OS quản lý phần truyền vận. Xem KIEN_THUC_LAP_TRINH_MANG.md.

---

# 8 TCP và bắt tay kết nối

- Client và server thiết lập kết nối mới
- TCP theo dõi thứ tự byte và xác nhận
- Hệ điều hành thực hiện SYN và ACK

Ghi chú trình bày. Sơ đồ minh họa. TCP giữ độ tin cậy trong kết nối, không lưu tiến độ tệp sau restart. Nguồn https://www.rfc-editor.org/rfc/rfc9293.html Ba ô trình bày thứ tự sự kiện. Chiều SYN và ACK cuối từ client sang server, SYN-ACK ngược lại. Sơ đồ sequence đầy đủ trong SO_DO_HE_THONG.md.

---

# 9 HTTP trên TCP

- Wire gửi GET và đọc phản hồi
- LanNode phục vụ manifest và khối
- Connect 2 s · Read 6 s mỗi lần chờ

Ghi chú trình bày. Không tự theo redirect. HTTP không đồng nghĩa TCP. Một request có thể tái sử dụng kết nối. Nguồn Java HttpURLConnection và source Wire.get.

---

# 10 UDP discovery

- Broadcast IPv4 và loopback
- Nonce ghép phản hồi với lượt tìm
- Có thể nhập URL nếu broadcast bị chặn

Ghi chú trình bày. LANFILE-DISCOVER/1 nonce, LANFILE-NODE/1 nonce port instance [https]. Nonce không xác thực peer. Tìm 8080–8090 mặc định, tối đa 32 cổng. Nguồn PeerDiscovery, RFC768.

---

# 11 HTTP API và dữ liệu

- index và catalog trả danh mục
- manifest và availability mô tả dữ liệu
- chunk trả byte và X-Chunk-SHA256

Ghi chú trình bày. Tất cả peer endpoint dùng GET. /api/* quản trị yêu cầu loopback, Host và token. Toàn bộ 20 route/method trong tài liệu kiến thức mạng, gồm /.

---

# 12 HTTPS TLS và mTLS

- SSLContext riêng từng node
- Kiểm chứng thư, trust và hostname
- mTLS yêu cầu thêm chứng thư client

Ghi chú trình bày. Mặc định HTTP, HTTPS là chế độ tùy chọn đã có kiểm thử. TLS 1.2/1.3 được cho phép. Minh họa TLS1.3 giản lược, trao đổi khóa tạo bí mật chung, mã hóa đối xứng bảo vệ phiên. Nguồn RFC8446 và TlsSettings.

---

# 13 Manifest chunk và SHA-256

- ID là hash toàn nội dung
- Khối 1 MiB, khối cuối có thể ngắn hơn
- Kiểm hash từng khối và toàn tệp

Ghi chú trình bày. Manifest LANFILE/1 có ID, tên Base64 UTF8, size, chunkSize, hashes. Chunk 1MiB khác TCP segment. Hash phát hiện sai với manifest, không tự xác thực nguồn.

---

# 14 Thuật toán tải đa nguồn

- Rarest-first theo availability đã biết
- Luân phiên nguồn giữ khối phù hợp
- Tối đa 4 khối song song mỗi đợt

Ghi chú trình bày. ChunkPlanner.refresh/order/candidates. Snapshot có thể cũ, legacy fallback vẫn hash. Không cam kết đây là scheduler tối ưu toàn cục.

---

# 15 Luồng dữ liệu

- Tìm URL, danh mục và manifest
- Nhận khối, hash và lưu nguyên tử
- Ghép, kiểm hash toàn tệp và công bố

Ghi chú trình bày. Giải thích dữ liệu vào/ra mỗi bước. atomicWrite dùng file tạm/rename, chưa cam kết fsync trước mất điện.

---

# 16 Mất kết nối và phục hồi

- Nguồn lỗi thì thử ứng viên khác
- Không tiến triển thì WAITING, thử lại
- Restart R rồi hash khối và Tiếp tục

Ghi chú trình bày. Khoảng chờ 2 giây sau lượt không tiến triển, thời gian phát hiện phụ thuộc timeout. Mở lại receiver thiếu dữ liệu ở PAUSED. Phân biệt TCP retry và checkpoint.

---

# 17 Demo và quan sát mạng

- Xem đóng góp thật của A và B
- Tắt A, rồi cả A và B khi còn thiếu
- Mở B, restart R và đối chiếu hash

Ghi chú trình bày. Demo tách lượt khi cần. Đặt cap để đủ thời gian thao tác. Log không quan sát SYN/ACK. Tham khảo KICH_BAN_DEMO.md.

---

# 18 Kiểm thử hiện tại

- 342 assertion đạt trong 7 suite
- Có HTTP, UDP, HTTPS/mTLS và lỗi nguồn
- 60 assertion hồi quy cho các lỗi nghiệm thu

Ghi chú trình bày. Mốc trước nghiệm thu 282 assertion. Hiện 35+55+47+66+59+20+60=342 trong bảy suite. Đây là điều kiện kiểm tra, không phải 342 test case. Đã clean build Maven, chạy script và E2E bằng tiến trình thật trên loopback. Trial lỗi cố ý trong test benchmark không phải failure của toàn suite.

---

# 19 Thực nghiệm loopback và giới hạn

- Median A 0.0830 s · B 0.0556 s
- Median A+B 0.0552 s · 2 khối mỗi nguồn
- 3 MiB + 17 byte · 3 lượt mỗi cấu hình

Ghi chú trình bày. Kết quả đo mới 9/9 lượt đạt, receiver/thư mục riêng, hash độc lập. Đây là file nhỏ trên cùng máy, ảnh hưởng cache/JIT/I/O và poll25ms. Không kết luận hiệu năng LAN hoặc đa nguồn luôn nhanh hơn. LAN vật lý và PCAP chưa kiểm chứng. Nguồn KET_QUA_BENCHMARK_NGHIEM_THU.json.

---

# 20 Phân công và timeline đề xuất

- Toàn HTTP/kiến trúc · Huy manifest/hash
- Tú downloader/phục hồi · Vũ UI/demo
- 6 tuần tương đối, cần nhóm xác nhận

Ghi chú trình bày. Tuần1 phân tích,2 một nguồn,3 đa nguồn,4 phục hồi/giữa kỳ,5 LAN/đo,6 hoàn thiện. Không phải ngày báo cáo chính thức hay bằng chứng đóng góp thật.

---

# 21 Hạn chế và hướng cuối kỳ

- Đo LAN và capture Wireshark
- Tối ưu theo nút thắt thực tế
- Quota, heartbeat và nguồn gốc từng khối

Ghi chú trình bày. Thống kê tích lũy đã lưu và có đọc dữ liệu cũ, nhưng chưa có transaction/fsync chung với chunk. historyCoverage thể hiện legacy-partial, reset-after-invalid hoặc checkpoint-gap. Nguồn gốc mỗi chỉ số còn theo tiến trình, chưa có heartbeat. Giới hạn 16 nguồn/4 phiên/4 worker/100GiB.

---

# 22 Thảo luận

- Vì sao TCP tin cậy vẫn cần resume?
- Hash và TLS bảo vệ những gì?
- Cách chứng minh hai nguồn cấp dữ liệu?

Ghi chú trình bày. Chuẩn bị thêm 45 câu hỏi trong CAU_HOI_PHAN_BIEN.md. Tham khảo RFC9293,768,9110,8446, tài liệu Java và mã nguồn. AI hỗ trợ phác giao diện/phát triển, không chạy trong luồng truyền tệp. Có riêng 15 câu trọng tâm kèm truy vấn trong 15_CAU_HOI_QUAN_TRONG_NHAT.md.
## Ghi chú đồng bộ trước bảo vệ

Slide 14: Cấu hình: project mới mặc định rarest-first, cap 0 (không giới hạn). demo-control.ps1 chủ động đặt round-robin, 1024 KiB/s. Đổi trên UI phải bấm Lưu; worker đang chạy không nhất thiết dừng ngay.

Slide 17: Nguồn ảnh: bộ ảnh 128 MiB trong README/slide/Word được chụp ở 2048 KiB/s, round-robin trong giai đoạn mất nguồn/phục hồi; cuối lượt tăng lên 16384 KiB/s để hoàn tất. Khác với demo-control mặc định 1024 KiB/s. Ảnh WAITING 1,4 MiB/s là trung bình phiên, gồm thời gian chờ. Luyện 2–3 phút có thể dùng mẫu riêng 10 MiB, cap 256 KiB/s.
