# 15 câu hỏi quan trọng để luyện phản biện

Đây là lựa chọn luyện tập theo trọng tâm ghi âm và đề tài, không phải dự đoán chắc chắn câu hỏi của giảng viên. Đọc câu ngắn khoảng 20–30 giây, sau đó luyện phần truy vấn.

## 1 Tại sao chọn TCP để truyền tệp?

**Câu trả lời khoảng 20–30 giây** Cần luồng byte có thứ tự và xử lý truyền lại trong kết nối. Wire.get tận dụng HTTP/TCP, ứng dụng vẫn kiểm hash và lưu tiến độ. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Không. Thư viện có thể tái sử dụng TCP connection, cần bắt từ đầu luồng để thấy handshake. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** Wire.get. **Minh chứng** Quan sát GET chunk và hash đầu/cuối.

**Truy vấn tiếp** Nếu một kết nối đã mở có luôn có handshake mới cho từng GET?

**Cách trả lời** Không. Thư viện có thể tái sử dụng TCP connection, cần bắt từ đầu luồng để thấy handshake.

## 2 Tại sao UDP để tìm node?

**Câu trả lời khoảng 20–30 giây** Thông điệp tìm ngắn có thể gửi broadcast và thử lại. PeerDiscovery.find gửi nhiều địa chỉ/cổng và thu phản hồi trong thời hạn. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Nonce chỉ ghép lượt tìm, discovery chưa xác thực. TLS/trust và chính sách nguồn giải quyết phần danh tính. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** PeerDiscovery.find. **Minh chứng** Tìm node và lọc UDP.

**Truy vấn tiếp** Nonce có ngăn được peer giả mạo?

**Cách trả lời** Nonce chỉ ghép lượt tìm, discovery chưa xác thực. TLS/trust và chính sách nguồn giải quyết phần danh tính.

## 3 HTTP có phải TCP không?

**Câu trả lời khoảng 20–30 giây** HTTP thuộc ứng dụng, TCP thuộc vận chuyển. Project đặt request/response HTTP trên TCP, HTTPS thêm TLS. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** HTTP/3 dùng QUIC, nhưng project này dùng HTTP trên TCP của JDK. Cần nói theo phiên bản đang triển khai. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** LanNode.handlePeer. **Minh chứng** Mở một HTTP stream.

**Truy vấn tiếp** HTTP/3 có dùng TCP không?

**Cách trả lời** HTTP/3 dùng QUIC, nhưng project này dùng HTTP trên TCP của JDK. Cần nói theo phiên bản đang triển khai.

## 4 Project có sử dụng Socket không?

**Câu trả lời khoảng 20–30 giây** Có DatagramSocket trực tiếp cho UDP và socket TCP qua thư viện HTTP. Mã chính không tự tạo ServerSocket cho giao thức tệp, JDK và hệ điều hành quản lý phần dưới. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Mã ứng dụng không gửi SYN trực tiếp, hệ điều hành thực hiện sau khi thư viện cần kết nối. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** PeerDiscovery, Wire. **Minh chứng** Mở import và lệnh socket UDP.

**Truy vấn tiếp** Có thể chỉ được dòng code gửi SYN không?

**Cách trả lời** Mã ứng dụng không gửi SYN trực tiếp, hệ điều hành thực hiện sau khi thư viện cần kết nối.

## 5 TCP tin cậy vì sao còn SHA-256?

**Câu trả lời khoảng 20–30 giây** Cần kiểm đúng nội dung theo manifest và dữ liệu lưu trên đĩa. Hash phát hiện byte sai từ nguồn, khối lưu bị hỏng và sai ghép, vượt phạm vi một TCP connection. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Hash chỉ kiểm nội dung theo metadata. Phải xác lập độ tin cậy manifest/nguồn, không coi hash là chứng thực. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** Manifest, DownloadJob. **Minh chứng** Nguồn trả sai hash bị loại.

**Truy vấn tiếp** Nếu cả hash trong manifest bị đổi thì sao?

**Cách trả lời** Hash chỉ kiểm nội dung theo metadata. Phải xác lập độ tin cậy manifest/nguồn, không coi hash là chứng thực.

## 6 TCP truyền lại rồi vì sao còn Resume?

**Câu trả lời khoảng 20–30 giây** TCP không lưu tiến độ ứng dụng qua lần chạy. Chunk hợp lệ được lưu và hash lại, chỉ tải phần thiếu sau restart. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Một bên là segment trong kết nối, bên kia là yêu cầu chunk lại ở ứng dụng và được lưu theo bitmap đã thử. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** validateSaved. **Minh chứng** Restart R rồi Tiếp tục.

**Truy vấn tiếp** TCP retransmission khác retryRequests thế nào?

**Cách trả lời** Một bên là segment trong kết nối, bên kia là yêu cầu chunk lại ở ứng dụng và được lưu theo bitmap đã thử.

## 7 Chunk 1 MiB là một gói TCP không?

**Câu trả lời khoảng 20–30 giây** Đó là đơn vị dữ liệu ứng dụng. Một chunk có thể qua nhiều segment và gói IP, JDK trả luồng byte. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Không. TCP là luồng byte, kích thước packet phụ thuộc MSS, IP, mạng và offload. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** Manifest.CHUNK_SIZE. **Minh chứng** So sánh Content-Length với packet length.

**Truy vấn tiếp** Một HTTP response có vừa đúng một packet không?

**Cách trả lời** Không. TCP là luồng byte, kích thước packet phụ thuộc MSS, IP, mạng và offload.

## 8 Biết hai nguồn có cùng tệp bằng cách nào?

**Câu trả lời khoảng 20–30 giây** Gộp theo SHA-256 toàn nội dung. Không dựa vào tên, khối nhận vẫn đối chiếu manifest đã chọn. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Đó là các nội dung khác, danh mục không gộp theo tên. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** LanNode.discover. **Minh chứng** Công bố cùng tệp tại A/B.

**Truy vấn tiếp** Tên giống nhau nhưng hash khác thì sao?

**Cách trả lời** Đó là các nội dung khác, danh mục không gộp theo tên.

## 9 Manifest không đáng tin thì sao?

**Câu trả lời khoảng 20–30 giây** Hash không tự chứng minh nguồn đáng tin. Kẻ thay metadata và dữ liệu có thể giữ chúng nhất quán, cần trust/TLS và chính sách nhận nguồn. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** TLS bảo vệ kênh và danh tính theo trust, peer tin cậy vẫn có thể lỗi hoặc cung cấp metadata sai. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** remoteManifest, TlsSettings. **Minh chứng** So sánh HTTP và HTTPS được tin.

**Truy vấn tiếp** TLS có đảm bảo peer luôn gửi đúng tệp không?

**Cách trả lời** TLS bảo vệ kênh và danh tính theo trust, peer tin cậy vẫn có thể lỗi hoặc cung cấp metadata sai.

## 10 Mất toàn bộ nguồn thì sao?

**Câu trả lời khoảng 20–30 giây** Giữ khối đúng và chuyển WAITING khi không tiến triển. Lặp lại sau 2 giây, thời gian tổng còn phụ thuộc request timeout. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Không, đó là thời gian nghỉ sau lượt không tiến triển, còn có timeout, planner và độ trễ mạng. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** DownloadJob.run. **Minh chứng** Tắt A/B rồi mở B.

**Truy vấn tiếp** Hai giây là thời gian phục hồi tuyệt đối?

**Cách trả lời** Không, đó là thời gian nghỉ sau lượt không tiến triển, còn có timeout, planner và độ trễ mạng.

## 11 Máy nhận tắt đột ngột thì sao?

**Câu trả lời khoảng 20–30 giây** Mở lại kiểm chunk đã lưu và chờ Tiếp tục. Chunk đang nhận chưa ghi xong có thể phải tải lại, chưa cam kết fsync chống mất điện. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Chỉ đến checkpoint đã ghi. Chunk và thống kê không có transaction chung, historyCoverage thể hiện khoảng thiếu phát hiện được. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** validateSaved. **Minh chứng** Restart R với cùng data.

**Truy vấn tiếp** Byte nguồn có chắc được lưu đầy đủ trước khi tắt máy?

**Cách trả lời** Chỉ đến checkpoint đã ghi. Chunk và thống kê không có transaction chung, historyCoverage thể hiện khoảng thiếu phát hiện được.

## 12 Rarest-first hoạt động thế nào?

**Câu trả lời khoảng 20–30 giây** Ưu tiên khối có ít bản sao đã biết. order dùng snapshot availability, nguồn chưa biết được thử theo fallback, không biết toàn mạng. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Có thể yêu cầu khối không còn có, vẫn kiểm hash và thử ứng viên khác, làm mới snapshot ở lượt sau. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** ChunkPlanner.order. **Minh chứng** TransferOptimizationTest.

**Truy vấn tiếp** Nếu snapshot availability đã cũ thì sao?

**Cách trả lời** Có thể yêu cầu khối không còn có, vẫn kiểm hash và thử ứng viên khác, làm mới snapshot ở lượt sau.

## 13 HTTPS hoạt động thế nào?

**Câu trả lời khoảng 20–30 giây** TLS bảo vệ HTTP bằng xác thực và mã hóa phiên. Client kiểm chứng thư/tên, hai bên dẫn xuất khóa và bảo vệ dữ liệu. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Mô tả đó không phù hợp. Key share tạo bí mật chung, chữ ký chứng minh khóa riêng, khóa đối xứng bảo vệ dữ liệu phiên. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** TlsSettings, Wire. **Minh chứng** SecurityLifecycleTest.

**Truy vấn tiếp** TLS 1.3 có gửi session key bằng RSA không?

**Cách trả lời** Mô tả đó không phù hợp. Key share tạo bí mật chung, chữ ký chứng minh khóa riêng, khóa đối xứng bảo vệ dữ liệu phiên.

## 14 mTLS khác TLS thường ở đâu?

**Câu trả lời khoảng 20–30 giây** Server còn yêu cầu chứng thư client. NeedClientAuth bật ở HttpsServer, client cần khóa/chứng thư được server tin. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Nó xác thực chứng thư client theo trust. Quyền tệp/nhóm người dùng chi tiết cần chính sách bổ sung, bản này chưa có ACL theo người dùng. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** LanNode constructor. **Minh chứng** Client thiếu chứng thư bị từ chối.

**Truy vấn tiếp** mTLS thay quyền truy cập tệp chưa?

**Cách trả lời** Nó xác thực chứng thư client theo trust. Quyền tệp/nhóm người dùng chi tiết cần chính sách bổ sung, bản này chưa có ACL theo người dùng.

## 15 Đa nguồn luôn nhanh hơn không?

**Câu trả lời khoảng 20–30 giây** Phải đo theo mạng và máy cụ thể. NIC, Wi-Fi chung, đĩa và hash có thể là nút thắt, thêm nguồn không đảm bảo tăng tuyến tính. Nhóm đối chiếu bằng code và tình huống demo thay vì chỉ đọc tên giao thức.

**Chuyên sâu** Cùng nghẽn NIC/Wi-Fi, đĩa, CPU hash và metadata tạo overhead. Cần lặp, ghi điều kiện và so cả A lẫn B. Cần phân biệt kết quả ứng dụng đã kiểm chứng với cơ chế giao thức do OS/JDK thực hiện.

**Vị trí code và demo** Benchmark. **Minh chứng** A/B/A+B nhiều lượt.

**Truy vấn tiếp** Tại sao A+B có thể chậm hơn B?

**Cách trả lời** Cùng nghẽn NIC/Wi-Fi, đĩa, CPU hash và metadata tạo overhead. Cần lặp, ghi điều kiện và so cả A lẫn B.
