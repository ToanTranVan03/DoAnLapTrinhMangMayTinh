# Đối chiếu giao thức và code

Số dòng sau chỉnh sửa ngày 15/12/2026. Đường dẫn tương đối với src/main/java/vn/doan/laptrinhmang/.

| Kiến thức | File và class | Method và dòng | Đầu vào | Kết quả | Demo | Câu hỏi |
|---|---|---|---|---|---|---|
| TCP qua HTTP | Wire.java / Wire | get, dòng 28 | URL, maxBytes, SSLContext | byte[] hoặc IOException/InterruptedException | GET chunk và timeout | TCP giữ gì và ứng dụng giữ gì? |
| UDP broadcast | PeerDiscovery.java / PeerDiscovery | find, dòng 52 | Danh sách cổng, ownPort | URL đã gộp hoặc rỗng | Tìm node, lọc nonce trong capture | Nonce có xác thực không? |
| UDP server | PeerDiscovery.java / PeerDiscovery | listen, dòng 25 | DatagramPacket qua socket | Gửi phản hồi nonce/port/instance | LANFILE-NODE/1 | Broadcast có qua router không? |
| HTTP peer API | LanNode.java / LanNode | handlePeer, dòng 267 | HttpExchange và query | Index/catalog/manifest/availability/chunk | GET các endpoint | Vì sao API quản trị bị chặn LAN? |
| HTTP quản trị | LanNode.java / LanNode | handle, dòng 173 | Method/path/token/form | JSON hoặc HTTP error | Thiếu token trả 403 | Host guard bảo vệ gì? |
| TLS | TlsSettings.java / TlsSettings | load, dòng 13 | Keystore/truststore/password/mTLS | SSLContext hoặc lỗi I/O/bảo mật | SecurityLifecycleTest | mTLS thêm bước nào? |
| HTTPS server | LanNode.java / LanNode | LanNode, dòng 47 | Bind/port/root/tls | HttpServer hoặc HttpsServer | Dashboard scheme | TLS đang bật thực tế chưa? |
| Định danh nội dung | Manifest.java / Manifest | create, dòng 38 | Path tệp ổn định | ID/hash khối/metadata | Cùng tệp tại A/B | Tên giống nhau có đủ không? |
| Kiểm tra metadata | Manifest.java / Manifest | decode, dòng 60 | Văn bản LANFILE/1 | Manifest hợp lệ hoặc lỗi đầu vào | Sai ID/size/hash bị từ chối | Nếu manifest không đáng tin? |
| Tải và failover | DownloadJob.java / DownloadJob | fetchObserved, dòng 235 | Index và URL ứng viên | Lưu chunk hợp lệ hoặc false/lỗi | Nguồn corrupt rồi B hợp lệ | Hash được kiểm trước khi ghi chưa? |
| Khôi phục từ đĩa | DownloadJob.java / DownloadJob | validateSaved, dòng 79 | Các chunk trong directory | done[] đúng và loại chunk sai | Sửa chunk thử nghiệm sau dừng | Vì sao rehash khi mở? |
| Checkpoint | DownloadJob.java / DownloadJob | checkpoint, dòng 203 | Bộ đếm và log hiện tại | statistics.properties nguyên tử | Restart giữ lịch sử | Thống kê hỏng có làm mất chunk không? |
| Ghép và xác minh | DownloadJob.java / DownloadJob | assemble, dòng 272 | Khối theo thứ tự | Tệp cuối với hash toàn nội dung | Get-FileHash | Atomic rename có đảm bảo mất điện không? |
| Rarest-first | ChunkPlanner.java / ChunkPlanner | order, dòng 41 | Danh sách chỉ số thiếu | Ưu tiên ít bản sao đã biết | TransferOptimizationTest | Có biết toàn mạng không? |
| Chọn nguồn | ChunkPlanner.java / ChunkPlanner | candidates, dòng 46 | Index và round | URL có khối rồi legacy | Xem nguồn từng khối | Làm sao tránh chỉ chọn A? |
| Bitmap | Availability.java / Availability | decode, dòng 17 | Văn bản và Manifest mong đợi | Snapshot đã kiểm identity/size | Bitmap availability | Bitmap thay hash được không? |
| Giới hạn tổng | BandwidthLimiter.java / BandwidthLimiter | acquire, dòng 16 | Số byte và điều kiện dừng | Chờ token hoặc interrupt | Cap KiB/s nhiều job | Có giới hạn upload không? |
| Chính sách | TransferPolicy.java / TransferPolicy | update, dòng 29 | Limit và scheduler | Lưu file rồi áp dụng | Đổi cap lúc đang tải | 0 có ý nghĩa gì? |
| Quyền chia sẻ | SharingPreferences.java / SharingPreferences | set, dòng 41 | ID/path và enabled | Lưu lựa chọn bền vững | Tắt rồi restart | Nội dung đổi có tự công bố lại? |
| Quan sát khối | DownloadJob.java / DownloadJob | chunkBins, dòng 396 | done/inFlight/recovered/failed | Tối đa 256 bins | Tooltip và lưới | Một ô luôn là một khối không? |
| Snapshot node | LanNode.java / LanNode | networkSnapshot, dòng 35 | Interface và nhật ký node | Bind/IP/events trong status | Dashboard | Có đo được SYN/ACK không? |
| Benchmark | Benchmark.java / Benchmark | run, dòng 47 | Config nguồn/lượt/ID | Run với JSON/CSV | 9 lượt loopback | Đa nguồn có luôn nhanh hơn? |
