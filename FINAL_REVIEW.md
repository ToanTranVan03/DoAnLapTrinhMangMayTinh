# Đánh giá giữa kỳ • LAN Transfer

15/12/2026 · [Đề bài và tiêu chí](docs/YEU_CAU_GIUA_KY.md) · [Mã Java](src/main/java/vn/doan/laptrinhmang/) · [Bộ kiểm thử](src/test/java/vn/doan/laptrinhmang/)

Đề tài yêu cầu truyền phân tán đa nguồn trong LAN và phục hồi mất kết nối. Đủ cơ sở trình diễn nguyên lý trên một laptop. Chưa thể ký nghiệm thu trên LAN vật lý. Với phần nội dung, yêu cầu người trình bày truy từ gói tới code. Với hỏi đáp, yêu cầu phân biệt retry TCP và ứng dụng. Với làm việc nhóm, cần minh chứng đóng góp từng người.

M là [bản thu đa nguồn](docs/wireshark/chunks.csv), F là [lượt gây lỗi](docs/wireshark/BAO_CAO_THUC_NGHIEM.md), U là [UDP](docs/wireshark/udp.csv), T là [lượt TLS](docs/wireshark/tls15_summary.csv). Số frame chỉ có nghĩa trong từng bản thu.

|Yêu cầu|Mức hoàn thành|Class và phương thức|Minh chứng|Hạn chế|Ưu tiên|
|---|---|---|---|---|---|
|Kiến trúc ngang hàng|Chạy thật|Main.main, LanNode.start|A/B/R có JVM riêng, HTTP 200 từng node|Chung máy và đĩa|Quan trọng|
|Socket TCP và HTTP|Đã thu|LanNode.handlePeer, Wire.Client.get|M 1–3 bắt tay, 4→8 index|JDK quản lý socket TCP, không tự viết handshake|Giải thích|
|UDP|Đã thu|PeerDiscovery.find, listen|U 2 yêu cầu, 4 trả lời|Trùng phản hồi, nonce không xác thực danh tính|Quan trọng|
|Manifest và khối|Đã đối chiếu|Manifest.create, decode, length|M 10→14, 50→204|Cần tin nguồn manifest|Quan trọng|
|Đa luồng|Đã thử|DownloadJob.run, fetchObserved|M 50→204 và 61→154 giao nhau|Tối đa 4 khối mỗi đợt, khối chậm có thể kéo dài đợt|Cải thiện|
|Đồng bộ|Có test|DownloadJob.checkpoint, Wire.atomicWrite|SecurityLifecycle và AcceptanceRegression|Đổi tên tệp không bảo đảm bền khi mất điện|Quan trọng|
|Lập lịch|Đã chạy cả hai|ChunkPlanner.refresh, order, candidates|M rarest-first 6/6, F round-robin 2/10|Khác tốc độ và lỗi, không dùng để xếp hạng|Cải thiện|
|Giới hạn tốc độ|Có test|BandwidthLimiter.acquire, TransferPolicy.update|R thử 1024 KiB/s|Không giới hạn mọi byte TCP|Cải thiện|
|Retry và ngoại lệ|Đã quan sát|Wire.Client.get, DownloadJob.fetchObserved|F khối 5 chuyển B|Timeout đọc áp dụng từng lần chờ|Cải thiện|
|Phục hồi|Đã quan sát|DownloadJob.validateSaved, start|F 7/12 trước tiếp tục|Sau restart cần thao tác|Quan trọng|
|Ghép và hash|Đã đối chiếu|DownloadJob.assemble, Manifest.hashFile|M, F cùng SHA-256|Cần dung lượng ghép|Cải thiện|
|HTTPS và mTLS|Đã thử hai trường hợp|Main.tlsSettings, TlsSettings.load|T và nhật ký client|Không giải mã, cần quản trị chứng thư|Quan trọng|
|Web và chia sẻ|Có ảnh|LanNode.handle, setSharing|[Ảnh](docs/images/demo/)|Nhiều thông tin, cần thử máy chiếu|Cải thiện|
|Ổn định và LAN|Đạt loopback|Benchmark.run, trial|[Chạy riêng](docs/progress/PROMPT_17_NETBEANS_DEMO.md)|Chưa có tải dài hoặc ba máy|Quan trọng|

## Kiểm tra lại và quyết định

Maven 3.9.6, JDK 22.0.2, bản sao riêng, mvn -o clean package thành công. Integration 35, NetworkExtension 55, SecurityLifecycle 47, TransferOptimization 66, Deployment 59, Observability 20, AcceptanceRegression 60. Tổng 342 phép khẳng định trong 7 bộ, không tương đương 342 kịch bản. Phép chạy thật riêng 4 MiB chia 2 + 2 khối. Chưa có lỗi Java tái hiện đủ điều kiện sửa.

- **Nghiêm trọng** • Chưa phát hiện hỏng dữ liệu trong các lượt đã đối chiếu. Nếu sai hash hoặc hai phiên dùng chung kho thì dừng demo và giữ dấu vết để điều tra.
- **Quan trọng** • Xác nhận UDP trên mạng thật, thử phục hồi với ba máy, kiểm tra IDE và chốt phân công. Không coi HTTP thường là kênh bí mật.
- **Có thể cải thiện** • Đo lặp lại hai thuật toán cùng điều kiện với nguồn thiếu khối, báo trung vị và độ phân tán. Thử đĩa gần đầy trong môi trường cô lập.

Khi bảo vệ, chọn khối 0 ở M, đi từ GET tới phản hồi, hash trên đĩa, sau đó chuyển sang F để giải thích chỉ số khối còn thiếu. Tách hai lượt ngay khi đổi bản thu.

## Kiểm tra V5

Đã kiểm chứng [17 mục](docs/GIAI_THICH_17_ANH_WIRESHARK.md) và một ảnh UDP bổ sung. Đọc cùng nhật ký để tách sự kiện ứng dụng khỏi dấu hiệu trên đường truyền.

|Điểm cần bảo vệ|Vị trí V5|Giới hạn cần nói|
|---|---|---|
|Đề tài, nhóm, kế hoạch, lý do, phác thảo AI và công nghệ|Slide 1–6, chương 1–3|Lịch và phân công đề xuất, chưa chốt đóng góp|
|UDP, TCP, HTTP, lập lịch và dữ liệu|Slide 7–13, B01–B07|GET phải đi cùng phản hồi và hash|
|Đổi nguồn, WAITING và tiếp tục|Slide 14–18, bảng 7, B08–B11|RST không chỉ ra nguyên nhân. Đối chiếu timeline và journal|
|Bảo vệ đường truyền|Slide 19–23, B12–B17|supported_versions chọn TLS 1.3. Kết quả mTLS lấy từ client|
|Demo và kết luận|Slide 24–25|342 assertion từ lần chạy trước. Chưa kiểm chứng LAN vật lý|
