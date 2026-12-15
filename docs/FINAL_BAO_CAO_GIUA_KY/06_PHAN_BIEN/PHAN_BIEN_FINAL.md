# 80 câu phản biện LAN Transfer

Nhóm 1 · Ngày báo cáo 17/12/2026. Đọc câu hỏi trước, trả lời trong một câu rồi dùng phần giải thích nếu được hỏi sâu. Các số liệu là kết quả trên một máy Windows.

[Bằng chứng F6](../../THUC_NGHIEM_NETBEANS_F6.md) · [Thực nghiệm nhiều node](../../BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) · [Mã nguồn](../../../src/main/java/vn/doan/laptrinhmang/) · [Bộ câu hỏi nền](../../PHAN_BIEN_V4.md)

## Kiến trúc và tổ chức

### 1. Project có sử dụng Socket không?

**Trả lời ngắn**  Có DatagramSocket trực tiếp cho UDP và socket TCP qua thư viện HTTP.

**Giải thích sâu**  Mã chính không tự tạo ServerSocket cho giao thức tệp, JDK và hệ điều hành quản lý phần dưới.

### 2. Có phải P2P không?

**Trả lời ngắn**  Có vai trò ngang hàng ở mức chia sẻ dữ liệu.

**Giải thích sâu**  Node vừa nhận vừa phục vụ khối, không có tracker trung tâm trong bản này.

### 3. Giống và khác BitTorrent ở đâu?

**Trả lời ngắn**  Cùng chia dữ liệu thành phần nhỏ và có thể tải từ nhiều nguồn.

**Giải thích sâu**  LAN Transfer dùng UDP riêng để dò node và HTTP lấy khối theo ID, không nói giao thức BitTorrent. Hệ thống không triển khai DHT, mạng tracker hay cơ chế trao đổi theo đóng góp của BitTorrent.

### 4. Vì sao không cần tracker và nếu sang LAN thật thì sao?

**Trả lời ngắn**  R hỏi trực tiếp địa chỉ nguồn hoặc tìm bằng UDP.

**Giải thích sâu**  Dùng IP LAN thay 127.0.0.1 giữa các máy. Kiểm tra định tuyến, quyền truy cập TCP và UDP, chính sách mạng và tên hợp lệ trên chứng thư. Có thể nhập URL thủ công nếu broadcast bị chặn.

### 5. Phần nào TCP làm, phần nào ứng dụng làm?

**Trả lời ngắn**  TCP giữ luồng kết nối, ứng dụng định danh khối và giữ tiến độ.

**Giải thích sâu**  HTTP do JDK, manifest/hash/planner/checkpoint do project.

### 6. Vì sao R chạy cổng 19483 nhưng kết nối từ 58744?

**Trả lời ngắn**  Một cổng để lắng nghe, một cổng tạm để gửi.

**Giải thích sâu**  Hệ điều hành chọn cổng tạm khi R mở kết nối ra. Phân biệt chiều bằng SYN đầu tiên và cặp địa chỉ cùng cổng.

### 7. Tránh tải trùng khối thế nào?

**Trả lời ngắn**  Mỗi chỉ số chỉ được xếp một lần trong một đợt.

**Giải thích sâu**  DownloadJob.start dùng compareAndSet để ngăn chạy trùng phiên. Mỗi vòng lập lại danh sách còn thiếu từ mảng done. Thử lại chỉ số từng lỗi là hành vi có chủ đích.

### 8. Nhiều luồng ghi dữ liệu xử lý thế nào?

**Trả lời ngắn**  Mỗi worker ghi chunk riêng, trạng thái chung dùng monitor.

**Giải thích sâu**  atomicWrite dùng file tạm, synchronized bảo vệ done và snapshot, invokeAll chờ batch.

### 9. Vì sao không giữ synchronized trong lúc hỏi manifest?

**Trả lời ngắn**  Request mạng có thể chờ timeout, giữ khóa sẽ làm status và shutdown chờ theo.

**Giải thích sâu**  download kiểm trước, thả khóa để hỏi mạng, rồi khóa lại kiểm job/giới hạn để tránh tạo trùng hoặc vượt bốn phiên.

### 10. Vì sao khóa lâu làm giao diện chậm?

**Trả lời ngắn**  Thao tác khác cần cùng khóa phải đợi.

**Giải thích sâu**  Nếu giữ khóa lúc nguồn chậm, yêu cầu xem trạng thái bị chặn theo. Đọc mạng ngoài khóa rồi kiểm lại điều kiện khi vào lại vùng đồng bộ.

### 11. 10 JVM có tương đương 10 máy thật không?

**Trả lời ngắn**  Không. Đó là mười tiến trình dùng chung một máy Windows.

**Giải thích sâu**  Mỗi tiến trình có cổng, heap, kho và nhật ký riêng. Chúng chia sẻ CPU, đĩa và ngăn xếp mạng. Luồng ảo giúp xử lý việc chờ nhưng không làm tăng băng thông hay xóa giới hạn RAM.

## Giao thức và minh chứng

### 12. Tại sao chọn TCP để truyền tệp?

**Trả lời ngắn**  Cần luồng byte có thứ tự và xử lý truyền lại trong kết nối.

**Giải thích sâu**  Wire.Client.get tận dụng HTTP/TCP, ứng dụng vẫn kiểm hash và lưu tiến độ.

### 13. Tại sao UDP để tìm node?

**Trả lời ngắn**  Thông điệp tìm ngắn có thể gửi broadcast và thử lại.

**Giải thích sâu**  PeerDiscovery.find gửi nhiều địa chỉ/cổng và thu phản hồi trong thời hạn.

### 14. Tại sao không dùng UDP cho toàn hệ thống?

**Trả lời ngắn**  Truyền tệp cần bổ sung cơ chế tin cậy nếu dùng UDP.

**Giải thích sâu**  Phải tự xử lý thứ tự, ACK, truyền lại và tắc nghẽn, tăng phạm vi đề tài.

### 15. Có tự lập trình TCP handshake không?

**Trả lời ngắn**  Handshake do hệ điều hành thực hiện.

**Giải thích sâu**  Client HTTP kích hoạt kết nối khi cần, SYN/ACK không phải lệnh Java tự gửi.

### 16. Chunk 1 MiB là một gói TCP không?

**Trả lời ngắn**  Đó là đơn vị dữ liệu ứng dụng.

**Giải thích sâu**  Một chunk có thể qua nhiều segment và gói IP, JDK trả luồng byte.

### 17. UDP broadcast bị chặn thì sao?

**Trả lời ngắn**  Nhập URL nguồn thủ công.

**Giải thích sâu**  Không tìm thấy qua UDP không chứng minh peer HTTP bị tắt.

### 18. Bốn trả lời UDP có nghĩa bốn máy không?

**Trả lời ngắn**  Không, ở đây có hai định danh.

**Giải thích sâu**  Nhận nhiều bản tin của cùng node thì hợp nhất kết quả. Mã đối chiếu ghép phản hồi với lượt tìm, không xác thực máy gửi.

### 19. HTTP có phải TCP không?

**Trả lời ngắn**  HTTP thuộc ứng dụng, TCP thuộc vận chuyển.

**Giải thích sâu**  Project đặt request/response HTTP trên TCP, HTTPS thêm TLS.

### 20. HTTPS hoạt động thế nào?

**Trả lời ngắn**  TLS bảo vệ HTTP bằng xác thực và mã hóa phiên.

**Giải thích sâu**  Client kiểm chứng thư/tên, hai bên dẫn xuất khóa và bảo vệ dữ liệu.

### 21. Vì sao dùng HttpServer thay ServerSocket?

**Trả lời ngắn**  Tận dụng parser, request/response và TLS có sẵn.

**Giải thích sâu**  Nhóm tập trung phân tán và phục hồi, tự viết framing là hướng khác cần nhiều kiểm thử.

### 22. ServerHello có chứng minh mTLS thành công?

**Trả lời ngắn**  Chưa đủ, xác thực có thể thất bại sau đó.

**Giải thích sâu**  Đối chiếu kết quả phía client. Ngắt kết nối trước mã HTTP không đồng nghĩa với 403. Không đọc mã HTTP từ lưu lượng chưa giải mã.

### 23. Không thấy GET thì có truyền được không?

**Trả lời ngắn**  Có, TLS che nội dung HTTP.

**Giải thích sâu**  So HTTP rõ với HTTPS trên cùng nội dung, sau đó đối chiếu trạng thái và hash cuối ở ứng dụng. Đếm GET hiển thị không đo số yêu cầu thật trong TLS.

### 24. Chứng minh ứng dụng dùng TCP và UDP thế nào?

**Trả lời ngắn**  Đối chiếu code với capture và hành động demo.

**Giải thích sâu**  Wire/HttpServer dùng TCP, DatagramSocket dùng UDP, log ứng dụng không thay capture handshake.

### 25. Log có đủ để chứng minh SYN/ACK không?

**Trả lời ngắn**  Log chỉ có hành động ứng dụng.

**Giải thích sâu**  Cần packet capture để quan sát stack TCP, log giới hạn có thể mất sự kiện cũ.

### 26. Làm sao biết TLS 1.3?

**Trả lời ngắn**  Xem Supported Versions của ServerHello.

**Giải thích sâu**  Giá trị 0x0304 là phiên bản được chọn. Trường tương thích 0x0303 có thể khiến người đọc nhầm nếu bỏ qua phần mở rộng.

### 27. Vì sao không cộng 90 HTTP vào 1.365 frame?

**Trả lời ngắn**  HTTP đã nằm trong các frame TCP.

**Giải thích sâu**  Một frame có nhiều lớp giao thức. Bộ lọc giao thức có thể chọn trùng cùng frame. Đếm theo bản thu và số frame trước khi cộng.

### 28. Vì sao năm nguồn và năm máy nhận có 25 kết nối?

**Trả lời ngắn**  Có 25 cặp khả dĩ và đỉnh đo thực tế là 25 kết nối TCP phía nguồn.

**Giải thích sâu**  T08 lấy mẫu ESTABLISHED trên các cổng nguồn khi cả năm R cùng chạy. Mỗi R lấy khối từ cả năm nguồn. Một cặp có thể mở nhiều kết nối hoặc tái sử dụng, nên không luôn có đúng 25 socket. Đối chiếu các khoảng yêu cầu chồng nhau để giải thích truyền đồng thời.

### 29. Đóng góp được phân chia thế nào và ai quyết định?

**Trả lời ngắn**  Trưởng nhóm phân công bốn phần trách nhiệm, mỗi phần 25%.

**Giải thích sâu**  Toàn điều phối, kiến trúc, HTTP, Web và tích hợp. Huy phụ trách tìm nguồn, TCP, manifest và Wireshark. Tú phụ trách khối, đa luồng, lịch tải và hash. Vũ phụ trách phục hồi, bảo mật và kiểm thử. Tỷ lệ giao việc không chứng minh khối lượng thực hiện hoặc lịch sử commit.

## Lập lịch và phục hồi

### 30. Vì sao chọn 1 MiB?

**Trả lời ngắn**  Là tham số ban đầu cân bằng metadata và độ hạt phục hồi.

**Giải thích sâu**  Chưa có benchmark chứng minh tối ưu, thay đổi cần xét tương thích manifest.

### 31. Biết hai nguồn có cùng tệp bằng cách nào?

**Trả lời ngắn**  Gộp theo SHA-256 toàn nội dung.

**Giải thích sâu**  Không dựa vào tên, khối nhận vẫn đối chiếu manifest đã chọn.

### 32. Vì sao nhiều nguồn chưa chắc nhanh hơn?

**Trả lời ngắn**  Cùng một R vẫn chịu giới hạn tốc độ tổng.

**Giải thích sâu**  T01 một nguồn mất 1,472 giây, T04 năm nguồn mất 1,510 giây. Mỗi R giới hạn 8 MiB/s. Tệp ngắn chịu chi phí kết nối, kiểm tra hash và đọc trạng thái. Không suy rộng từ một lượt mỗi cấu hình.

### 33. Rarest-first hoạt động thế nào?

**Trả lời ngắn**  Ưu tiên khối có ít bản sao đã biết.

**Giải thích sâu**  order dùng snapshot availability, nguồn chưa biết được thử theo fallback, không biết toàn mạng.

### 34. Availability có thay hash không?

**Trả lời ngắn**  Chỉ gợi ý nguồn có khối.

**Giải thích sâu**  Bitmap có thể lỗi hoặc lỗi thời, fetch vẫn hash mọi khối.

### 35. Giới hạn băng thông áp dụng ở đâu?

**Trả lời ngắn**  Các lượt nhận khối cùng một node dùng chung hạn mức.

**Giải thích sâu**  Ví dụ F6 đặt 1024 KiB/s cho R, không cấp riêng 1024 KiB/s cho từng nguồn. Giá trị 0 tắt giới hạn này. Không dùng nó làm tốc độ tải lên hay tốc độ toàn card mạng.

### 36. Rarest-first giảm retry trong điều kiện nào?

**Trả lời ngắn**  Khi P chỉ giữ 0–3 còn A giữ đủ 0–7, RF tránh yêu cầu khối không có tại P.

**Giải thích sâu**  Ở ba lượt mỗi lịch, RF hỏi 4–7 trước và thử lại 0 lần. RR hỏi P về 5 và 7, tổng 6 lần thử lại. Chênh lệch trung bình chỉ khoảng 18 ms. Khi dừng A ở mốc 4, cả hai lịch đều có 6 lần thử lại.

### 37. TCP đã đáng tin cậy thì cần checkpoint làm gì?

**Trả lời ngắn**  TCP bảo đảm luồng byte trong kết nối đang hoạt động.

**Giải thích sâu**  Khi JVM bị dừng, kết nối cũ kết thúc. Ứng dụng phải đọc manifest và băm lại các khối trên đĩa. TCP mới không tự nhớ chỉ số khối đã nhận ở phiên trước.

### 38. Mất toàn bộ nguồn thì sao?

**Trả lời ngắn**  Giữ khối đúng và chuyển WAITING khi không tiến triển.

**Giải thích sâu**  Lặp lại sau 2 giây, thời gian tổng còn phụ thuộc request timeout.

### 39. Máy nhận tắt đột ngột thì sao?

**Trả lời ngắn**  Mở lại kiểm chunk đã lưu và chờ Tiếp tục.

**Giải thích sâu**  Chunk đang nhận chưa ghi xong có thể phải tải lại, chưa cam kết fsync chống mất điện.

### 40. Số retry mới nghĩa là gì?

**Trả lời ngắn**  Yêu cầu lại cùng chỉ số, có bitmap đã thử được lưu qua checkpoint.

**Giải thích sâu**  Không phải TCP retransmission, lần lặp sau resume/restart cũng được tính nếu lịch sử đã thử được lưu. Phạm vi legacy hoặc checkpoint thiếu được ghi rõ.

### 41. Số chuyển nguồn mới nghĩa là gì?

**Trả lời ngắn**  Thử ứng viên tiếp theo sau lỗi cùng khối.

**Giải thích sâu**  Không đếm việc hai worker bình thường nhận từ hai nguồn khác nhau.

### 42. R tải gì sau khi khởi động lại?

**Trả lời ngắn**  Chỉ năm chỉ số còn thiếu trong F.

**Giải thích sâu**  R đã xác minh 0 đến 5 và 8. Phần bù trong tập từ 0 đến 11 là 6, 7, 9, 10, 11. Thứ tự yêu cầu có thể khác thứ tự ghép.

### 43. TCP tin cậy vì sao còn SHA-256?

**Trả lời ngắn**  Cần kiểm đúng nội dung theo manifest và dữ liệu lưu trên đĩa.

**Giải thích sâu**  Hash phát hiện byte sai từ nguồn, khối lưu bị hỏng và sai ghép, vượt phạm vi một TCP connection.

### 44. Nguồn gửi sai dữ liệu thì sao?

**Trả lời ngắn**  Loại khối và thử nguồn khác.

**Giải thích sâu**  Không đặt done trước khi size và hash đúng, lỗi được ghi.

### 45. Manifest không đáng tin thì sao?

**Trả lời ngắn**  Hash không tự chứng minh nguồn đáng tin.

**Giải thích sâu**  Kẻ thay metadata và dữ liệu có thể giữ chúng nhất quán, cần trust/TLS và chính sách nhận nguồn.

## Bảo mật và giới hạn

### 46. mTLS khác TLS thường ở đâu?

**Trả lời ngắn**  Server còn yêu cầu chứng thư client.

**Giải thích sâu**  NeedClientAuth bật ở HttpsServer, client cần khóa/chứng thư được server tin.

### 47. SHA-256 mã hóa dữ liệu không?

**Trả lời ngắn**  SHA-256 là hàm băm một chiều.

**Giải thích sâu**  Hash không che nội dung truyền, TLS xử lý bảo vệ đường truyền.

### 48. Token quản trị bảo vệ gì?

**Trả lời ngắn**  Giới hạn thao tác điều khiển từ trang localhost.

**Giải thích sâu**  Cùng với remote loopback và Host guard, token không xác thực peer trên LAN.

### 49. Cipher Suite có cho biết chứng thư client không?

**Trả lời ngắn**  Không, cần kiểm tra riêng yêu cầu xác thực.

**Giải thích sâu**  Bộ mã của TLS 1.3 mô tả thuật toán bảo vệ bản ghi và hàm băm phục vụ dẫn xuất khóa. Hai luồng chọn cùng bộ mã vẫn có thể khác kết quả xác thực.

### 50. Nguồn hiện RESPONDED có chắc còn online không?

**Trả lời ngắn**  Đó là kết quả yêu cầu gần nhất.

**Giải thích sâu**  Chưa có heartbeat liên tục, tên trạng thái phải đọc đúng phạm vi.

### 51. Xóa chunk tạm có mất khả năng chia sẻ không?

**Trả lời ngắn**  Job hoàn tất đọc từ tệp cuối.

**Giải thích sâu**  cleanup chỉ thực hiện sau khi kiểm hash tệp hoàn tất.

### 52. R có lưu nguồn gốc mỗi khối qua restart không?

**Trả lời ngắn**  R lưu số đóng góp theo nguồn và dấu chờ khi công bố khối, không lưu bảng nguồn bền vững cho mọi chỉ số.

**Giải thích sâu**  restorePending kiểm tra dấu chờ của khối đang ghi. Sau khi hoàn tất, các khối phục hồi có thể có màu riêng. Không thể suy ra từng nguồn từ số tổng.

### 53. 352 phép hồi quy có phải 352 kịch bản tích hợp không?

**Trả lời ngắn**  Không. Đây là số điều kiện được kiểm tra trong bảy bộ hồi quy.

**Giải thích sâu**  T01–T25 là 25 kịch bản riêng. 43 đầu ra cộng một tệp HTTPS tạo 44 tệp so hash. 24 lượt so lịch gồm 18 chính và 6 thăm dò. Không cộng các nhóm thành một tổng.

### 54. Vì sao tám khối nhưng có chín lượt đóng góp?

**Trả lời ngắn**  Một khối từng hợp lệ đã bị hỏng hoặc mất rồi được tải lại.

**Giải thích sâu**  T20 và T21 xác nhận tám khối hợp lệ cuối cùng. Bộ đếm nguồn phản ánh lịch sử nhận, còn tiến độ đếm chỉ số hiện có. Không trừ tùy ý một lượt khỏi bất kỳ nguồn nào.

### 55. Tệp 4.194.323 byte có bao nhiêu khối?

**Trả lời ngắn**  Năm khối, cuối cùng dài 19 byte.

**Giải thích sâu**  Lấy kích thước trừ bốn lần 1.048.576. Kiểm đúng số byte còn lại để tránh coi khối ngắn hợp lệ là lỗi.

### 56. Hạn chế lớn nhất của phép đo là gì?

**Trả lời ngắn**  Chưa thử trên nhiều máy vật lý.

**Giải thích sâu**  T08 đạt 24,057 MiB/s tổng cho năm R. Mỗi R chỉ đạt 4,811–5,133 MiB/s. Cần lặp trên máy riêng với cùng tệp và lịch sự cố trước khi kết luận về Wi-Fi, Ethernet hoặc ảnh hưởng của mất gói.

### 57. Đĩa đầy khi lưu chunk thì sao?

**Trả lời ngắn**  Phiên có thể sang ERROR và giữ chunk trước đó.

**Giải thích sâu**  Không đánh done cho write thất bại, giải phóng dung lượng rồi resume.

### 58. Mất điện có bảo đảm không mất chunk không?

**Trả lời ngắn**  Chunk được kiểm tra lại khi mở, chưa có cam kết fsync.

**Giải thích sâu**  Atomic rename tránh công bố nửa file nhưng độ bền còn phụ thuộc hệ thống tệp/phần cứng.

### 59. Checkpoint thống kê có chính xác tuyệt đối khi máy mất điện không?

**Trả lời ngắn**  Chunk được kiểm hash lại, còn thống kê có thể thiếu phần sau checkpoint gần nhất.

**Giải thích sâu**  Ghi chunk và checkpoint thống kê là hai thao tác, chưa có transaction/fsync chung. Nếu tổng byte lưu nhỏ hơn byte khối khôi phục, historyCoverage ghi checkpoint-gap. Không tự cộng bù nguồn chưa ghi nhận.

### 60. Vì sao F có 17 GET nhưng 12 khối?

**Trả lời ngắn**  GET chỉ ghi nhận lần yêu cầu.

**Giải thích sâu**  Nguồn lỗi khiến một chỉ số có thể được hỏi nhiều lần. Chỉ đếm khối hoàn tất sau khi xác minh và ghi thành công. Không suy số retry từ hiệu hai số.

## Đọc số liệu thực nghiệm

### 61. Vì sao R đọc lại đúng 116 khối sau khi dừng JVM?

**Trả lời ngắn**  R đã ghi dữ liệu xuống đĩa và mở đúng kho cũ.

**Giải thích sâu**  Số trên thanh tiến độ không tự khôi phục dữ liệu. Mỗi tệp phải qua kiểm tra độ dài và băm. Ảnh 02 ghi RECOVERY 116 và bảng vẫn cộng được 30 + 86. JSON ghi RECOVERY 128 vì R mở lại thêm một lần sau khi tải xong. recoveryCount đếm lần khôi phục có dữ liệu, không đếm số tệp đã tải.

### 62. Muốn kiểm tra mốc 116 trên ổ đĩa, nên xem những tệp nào?

**Trả lời ngắn**  Xem thư mục transfers theo ID của tệp ở R.

**Giải thích sâu**  Trong data-netbeans-R/transfers/<ID>, manifest.txt mô tả tệp, peers.txt lưu địa chỉ, statistics.properties lưu bộ đếm và các tệp .chunk lưu dữ liệu. Sau khi hoàn thành đã có 128 khối nên bằng chứng mốc 116 là ảnh lúc mở lại.

### 63. Có phải R chờ tải xong cả bốn khối mới ghi thống kê?

**Trả lời ngắn**  Mỗi khối hợp lệ có bước ghi riêng.

**Giải thích sâu**  Trong khóa của phiên, R lưu dấu chờ và thống kê trước khối, ghi tệp, cộng đúng số byte rồi lưu lại. Đợt tối đa bốn tác vụ giới hạn mức song song. Việc nhận qua mạng vẫn có thể diễn ra đồng thời.

### 64. Nếu statistics.properties hỏng thì có phải bỏ cả 116 khối?

**Trả lời ngắn**  Cần kiểm tra riêng dữ liệu và lịch sử nguồn.

**Giải thích sâu**  R kiểm tra khối trước khi đọc bộ đếm. Thống kê lỗi có thể làm mất một phần lịch sử và dẫn tới reset-after-invalid. Không tự chia lại số khối theo tỷ lệ. Manifest không đọc được là sự cố khác vì thiếu căn cứ xác minh.

### 65. Nếu sửa một byte hoặc xóa khối trên đĩa thì sao?

**Trả lời ngắn**  R băm lại và chỉ giữ phần còn hợp lệ.

**Giải thích sâu**  T20 sửa một byte, còn 2/3 khối. T21 xóa một khối, còn 1/2. Hai bản sao lần lượt cần 6 và 7 khối để hoàn tất 8/8. Đây là các phiên dở, không có bản ghép hoàn chỉnh thay thế.

### 66. Vì sao A chỉ có 30 khối dù lịch luân phiên?

**Trả lời ngắn**  A bị dừng trước và không được bật lại khi hoàn tất.

**Giải thích sâu**  Lịch quyết định thứ tự ưu tiên thử nguồn. Nó không cam kết tỷ lệ 50/50. A chiếm 30/116 ở mốc chờ và 30/128 ở cuối nên tỷ trọng giảm dù số byte không đổi.

### 67. Vì sao có thể quy cả 12 khối cuối cho B?

**Trả lời ngắn**  B tăng từ 86 lên 98, còn A giữ nguyên 30.

**Giải thích sâu**  So ảnh 02 và 03 với sourceBytes. B có 102 760 448 byte ở cuối, tăng 12 MiB. Chỉ bộ đếm tổng không chỉ ra nguồn của từng chỉ số trong toàn bộ phiên.

### 68. 714 yêu cầu lỗi có mâu thuẫn với 128 khối hợp lệ không?

**Trả lời ngắn**  Không. Một khối có thể được yêu cầu nhiều lần.

**Giải thích sâu**  374 lỗi A cộng 340 lỗi B. Nhánh xử lý ngoại lệ gồm cả lỗi kết nối và dữ liệu không đạt. Chỉ phần nhật ký cuối còn lưu nên chưa thể phân loại toàn bộ lỗi. 128 khối hiện có đều vượt kiểm tra băm.

### 69. Chỉ cần bật B trong điều kiện nào?

**Trả lời ngắn**  B phải có mọi chỉ số R còn thiếu và R phải liên lạc được với B.

**Giải thích sâu**  B công bố bản đầy đủ trùng ID. Nếu B chỉ giữ một phần và thiếu một chỉ số R cần, R phải chờ nguồn khác. Cùng tên tệp chưa đủ để thay thế A.

### 70. Cùng hiện 90%, làm sao biết R có đang tự thử hay không?

**Trả lời ngắn**  Nhìn trạng thái, nút điều khiển và nhật ký.

**Giải thích sâu**  Ảnh 01 có WAITING và vòng thử sau khoảng hai giây. Ảnh 02 có PAUSED và nút Tiếp tục. Mở lại B khi R đang PAUSED chưa khởi động lại vòng tải.

### 71. Vì sao có 10 lượt thử lại mà nhận thêm 12 khối?

**Trả lời ngắn**  Một số chỉ số được hỏi lần đầu sau khi mở lại.

**Giải thích sâu**  Bộ đếm từ 704 lên 714. JSON xuất sau lần mở lại kế tiếp giữ tổng 714 nhưng processRetryRequests trở về 0. Bốn chỉ số 116–119 đã từng được hỏi. Tám chỉ số cuối có lần hỏi đầu. Tám lượt đầu cộng mười lượt lặp khớp 12 thành công và 6 lỗi mới. Đây là phép đối chiếu ứng dụng, không phải thống kê TCP retransmission.

### 72. Vì sao kết quả PowerShell còn ý nghĩa khi dùng TCP?

**Trả lời ngắn**  Lệnh băm đọc lại ba tệp trên đĩa độc lập với phiên TCP.

**Giải thích sâu**  TCP phục vụ từng kết nối. R ghép dữ liệu từ nhiều kết nối trước và sau restart. Băm toàn tệp phát hiện kết quả ghép sai ngay cả khi từng kết nối đã kết thúc bình thường.

### 73. Nếu công bố 64 ký tự SHA-256 thì nội dung tệp đã được mã hóa chưa?

**Trả lời ngắn**  Chưa. Đây là giá trị băm để đối chiếu.

**Giải thích sâu**  Hàm băm không có thao tác giải mã để khôi phục tệp. Phiên F6 dùng HTTP trên loopback. Các lượt HTTPS với mẫu 4 MiB cộng 19 byte mới là đối chứng bảo mật đường truyền.

### 74. SHA-256 có xác thực danh tính nguồn không?

**Trả lời ngắn**  Không. Hash trùng chỉ đối chiếu nội dung với ID kỳ vọng.

**Giải thích sâu**  Nếu kẻ khác có thể thay cả tệp và ID tham chiếu thì việc khớp hash không chứng minh nguồn đáng tin. HTTPS kiểm tra chứng thư máy chủ. mTLS yêu cầu cả chứng thư khách hợp lệ.

### 75. Ảnh 05 có đủ chứng minh UDP tìm được nguồn và truyền tệp không?

**Trả lời ngắn**  Ảnh cho thấy HTTP lấy manifest từ hai địa chỉ.

**Giải thích sâu**  Hai URL đã có trong kho. Cần sự kiện discovery hoặc bản thu phù hợp để xác nhận UDP. Nếu dùng UDP để chuyển toàn bộ tệp, ứng dụng phải tự xử lý mất, lặp và thứ tự datagram. Lượt này dùng HTTP trên TCP.

### 76. Nếu đóng Chrome rồi F5 ở cửa sổ khác thì có phải phục hồi sau restart không?

**Trả lời ngắn**  Không. Máy chủ Java có thể vẫn chạy suốt.

**Giải thích sâu**  Trình duyệt gửi lệnh và hiển thị trạng thái. Muốn kiểm tra phục hồi, dừng đúng Output của R rồi mở lại cùng kho. Dòng RECOVERY cho thấy ứng dụng đã kiểm tra lại dữ liệu.

### 77. Đổi cổng rồi dùng chung một kho cho A, B và R có được không?

**Trả lời ngắn**  Cần cả cổng riêng và kho riêng để phân biệt ba vai.

**Giải thích sâu**  Cổng phân biệt dịch vụ mạng. Kho quyết định tệp chia sẻ, đầu ra, danh sách nguồn và trạng thái phục hồi. Dùng chung có thể khiến hai tiến trình đọc ghi cùng phiên và làm sai phép thử.

### 78. Có thể lấy 427,5 KiB/s trên ảnh cuối làm tốc độ LAN không?

**Trả lời ngắn**  Đó là trung bình của phiên có chờ trên loopback.

**Giải thích sâu**  Trên một máy, các tiến trình dùng chung CPU và đĩa. R còn đặt giới hạn 1024 KiB/s và có thời gian nguồn tắt. Không thể suy ra thông lượng Wi-Fi từ phép đo này.

### 79. Nếu chuyển sang ba laptop, nhóm phải thay đổi gì?

**Trả lời ngắn**  Dùng IP mạng thật, kiểm tra từng dịch vụ và bỏ địa chỉ loopback giữa máy.

**Giải thích sâu**  Cho node lắng nghe trên giao diện phù hợp trong mạng được phép. R kiểm tra TCP, danh mục HTTP và UDP riêng. Giữ cùng mẫu, giới hạn, lịch ngắt và lặp nhiều lần. Độ trễ LAN và khả năng chịu mất điện còn chưa được xác minh.

### 80. Tại sao phiên trước có thể đủ băm mà chỉ ghi 127/128 nguồn?

**Trả lời ngắn**  Tệp khối từng được ghi trước khi bộ đếm nguồn kịp lưu.

**Giải thích sâu**  Khi dừng giữa đợt, thống kê cũ bị chậm một khối. Dấu chờ mới nối bộ đếm gốc với chỉ số và nguồn để R đối chiếu trước khi cộng. Không tự gán nguồn cho phiên cũ thiếu bằng chứng. Mất điện và độ bền ghi đĩa vẫn cần thử riêng.
