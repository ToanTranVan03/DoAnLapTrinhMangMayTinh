# 60 câu hỏi bảo vệ LAN Transfer

Ôn theo nhóm. Đọc câu hỏi, tự nói trước khi xem đáp án. Đối chiếu [mã nguồn](../src/main/java/vn/doan/laptrinhmang/), [test](../src/test/java/vn/doan/laptrinhmang/) và [17 vị trí trong bản thu](wireshark/CHECKLIST_17_ANH.md). U là tìm nguồn, M là đa nguồn, F là gây lỗi. Các thao tác gợi ý là cách kiểm tra, chỉ số đã quan sát có trong [báo cáo mạng](wireshark/BAO_CAO_THUC_NGHIEM.md) và [CSV TLS](wireshark/tls15_summary.csv). Bộ này biên tập lại [45 câu trước](CAU_HOI_PHAN_BIEN.md) và thêm 15 tình huống.

## Kiến thức lập trình mạng

### 1. Project có sử dụng Socket không?

Mức Code.

**Trả lời ngắn** Có DatagramSocket trực tiếp cho UDP và socket TCP qua thư viện HTTP.

**Giải thích** Mã chính không tự tạo ServerSocket cho giao thức tệp, JDK và hệ điều hành quản lý phần dưới.

**Tra mã** PeerDiscovery, Wire.

**Minh chứng hoặc cách kiểm tra** Mở import và lệnh socket UDP.

### 2. Có phải P2P không?

Mức Thiết kế.

**Trả lời ngắn** Có vai trò ngang hàng ở mức chia sẻ dữ liệu.

**Giải thích** Node vừa nhận vừa phục vụ khối, không có tracker trung tâm trong bản này.

**Tra mã** LanNode.

**Minh chứng hoặc cách kiểm tra** R cung cấp cho node khác.

### 3. Khác BitTorrent thế nào?

Mức Thiết kế.

**Trả lời ngắn** Đây là giao thức LAN nhỏ dùng HTTP và UDP riêng.

**Giải thích** Không triển khai giao thức BitTorrent, DHT, tracker hay cơ chế incentive tương ứng.

**Tra mã** Wire, PeerDiscovery.

**Minh chứng hoặc cách kiểm tra** Đối chiếu endpoint LANFILE.

### 4. Vì sao không cần tracker?

Mức Thiết kế.

**Trả lời ngắn** Nguồn được nhập URL hoặc tìm UDP trực tiếp.

**Giải thích** Đổi lại discovery bị giới hạn mạng và quy mô danh sách.

**Tra mã** PeerDiscovery.

**Minh chứng hoặc cách kiểm tra** Nhập URL khi không có broadcast.

### 5. Phần nào TCP làm, phần nào ứng dụng làm?

Mức Trung bình.

**Trả lời ngắn** TCP giữ luồng kết nối, ứng dụng định danh khối và giữ tiến độ.

**Giải thích** HTTP do JDK, manifest/hash/planner/checkpoint do project.

**Tra mã** Wire, DownloadJob.

**Minh chứng hoặc cách kiểm tra** Giải thích sơ đồ tầng.

### 6. Vì sao R chạy cổng 19483 nhưng kết nối từ 58744?

**Trả lời ngắn** Một cổng để lắng nghe, một cổng tạm để gửi.

**Giải thích** Hệ điều hành chọn cổng tạm khi R mở kết nối ra. Phân biệt chiều bằng SYN đầu tiên và cặp địa chỉ cùng cổng.

**Tra mã** LanNode.start, Wire.Client.get.

**Minh chứng hoặc cách kiểm tra** M luồng 0 từ 58744 tới 19481.

## Java và đa luồng

### 7. Tránh tải trùng khối thế nào?

Mức Code.

**Trả lời ngắn** Một chỉ số chỉ được xếp một lần trong batch.

**Giải thích** AtomicBoolean ngăn hai vòng run trên một job, vòng sau dựa vào done.

**Tra mã** run, start.

**Minh chứng hoặc cách kiểm tra** Đọc missing và batch.

### 8. Nhiều luồng ghi dữ liệu xử lý thế nào?

Mức Code.

**Trả lời ngắn** Mỗi worker ghi chunk riêng, trạng thái chung dùng monitor.

**Giải thích** atomicWrite dùng file tạm, synchronized bảo vệ done và snapshot, invokeAll chờ batch.

**Tra mã** fetchObserved, Wire.atomicWrite.

**Minh chứng hoặc cách kiểm tra** Kiểm source và hash sau tải.

### 9. Vì sao không giữ synchronized trong lúc hỏi manifest?

**Trả lời ngắn** Request mạng có thể chờ timeout, giữ khóa sẽ làm status và shutdown chờ theo.

**Giải thích** download kiểm trước, thả khóa để hỏi mạng, rồi khóa lại kiểm job/giới hạn để tránh tạo trùng hoặc vượt bốn phiên.

**Tra mã** LanNode.download.

**Minh chứng hoặc cách kiểm tra** responsiveManifest giữ server nguồn chậm và yêu cầu status với timeout hai giây.

### 10. Vì sao khóa lâu làm giao diện chậm?

**Trả lời ngắn** Thao tác khác cần cùng khóa phải đợi.

**Giải thích** Nếu giữ khóa lúc nguồn chậm, yêu cầu xem trạng thái bị chặn theo. Đọc mạng ngoài khóa rồi kiểm lại điều kiện khi vào lại vùng đồng bộ.

**Tra mã** LanNode.download.

**Minh chứng hoặc cách kiểm tra** AcceptanceRegressionTest, responsiveManifest.

### 11. Luồng ảo có thay giới hạn tài nguyên không?

**Trả lời ngắn** Vẫn phải giới hạn đồng thời.

**Giải thích** Luồng ảo giảm chi phí chờ. Mỗi lần đọc vẫn tốn bộ nhớ và đĩa. Tối đa bốn khối mỗi đợt giúp giới hạn lượng đang xử lý.

**Tra mã** DownloadJob.run.

**Minh chứng hoặc cách kiểm tra** M có hai yêu cầu giao nhau. Giới hạn bốn đọc từ code.

## TCP và UDP

### 12. Tại sao chọn TCP để truyền tệp?

Mức Cơ bản.

**Trả lời ngắn** Cần luồng byte có thứ tự và xử lý truyền lại trong kết nối.

**Giải thích** Wire.Client.get tận dụng HTTP/TCP, ứng dụng vẫn kiểm hash và lưu tiến độ.

**Tra mã** Wire.Client.get.

**Minh chứng hoặc cách kiểm tra** Quan sát GET chunk và hash đầu/cuối.

### 13. Tại sao UDP để tìm node?

Mức Cơ bản.

**Trả lời ngắn** Thông điệp tìm ngắn có thể gửi broadcast và thử lại.

**Giải thích** PeerDiscovery.find gửi nhiều địa chỉ/cổng và thu phản hồi trong thời hạn.

**Tra mã** PeerDiscovery.find.

**Minh chứng hoặc cách kiểm tra** Tìm node và lọc UDP.

### 14. Tại sao không dùng UDP cho toàn hệ thống?

Mức Thiết kế.

**Trả lời ngắn** Truyền tệp cần bổ sung cơ chế tin cậy nếu dùng UDP.

**Giải thích** Phải tự xử lý thứ tự, ACK, truyền lại và tắc nghẽn, tăng phạm vi đề tài.

**Tra mã** Wire.Client.

**Minh chứng hoặc cách kiểm tra** Đối chiếu UDP discovery và HTTP chunk.

### 15. Có tự lập trình TCP handshake không?

Mức Code.

**Trả lời ngắn** Handshake do hệ điều hành thực hiện.

**Giải thích** Client HTTP kích hoạt kết nối khi cần, SYN/ACK không phải lệnh Java tự gửi.

**Tra mã** Wire.Client.get.

**Minh chứng hoặc cách kiểm tra** Wireshark trên kết nối mới.

### 16. Chunk 1 MiB là một gói TCP không?

Mức Cơ bản.

**Trả lời ngắn** Đó là đơn vị dữ liệu ứng dụng.

**Giải thích** Một chunk có thể qua nhiều segment và gói IP, JDK trả luồng byte.

**Tra mã** Manifest.CHUNK_SIZE.

**Minh chứng hoặc cách kiểm tra** So sánh Content-Length với packet length.

### 17. UDP broadcast bị chặn thì sao?

Mức Trung bình.

**Trả lời ngắn** Nhập URL nguồn thủ công.

**Giải thích** Không tìm thấy qua UDP không chứng minh peer HTTP bị tắt.

**Tra mã** setPeers.

**Minh chứng hoặc cách kiểm tra** Nhập hai IP và Tìm tệp.

### 18. Bốn trả lời UDP có nghĩa bốn máy không?

**Trả lời ngắn** Không, ở đây có hai định danh.

**Giải thích** Nhận nhiều bản tin của cùng node thì hợp nhất kết quả. Mã đối chiếu ghép phản hồi với lượt tìm, không xác thực máy gửi.

**Tra mã** PeerDiscovery.find.

**Minh chứng hoặc cách kiểm tra** U có hai yêu cầu và bốn trả lời.

## HTTP và HTTPS

### 19. HTTP có phải TCP không?

Mức Cơ bản.

**Trả lời ngắn** HTTP thuộc ứng dụng, TCP thuộc vận chuyển.

**Giải thích** Project đặt request/response HTTP trên TCP, HTTPS thêm TLS.

**Tra mã** LanNode.handlePeer.

**Minh chứng hoặc cách kiểm tra** Mở một HTTP stream.

### 20. HTTPS hoạt động thế nào?

Mức Cơ bản.

**Trả lời ngắn** TLS bảo vệ HTTP bằng xác thực và mã hóa phiên.

**Giải thích** Client kiểm chứng thư/tên, hai bên dẫn xuất khóa và bảo vệ dữ liệu.

**Tra mã** TlsSettings, Wire.

**Minh chứng hoặc cách kiểm tra** SecurityLifecycleTest.

### 21. Vì sao dùng HttpServer thay ServerSocket?

Mức Thiết kế.

**Trả lời ngắn** Tận dụng parser, request/response và TLS có sẵn.

**Giải thích** Nhóm tập trung phân tán và phục hồi, tự viết framing là hướng khác cần nhiều kiểm thử.

**Tra mã** LanNode.

**Minh chứng hoặc cách kiểm tra** Mở createContext và handlePeer.

### 22. ServerHello có chứng minh mTLS thành công?

**Trả lời ngắn** Chưa đủ, xác thực có thể thất bại sau đó.

**Giải thích** Đối chiếu kết quả phía client. Ngắt kết nối trước mã HTTP không đồng nghĩa với 403. Không đọc mã HTTP từ lưu lượng chưa giải mã.

**Tra mã** TlsSettings.load, LanNode khởi tạo HTTPS.

**Minh chứng hoặc cách kiểm tra** mTLS luồng 0 ngắt, luồng 1 nhận 200.

### 23. Không thấy GET thì có truyền được không?

**Trả lời ngắn** Có, TLS che nội dung HTTP.

**Giải thích** So HTTP rõ với HTTPS trên cùng nội dung, sau đó đối chiếu trạng thái và hash cuối ở ứng dụng. Đếm GET hiển thị không đo số yêu cầu thật trong TLS.

**Tra mã** Wire.Client.get.

**Minh chứng hoặc cách kiểm tra** tls15_summary.csv có 8 GET rõ ở HTTP và 0 ở HTTPS.

## Wireshark

### 24. Chứng minh ứng dụng dùng TCP và UDP thế nào?

Mức Trung bình.

**Trả lời ngắn** Đối chiếu code với capture và hành động demo.

**Giải thích** Wire/HttpServer dùng TCP, DatagramSocket dùng UDP, log ứng dụng không thay capture handshake.

**Tra mã** Wire, PeerDiscovery.

**Minh chứng hoặc cách kiểm tra** HUONG_DAN_WIRESHARK.md.

### 25. Log có đủ để chứng minh SYN/ACK không?

Mức Giới hạn.

**Trả lời ngắn** Log chỉ có hành động ứng dụng.

**Giải thích** Cần packet capture để quan sát stack TCP, log giới hạn có thể mất sự kiện cũ.

**Tra mã** networkEvents, events.

**Minh chứng hoặc cách kiểm tra** So log với Wireshark.

### 26. Làm sao biết TLS 1.3?

**Trả lời ngắn** Xem Supported Versions của ServerHello.

**Giải thích** Giá trị 0x0304 là phiên bản được chọn. Trường tương thích 0x0303 có thể khiến người đọc nhầm nếu bỏ qua phần mở rộng.

**Tra mã** TlsSettings.load, JSSE.

**Minh chứng hoặc cách kiểm tra** https.pcapng luồng 0 frame 6.

### 27. Vì sao không cộng 90 HTTP vào 1.365 frame?

**Trả lời ngắn** HTTP đã nằm trong các frame TCP.

**Giải thích** Một frame có nhiều lớp giao thức. Bộ lọc giao thức có thể chọn trùng cùng frame. Đếm theo bản thu và số frame trước khi cộng.

**Tra mã** LanNode.handlePeer.

**Minh chứng hoặc cách kiểm tra** U/M/F có 6 UDP và 1.359 TCP.

### 28. Làm sao chứng minh hai yêu cầu đồng thời?

**Trả lời ngắn** Tìm hai khoảng yêu cầu và phản hồi giao nhau.

**Giải thích** Cùng ID, chỉ số khác nhau, hai cổng nguồn khác nhau. B bắt đầu và kết thúc khi A vẫn đang trả khối 0. Đối chiếu hash để xác nhận nội dung.

**Tra mã** DownloadJob.run.

**Minh chứng hoặc cách kiểm tra** M 50→204 và 61→154.

### 29. Vì sao loại lượt đa nguồn đầu?

**Trả lời ngắn** Bộ thu báo rơi 74 gói.

**Giải thích** Thiếu trong bản thu có thể làm sai việc tái lắp. Giữ số liệu bất lợi, dùng bản thu lại không báo rơi. Không quy lỗi cho TCP chỉ từ bộ đếm thu.

**Tra mã** Dumpcap, đối chiếu DownloadJob.run.

**Minh chứng hoặc cách kiểm tra** captures.csv, bản 04 hai đợt.

## Thuật toán đa nguồn

### 30. Vì sao chọn 1 MiB?

Mức Thiết kế.

**Trả lời ngắn** Là tham số ban đầu cân bằng metadata và độ hạt phục hồi.

**Giải thích** Chưa có benchmark chứng minh tối ưu, thay đổi cần xét tương thích manifest.

**Tra mã** Manifest.

**Minh chứng hoặc cách kiểm tra** Đọc chunkSize và số hash.

### 31. Biết hai nguồn có cùng tệp bằng cách nào?

Mức Trung bình.

**Trả lời ngắn** Gộp theo SHA-256 toàn nội dung.

**Giải thích** Không dựa vào tên, khối nhận vẫn đối chiếu manifest đã chọn.

**Tra mã** LanNode.discover.

**Minh chứng hoặc cách kiểm tra** Công bố cùng tệp tại A/B.

### 32. Đa nguồn luôn nhanh hơn không?

Mức Thiết kế.

**Trả lời ngắn** Phải đo theo mạng và máy cụ thể.

**Giải thích** NIC, Wi-Fi chung, đĩa và hash có thể là nút thắt, thêm nguồn không đảm bảo tăng tuyến tính.

**Tra mã** Benchmark.

**Minh chứng hoặc cách kiểm tra** A/B/A+B nhiều lượt.

### 33. Rarest-first hoạt động thế nào?

Mức Nâng cao.

**Trả lời ngắn** Ưu tiên khối có ít bản sao đã biết.

**Giải thích** order dùng snapshot availability, nguồn chưa biết được thử theo fallback, không biết toàn mạng.

**Tra mã** ChunkPlanner.order.

**Minh chứng hoặc cách kiểm tra** TransferOptimizationTest.

### 34. Availability có thay hash không?

Mức Code.

**Trả lời ngắn** Chỉ gợi ý nguồn có khối.

**Giải thích** Bitmap có thể lỗi hoặc lỗi thời, fetch vẫn hash mọi khối.

**Tra mã** Availability, ChunkPlanner.

**Minh chứng hoặc cách kiểm tra** Nguồn khai có khối nhưng trả sai.

### 35. Giới hạn băng thông áp dụng ở đâu?

Mức Code.

**Trả lời ngắn** Chung dữ liệu chunk tải vào node.

**Giải thích** Không giới hạn toàn NIC hoặc upload, 0 là không giới hạn.

**Tra mã** BandwidthLimiter.acquire.

**Minh chứng hoặc cách kiểm tra** Đặt KiB/s rồi so thời gian.

### 36. Hai nguồn đều đủ tệp có chứng minh rarest-first tốt hơn?

**Trả lời ngắn** Chưa, các khối có cùng số bản sao.

**Giải thích** Phải tạo độ hiếm khác nhau, giữ nguyên tốc độ và thời điểm mất nguồn, đo lặp. So thời gian hai lượt đang khác điều kiện sẽ gây nhầm.

**Tra mã** ChunkPlanner.order, copies.

**Minh chứng hoặc cách kiểm tra** M và F khác mức 1536 và 384 KiB/s.

## Khôi phục kết nối

### 37. TCP truyền lại rồi vì sao còn Resume?

Mức Trung bình.

**Trả lời ngắn** TCP không lưu tiến độ ứng dụng qua lần chạy.

**Giải thích** Chunk hợp lệ được lưu và hash lại, chỉ tải phần thiếu sau restart.

**Tra mã** validateSaved.

**Minh chứng hoặc cách kiểm tra** Restart R rồi Tiếp tục.

### 38. Mất toàn bộ nguồn thì sao?

Mức Trung bình.

**Trả lời ngắn** Giữ khối đúng và chuyển WAITING khi không tiến triển.

**Giải thích** Lặp lại sau 2 giây, thời gian tổng còn phụ thuộc request timeout.

**Tra mã** DownloadJob.run.

**Minh chứng hoặc cách kiểm tra** Tắt A/B rồi mở B.

### 39. Máy nhận tắt đột ngột thì sao?

Mức Trung bình.

**Trả lời ngắn** Mở lại kiểm chunk đã lưu và chờ Tiếp tục.

**Giải thích** Chunk đang nhận chưa ghi xong có thể phải tải lại, chưa cam kết fsync chống mất điện.

**Tra mã** validateSaved.

**Minh chứng hoặc cách kiểm tra** Restart R với cùng data.

### 40. Số retry mới nghĩa là gì?

Mức Code.

**Trả lời ngắn** Yêu cầu lại cùng chỉ số, có bitmap đã thử được lưu qua checkpoint.

**Giải thích** Không phải TCP retransmission, lần lặp sau resume/restart cũng được tính nếu lịch sử đã thử được lưu. Phạm vi legacy hoặc checkpoint thiếu được ghi rõ.

**Tra mã** fetchObserved.

**Minh chứng hoặc cách kiểm tra** Xem retryRequests sau lỗi.

### 41. Số chuyển nguồn mới nghĩa là gì?

Mức Code.

**Trả lời ngắn** Thử ứng viên tiếp theo sau lỗi cùng khối.

**Giải thích** Không đếm việc hai worker bình thường nhận từ hai nguồn khác nhau.

**Tra mã** fetchObserved.

**Minh chứng hoặc cách kiểm tra** Corrupt A rồi nhận B.

### 42. R tải gì sau khi khởi động lại?

**Trả lời ngắn** Chỉ năm chỉ số còn thiếu trong F.

**Giải thích** R đã xác minh 0 đến 5 và 8. Phần bù trong tập từ 0 đến 11 là 6, 7, 9, 10, 11. Thứ tự yêu cầu có thể khác thứ tự ghép.

**Tra mã** DownloadJob.validateSaved, assemble.

**Minh chứng hoặc cách kiểm tra** F ghi nhận 9, 7, 6, 10, 11.

## Bảo mật

### 43. TCP tin cậy vì sao còn SHA-256?

Mức Trung bình.

**Trả lời ngắn** Cần kiểm đúng nội dung theo manifest và dữ liệu lưu trên đĩa.

**Giải thích** Hash phát hiện byte sai từ nguồn, khối lưu bị hỏng và sai ghép, vượt phạm vi một TCP connection.

**Tra mã** Manifest, DownloadJob.

**Minh chứng hoặc cách kiểm tra** Nguồn trả sai hash bị loại.

### 44. Nguồn gửi sai dữ liệu thì sao?

Mức Trung bình.

**Trả lời ngắn** Loại khối và thử nguồn khác.

**Giải thích** Không đặt done trước khi size và hash đúng, lỗi được ghi.

**Tra mã** fetchObserved.

**Minh chứng hoặc cách kiểm tra** ObservabilityTest với corrupt proxy.

### 45. Manifest không đáng tin thì sao?

Mức Nâng cao.

**Trả lời ngắn** Hash không tự chứng minh nguồn đáng tin.

**Giải thích** Kẻ thay metadata và dữ liệu có thể giữ chúng nhất quán, cần trust/TLS và chính sách nhận nguồn.

**Tra mã** remoteManifest, TlsSettings.

**Minh chứng hoặc cách kiểm tra** So sánh HTTP và HTTPS được tin.

### 46. mTLS khác TLS thường ở đâu?

Mức Trung bình.

**Trả lời ngắn** Server còn yêu cầu chứng thư client.

**Giải thích** NeedClientAuth bật ở HttpsServer, client cần khóa/chứng thư được server tin.

**Tra mã** LanNode constructor.

**Minh chứng hoặc cách kiểm tra** Client thiếu chứng thư bị từ chối.

### 47. SHA-256 mã hóa dữ liệu không?

Mức Cơ bản.

**Trả lời ngắn** SHA-256 là hàm băm một chiều.

**Giải thích** Hash không che nội dung truyền, TLS xử lý bảo vệ đường truyền.

**Tra mã** Manifest.hash.

**Minh chứng hoặc cách kiểm tra** Mở payload HTTP trong capture.

### 48. Token quản trị bảo vệ gì?

Mức Code.

**Trả lời ngắn** Giới hạn thao tác điều khiển từ trang localhost.

**Giải thích** Cùng với remote loopback và Host guard, token không xác thực peer trên LAN.

**Tra mã** LanNode.handle.

**Minh chứng hoặc cách kiểm tra** Gọi API thiếu token trả 403.

### 49. Cipher Suite có cho biết chứng thư client không?

**Trả lời ngắn** Không, cần kiểm tra riêng yêu cầu xác thực.

**Giải thích** Bộ mã của TLS 1.3 mô tả thuật toán bảo vệ bản ghi và hàm băm phục vụ dẫn xuất khóa. Hai luồng chọn cùng bộ mã vẫn có thể khác kết quả xác thực.

**Tra mã** TlsSettings.load.

**Minh chứng hoặc cách kiểm tra** TLS_AES_256_GCM_SHA384 và hai phép thăm dò mTLS.

## Source code

### 50. Nguồn hiện RESPONDED có chắc còn online không?

Mức Giới hạn.

**Trả lời ngắn** Đó là kết quả yêu cầu gần nhất.

**Giải thích** Chưa có heartbeat liên tục, tên trạng thái phải đọc đúng phạm vi.

**Tra mã** sourceDetails.

**Minh chứng hoặc cách kiểm tra** Dừng nguồn sau khi tệp đã xong.

### 51. Xóa chunk tạm có mất khả năng chia sẻ không?

Mức Code.

**Trả lời ngắn** Job hoàn tất đọc từ tệp cuối.

**Giải thích** cleanup chỉ thực hiện sau khi kiểm hash tệp hoàn tất.

**Tra mã** cleanupTemporary, readChunk.

**Minh chứng hoặc cách kiểm tra** Dọn rồi tải ở node khác.

### 52. Có lưu nguồn gốc từng chunk qua restart không?

Mức Giới hạn.

**Trả lời ngắn** Hiện chưa lưu bền nguồn gốc từng chỉ số.

**Giải thích** Khối khôi phục có màu riêng, không suy đoán A/B từ bộ đếm tổng.

**Tra mã** chunkOrigins, chunkBins.

**Minh chứng hoặc cách kiểm tra** Restart rồi nhìn màu khôi phục.

### 53. 342 assertion là 342 test case không?

Mức Giới hạn.

**Trả lời ngắn** Đó là 342 điều kiện kiểm tra trong bảy suite.

**Giải thích** Một tình huống có thể chứa nhiều assertion, chạy loopback không chứng minh LAN vật lý.

**Tra mã** src/test.

**Minh chứng hoặc cách kiểm tra** Xem output từng suite.

### 54. Số byte tích lũy khác byte tệp hiện có thế nào?

**Trả lời ngắn** Byte tích lũy đếm các lần nhận hợp lệ, received đếm khối hiện có.

**Giải thích** Một khối hỏng phải tải lại sẽ thêm vào tích lũy, trong khi received chỉ tính bản hợp lệ hiện tại. Resume khối còn đúng không nhận lại nên không cộng trùng. Legacy history không đủ byte theo nguồn phải ghi phần thiếu.

**Tra mã** received, totalDownloadedBytes, sourceBytes.

**Minh chứng hoặc cách kiểm tra** restart và lặp resume trong AcceptanceRegressionTest.

### 55. Tệp 4.194.323 byte có bao nhiêu khối?

**Trả lời ngắn** Năm khối, cuối cùng dài 19 byte.

**Giải thích** Lấy kích thước trừ bốn lần 1.048.576. Kiểm đúng số byte còn lại để tránh coi khối ngắn hợp lệ là lỗi.

**Tra mã** Manifest.length.

**Minh chứng hoặc cách kiểm tra** tls15_summary.csv, completed_chunks bằng 5.

## Nâng cao và tình huống thực tế

### 56. Ngoài LAN có hạn chế gì?

Mức Giới hạn.

**Trả lời ngắn** Broadcast không đi qua mạng định tuyến thông thường.

**Giải thích** NAT, truy cập nguồn, trust, giới hạn tài nguyên và chính sách bảo mật cần thiết kế thêm.

**Tra mã** PeerDiscovery, LanNode.

**Minh chứng hoặc cách kiểm tra** Chưa kiểm chứng WAN.

### 57. Đĩa đầy khi lưu chunk thì sao?

Mức Code.

**Trả lời ngắn** Phiên có thể sang ERROR và giữ chunk trước đó.

**Giải thích** Không đánh done cho write thất bại, giải phóng dung lượng rồi resume.

**Tra mã** atomicWrite, run.

**Minh chứng hoặc cách kiểm tra** Thử trong môi trường đĩa hạn chế riêng.

### 58. Mất điện có bảo đảm không mất chunk không?

Mức Thiết kế.

**Trả lời ngắn** Chunk được kiểm tra lại khi mở, chưa có cam kết fsync.

**Giải thích** Atomic rename tránh công bố nửa file nhưng độ bền còn phụ thuộc hệ thống tệp/phần cứng.

**Tra mã** atomicWrite, validateSaved.

**Minh chứng hoặc cách kiểm tra** Giải thích giới hạn, không thử phá máy.

### 59. Checkpoint thống kê có chính xác tuyệt đối khi máy mất điện không?

**Trả lời ngắn** Chunk được kiểm hash lại, còn thống kê có thể thiếu phần sau checkpoint gần nhất.

**Giải thích** Ghi chunk và checkpoint thống kê là hai thao tác, chưa có transaction/fsync chung. Nếu tổng byte lưu nhỏ hơn byte khối khôi phục, historyCoverage ghi checkpoint-gap. Không tự cộng bù nguồn chưa ghi nhận.

**Tra mã** restoreStatistics, restoreTelemetry và checkpoint.

**Minh chứng hoặc cách kiểm tra** AcceptanceRegressionTest với lịch sử cũ/hỏng, cần kiểm riêng cắt tiến trình để quan sát khoảng thiếu.

### 60. Vì sao F có 17 GET nhưng 12 khối?

**Trả lời ngắn** GET chỉ ghi nhận lần yêu cầu.

**Giải thích** Nguồn lỗi khiến một chỉ số có thể được hỏi nhiều lần. Chỉ đếm khối hoàn tất sau khi xác minh và ghi thành công. Không suy số retry từ hiệu hai số.

**Tra mã** DownloadJob.fetchObserved.

**Minh chứng hoặc cách kiểm tra** F, khối 5 chuyển sang B.
