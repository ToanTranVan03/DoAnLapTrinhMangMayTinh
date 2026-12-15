# Câu hỏi phản biện và câu trả lời

## 1 Tại sao chọn TCP để truyền tệp?

Mức Cơ bản.

**Trả lời ngắn** Cần luồng byte có thứ tự và xử lý truyền lại trong kết nối.

**Giải thích** Wire.get tận dụng HTTP/TCP, ứng dụng vẫn kiểm hash và lưu tiến độ.

**Code** Wire.get. **Minh chứng** Quan sát GET chunk và hash đầu/cuối.

## 2 Tại sao UDP để tìm node?

Mức Cơ bản.

**Trả lời ngắn** Thông điệp tìm ngắn có thể gửi broadcast và thử lại.

**Giải thích** PeerDiscovery.find gửi nhiều địa chỉ/cổng và thu phản hồi trong thời hạn.

**Code** PeerDiscovery.find. **Minh chứng** Tìm node và lọc UDP.

## 3 Tại sao không dùng UDP cho toàn hệ thống?

Mức Thiết kế.

**Trả lời ngắn** Truyền tệp cần bổ sung cơ chế tin cậy nếu dùng UDP.

**Giải thích** Phải tự xử lý thứ tự, ACK, truyền lại và tắc nghẽn, tăng phạm vi đề tài.

**Code** Wire.Client. **Minh chứng** Đối chiếu UDP discovery và HTTP chunk.

## 4 HTTP có phải TCP không?

Mức Cơ bản.

**Trả lời ngắn** HTTP thuộc ứng dụng, TCP thuộc vận chuyển.

**Giải thích** Project đặt request/response HTTP trên TCP, HTTPS thêm TLS.

**Code** LanNode.handlePeer. **Minh chứng** Mở một HTTP stream.

## 5 Project có sử dụng Socket không?

Mức Code.

**Trả lời ngắn** Có DatagramSocket trực tiếp cho UDP và socket TCP qua thư viện HTTP.

**Giải thích** Mã chính không tự tạo ServerSocket cho giao thức tệp, JDK và hệ điều hành quản lý phần dưới.

**Code** PeerDiscovery, Wire. **Minh chứng** Mở import và lệnh socket UDP.

## 6 Có tự lập trình TCP handshake không?

Mức Code.

**Trả lời ngắn** Handshake do hệ điều hành thực hiện.

**Giải thích** Client HTTP kích hoạt kết nối khi cần, SYN/ACK không phải lệnh Java tự gửi.

**Code** Wire.get. **Minh chứng** Wireshark trên kết nối mới.

## 7 TCP tin cậy vì sao còn SHA-256?

Mức Trung bình.

**Trả lời ngắn** Cần kiểm đúng nội dung theo manifest và dữ liệu lưu trên đĩa.

**Giải thích** Hash phát hiện byte sai từ nguồn, khối lưu bị hỏng và sai ghép, vượt phạm vi một TCP connection.

**Code** Manifest, DownloadJob. **Minh chứng** Nguồn trả sai hash bị loại.

## 8 TCP truyền lại rồi vì sao còn Resume?

Mức Trung bình.

**Trả lời ngắn** TCP không lưu tiến độ ứng dụng qua lần chạy.

**Giải thích** Chunk hợp lệ được lưu và hash lại, chỉ tải phần thiếu sau restart.

**Code** validateSaved. **Minh chứng** Restart R rồi Tiếp tục.

## 9 Chunk 1 MiB là một gói TCP không?

Mức Cơ bản.

**Trả lời ngắn** Đó là đơn vị dữ liệu ứng dụng.

**Giải thích** Một chunk có thể qua nhiều segment và gói IP, JDK trả luồng byte.

**Code** Manifest.CHUNK_SIZE. **Minh chứng** So sánh Content-Length với packet length.

## 10 Vì sao chọn 1 MiB?

Mức Thiết kế.

**Trả lời ngắn** Là tham số ban đầu cân bằng metadata và độ hạt phục hồi.

**Giải thích** Chưa có benchmark chứng minh tối ưu, thay đổi cần xét tương thích manifest.

**Code** Manifest. **Minh chứng** Đọc chunkSize và số hash.

## 11 Biết hai nguồn có cùng tệp bằng cách nào?

Mức Trung bình.

**Trả lời ngắn** Gộp theo SHA-256 toàn nội dung.

**Giải thích** Không dựa vào tên, khối nhận vẫn đối chiếu manifest đã chọn.

**Code** LanNode.discover. **Minh chứng** Công bố cùng tệp tại A/B.

## 12 Nguồn gửi sai dữ liệu thì sao?

Mức Trung bình.

**Trả lời ngắn** Loại khối và thử nguồn khác.

**Giải thích** Không đặt done trước khi size và hash đúng, lỗi được ghi.

**Code** fetchObserved. **Minh chứng** ObservabilityTest với corrupt proxy.

## 13 Manifest không đáng tin thì sao?

Mức Nâng cao.

**Trả lời ngắn** Hash không tự chứng minh nguồn đáng tin.

**Giải thích** Kẻ thay metadata và dữ liệu có thể giữ chúng nhất quán, cần trust/TLS và chính sách nhận nguồn.

**Code** remoteManifest, TlsSettings. **Minh chứng** So sánh HTTP và HTTPS được tin.

## 14 Mất toàn bộ nguồn thì sao?

Mức Trung bình.

**Trả lời ngắn** Giữ khối đúng và chuyển WAITING khi không tiến triển.

**Giải thích** Lặp lại sau 2 giây, thời gian tổng còn phụ thuộc request timeout.

**Code** DownloadJob.run. **Minh chứng** Tắt A/B rồi mở B.

## 15 Máy nhận tắt đột ngột thì sao?

Mức Trung bình.

**Trả lời ngắn** Mở lại kiểm chunk đã lưu và chờ Tiếp tục.

**Giải thích** Chunk đang nhận chưa ghi xong có thể phải tải lại, chưa cam kết fsync chống mất điện.

**Code** validateSaved. **Minh chứng** Restart R với cùng data.

## 16 Tránh tải trùng khối thế nào?

Mức Code.

**Trả lời ngắn** Một chỉ số chỉ được xếp một lần trong batch.

**Giải thích** AtomicBoolean ngăn hai vòng run trên một job, vòng sau dựa vào done.

**Code** run, start. **Minh chứng** Đọc missing và batch.

## 17 Đa nguồn luôn nhanh hơn không?

Mức Thiết kế.

**Trả lời ngắn** Phải đo theo mạng và máy cụ thể.

**Giải thích** NIC, Wi-Fi chung, đĩa và hash có thể là nút thắt, thêm nguồn không đảm bảo tăng tuyến tính.

**Code** Benchmark. **Minh chứng** A/B/A+B nhiều lượt.

## 18 Rarest-first hoạt động thế nào?

Mức Nâng cao.

**Trả lời ngắn** Ưu tiên khối có ít bản sao đã biết.

**Giải thích** order dùng snapshot availability, nguồn chưa biết được thử theo fallback, không biết toàn mạng.

**Code** ChunkPlanner.order. **Minh chứng** TransferOptimizationTest.

## 19 Có phải P2P không?

Mức Thiết kế.

**Trả lời ngắn** Có vai trò ngang hàng ở mức chia sẻ dữ liệu.

**Giải thích** Node vừa nhận vừa phục vụ khối, không có tracker trung tâm trong bản này.

**Code** LanNode. **Minh chứng** R cung cấp cho node khác.

## 20 Khác BitTorrent thế nào?

Mức Thiết kế.

**Trả lời ngắn** Đây là giao thức LAN nhỏ dùng HTTP và UDP riêng.

**Giải thích** Không triển khai giao thức BitTorrent, DHT, tracker hay cơ chế incentive tương ứng.

**Code** Wire, PeerDiscovery. **Minh chứng** Đối chiếu endpoint LANFILE.

## 21 Vì sao không cần tracker?

Mức Thiết kế.

**Trả lời ngắn** Nguồn được nhập URL hoặc tìm UDP trực tiếp.

**Giải thích** Đổi lại discovery bị giới hạn mạng và quy mô danh sách.

**Code** PeerDiscovery. **Minh chứng** Nhập URL khi không có broadcast.

## 22 HTTPS hoạt động thế nào?

Mức Cơ bản.

**Trả lời ngắn** TLS bảo vệ HTTP bằng xác thực và mã hóa phiên.

**Giải thích** Client kiểm chứng thư/tên, hai bên dẫn xuất khóa và bảo vệ dữ liệu.

**Code** TlsSettings, Wire. **Minh chứng** SecurityLifecycleTest.

## 23 mTLS khác TLS thường ở đâu?

Mức Trung bình.

**Trả lời ngắn** Server còn yêu cầu chứng thư client.

**Giải thích** NeedClientAuth bật ở HttpsServer, client cần khóa/chứng thư được server tin.

**Code** LanNode constructor. **Minh chứng** Client thiếu chứng thư bị từ chối.

## 24 SHA-256 mã hóa dữ liệu không?

Mức Cơ bản.

**Trả lời ngắn** SHA-256 là hàm băm một chiều.

**Giải thích** Hash không che nội dung truyền, TLS xử lý bảo vệ đường truyền.

**Code** Manifest.hash. **Minh chứng** Mở payload HTTP trong capture.

## 25 Chứng minh ứng dụng dùng TCP và UDP thế nào?

Mức Trung bình.

**Trả lời ngắn** Đối chiếu code với capture và hành động demo.

**Giải thích** Wire/HttpServer dùng TCP, DatagramSocket dùng UDP, log ứng dụng không thay capture handshake.

**Code** Wire, PeerDiscovery. **Minh chứng** HUONG_DAN_WIRESHARK.md.

## 26 Vì sao dùng HttpServer thay ServerSocket?

Mức Thiết kế.

**Trả lời ngắn** Tận dụng parser, request/response và TLS có sẵn.

**Giải thích** Nhóm tập trung phân tán và phục hồi, tự viết framing là hướng khác cần nhiều kiểm thử.

**Code** LanNode. **Minh chứng** Mở createContext và handlePeer.

## 27 UDP broadcast bị chặn thì sao?

Mức Trung bình.

**Trả lời ngắn** Nhập URL nguồn thủ công.

**Giải thích** Không tìm thấy qua UDP không chứng minh peer HTTP bị tắt.

**Code** setPeers. **Minh chứng** Nhập hai IP và Tìm tệp.

## 28 Nhiều luồng ghi dữ liệu xử lý thế nào?

Mức Code.

**Trả lời ngắn** Mỗi worker ghi chunk riêng, trạng thái chung dùng monitor.

**Giải thích** atomicWrite dùng file tạm, synchronized bảo vệ done và snapshot, invokeAll chờ batch.

**Code** fetchObserved, Wire.atomicWrite. **Minh chứng** Kiểm source và hash sau tải.

## 29 Phần nào TCP làm, phần nào ứng dụng làm?

Mức Trung bình.

**Trả lời ngắn** TCP giữ luồng kết nối, ứng dụng định danh khối và giữ tiến độ.

**Giải thích** HTTP do JDK, manifest/hash/planner/checkpoint do project.

**Code** Wire, DownloadJob. **Minh chứng** Giải thích sơ đồ tầng.

## 30 Ngoài LAN có hạn chế gì?

Mức Giới hạn.

**Trả lời ngắn** Broadcast không đi qua mạng định tuyến thông thường.

**Giải thích** NAT, truy cập nguồn, trust, giới hạn tài nguyên và chính sách bảo mật cần thiết kế thêm.

**Code** PeerDiscovery, LanNode. **Minh chứng** Chưa kiểm chứng WAN.

## 31 Availability có thay hash không?

Mức Code.

**Trả lời ngắn** Chỉ gợi ý nguồn có khối.

**Giải thích** Bitmap có thể lỗi hoặc lỗi thời, fetch vẫn hash mọi khối.

**Code** Availability, ChunkPlanner. **Minh chứng** Nguồn khai có khối nhưng trả sai.

## 32 Giới hạn băng thông áp dụng ở đâu?

Mức Code.

**Trả lời ngắn** Chung dữ liệu chunk tải vào node.

**Giải thích** Không giới hạn toàn NIC hoặc upload, 0 là không giới hạn.

**Code** BandwidthLimiter.acquire. **Minh chứng** Đặt KiB/s rồi so thời gian.

## 33 Số retry mới nghĩa là gì?

Mức Code.

**Trả lời ngắn** Yêu cầu lại cùng chỉ số, có bitmap đã thử được lưu qua checkpoint.

**Giải thích** Không phải TCP retransmission, lần lặp sau resume/restart cũng được tính nếu lịch sử đã thử được lưu. Phạm vi legacy hoặc checkpoint thiếu được ghi rõ.

**Code** fetchObserved. **Minh chứng** Xem retryRequests sau lỗi.

## 34 Số chuyển nguồn mới nghĩa là gì?

Mức Code.

**Trả lời ngắn** Thử ứng viên tiếp theo sau lỗi cùng khối.

**Giải thích** Không đếm việc hai worker bình thường nhận từ hai nguồn khác nhau.

**Code** fetchObserved. **Minh chứng** Corrupt A rồi nhận B.

## 35 Nguồn hiện RESPONDED có chắc còn online không?

Mức Giới hạn.

**Trả lời ngắn** Đó là kết quả yêu cầu gần nhất.

**Giải thích** Chưa có heartbeat liên tục, tên trạng thái phải đọc đúng phạm vi.

**Code** sourceDetails. **Minh chứng** Dừng nguồn sau khi tệp đã xong.

## 36 Đĩa đầy khi lưu chunk thì sao?

Mức Code.

**Trả lời ngắn** Phiên có thể sang ERROR và giữ chunk trước đó.

**Giải thích** Không đánh done cho write thất bại, giải phóng dung lượng rồi resume.

**Code** atomicWrite, run. **Minh chứng** Thử trong môi trường đĩa hạn chế riêng.

## 37 Xóa chunk tạm có mất khả năng chia sẻ không?

Mức Code.

**Trả lời ngắn** Job hoàn tất đọc từ tệp cuối.

**Giải thích** cleanup chỉ thực hiện sau khi kiểm hash tệp hoàn tất.

**Code** cleanupTemporary, readChunk. **Minh chứng** Dọn rồi tải ở node khác.

## 38 Có lưu nguồn gốc từng chunk qua restart không?

Mức Giới hạn.

**Trả lời ngắn** Hiện chưa lưu bền nguồn gốc từng chỉ số.

**Giải thích** Khối khôi phục có màu riêng, không suy đoán A/B từ bộ đếm tổng.

**Code** chunkOrigins, chunkBins. **Minh chứng** Restart rồi nhìn màu khôi phục.

## 39 Log có đủ để chứng minh SYN/ACK không?

Mức Giới hạn.

**Trả lời ngắn** Log chỉ có hành động ứng dụng.

**Giải thích** Cần packet capture để quan sát stack TCP, log giới hạn có thể mất sự kiện cũ.

**Code** networkEvents, events. **Minh chứng** So log với Wireshark.

## 40 Token quản trị bảo vệ gì?

Mức Code.

**Trả lời ngắn** Giới hạn thao tác điều khiển từ trang localhost.

**Giải thích** Cùng với remote loopback và Host guard, token không xác thực peer trên LAN.

**Code** LanNode.handle. **Minh chứng** Gọi API thiếu token trả 403.

## 41 342 assertion là 342 test case không?

Mức Giới hạn.

**Trả lời ngắn** Đó là 342 điều kiện kiểm tra trong bảy suite.

**Giải thích** Một tình huống có thể chứa nhiều assertion, chạy loopback không chứng minh LAN vật lý.

**Code** src/test. **Minh chứng** Xem output từng suite.

## 42 Mất điện có bảo đảm không mất chunk không?

Mức Thiết kế.

**Trả lời ngắn** Chunk được kiểm tra lại khi mở, chưa có cam kết fsync.

**Giải thích** Atomic rename tránh công bố nửa file nhưng độ bền còn phụ thuộc hệ thống tệp/phần cứng.

**Code** atomicWrite, validateSaved. **Minh chứng** Giải thích giới hạn, không thử phá máy.

## 43 Checkpoint thống kê có chính xác tuyệt đối khi máy mất điện không?
**Trả lời ngắn** Chunk được kiểm hash lại, còn thống kê có thể thiếu phần sau checkpoint gần nhất.
**Giải thích** Ghi chunk và checkpoint thống kê là hai thao tác, chưa có transaction/fsync chung. Nếu tổng byte lưu nhỏ hơn byte khối khôi phục, historyCoverage ghi checkpoint-gap. Không tự cộng bù nguồn chưa ghi nhận.
**Code** restoreStatistics, restoreTelemetry và checkpoint. **Minh chứng** AcceptanceRegressionTest với lịch sử cũ/hỏng, cần kiểm riêng cắt tiến trình để quan sát khoảng thiếu.

## 44 Vì sao không giữ synchronized trong lúc hỏi manifest?
**Trả lời ngắn** Request mạng có thể chờ timeout, giữ khóa sẽ làm status và shutdown chờ theo.
**Giải thích** download kiểm trước, thả khóa để hỏi mạng, rồi khóa lại kiểm job/giới hạn để tránh tạo trùng hoặc vượt bốn phiên.
**Code** LanNode.download. **Minh chứng** responsiveManifest giữ server nguồn chậm và yêu cầu status với timeout hai giây.

## 45 Số byte tích lũy khác byte tệp hiện có thế nào?
**Trả lời ngắn** Byte tích lũy đếm các lần nhận hợp lệ, received đếm khối hiện có.
**Giải thích** Một khối hỏng phải tải lại sẽ thêm vào tích lũy, trong khi received chỉ tính bản hợp lệ hiện tại. Resume khối còn đúng không nhận lại nên không cộng trùng. Legacy history không đủ byte theo nguồn phải ghi phần thiếu.
**Code** received, totalDownloadedBytes, sourceBytes. **Minh chứng** restart và lặp resume trong AcceptanceRegressionTest.
