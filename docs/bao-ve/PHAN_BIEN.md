# Nhóm 6 · 92 câu phản biện

[Kịch bản trình bày](KICH_BAN_V13.md) · [Đối chiếu kết quả LAN](../progress/PROMPT_41_5_GITHUB.md)

### 1. Project có sử dụng Socket không?

**Có DatagramSocket trực tiếp cho UDP và socket TCP qua thư viện HTTP.**

Mã chính không tự tạo ServerSocket cho giao thức tệp, JDK và hệ điều hành quản lý phần dưới.

### 2. Có phải P2P không?

**Có vai trò ngang hàng ở mức chia sẻ dữ liệu.**

Node vừa nhận vừa phục vụ khối, không có tracker trung tâm trong bản này.

### 3. Giống và khác BitTorrent ở đâu?

**Cùng chia dữ liệu thành phần nhỏ và có thể tải từ nhiều nguồn.**

LAN Transfer dùng UDP riêng để dò node và HTTP lấy khối theo ID, không nói giao thức BitTorrent. Hệ thống không triển khai DHT, mạng tracker hay cơ chế trao đổi theo đóng góp của BitTorrent.

### 4. Vì sao không cần tracker và nếu sang LAN thật thì sao?

**R hỏi trực tiếp địa chỉ nguồn hoặc tìm bằng UDP.**

Dùng IP LAN thay 127.0.0.1 giữa các máy. Kiểm tra định tuyến, quyền truy cập TCP và UDP, chính sách mạng và tên hợp lệ trên chứng thư. Có thể nhập URL thủ công nếu broadcast bị chặn.

### 5. Phần nào TCP làm, phần nào ứng dụng làm?

**TCP giữ luồng kết nối, ứng dụng định danh khối và giữ tiến độ.**

HTTP do JDK, manifest/hash/planner/checkpoint do project.

### 6. Vì sao R chạy cổng 19483 nhưng kết nối từ 58744?

**Một cổng để lắng nghe, một cổng tạm để gửi.**

Hệ điều hành chọn cổng tạm khi R mở kết nối ra. Phân biệt chiều bằng SYN đầu tiên và cặp địa chỉ cùng cổng.

### 7. Tránh tải trùng khối thế nào?

**Mỗi chỉ số chỉ được xếp một lần trong một đợt.**

DownloadJob.start dùng compareAndSet để ngăn chạy trùng phiên. Mỗi vòng lập lại danh sách còn thiếu từ mảng done. Thử lại chỉ số từng lỗi là hành vi có chủ đích.

### 8. Nhiều luồng ghi dữ liệu xử lý thế nào?

**Mỗi worker ghi chunk riêng, trạng thái chung dùng monitor.**

atomicWrite dùng file tạm, synchronized bảo vệ done và snapshot, invokeAll chờ batch.

### 9. Vì sao không giữ synchronized trong lúc hỏi manifest?

**Request mạng có thể chờ timeout, giữ khóa sẽ làm status và shutdown chờ theo.**

download kiểm trước, thả khóa để hỏi mạng, rồi khóa lại kiểm job/giới hạn để tránh tạo trùng hoặc vượt bốn phiên.

### 10. Vì sao khóa lâu làm giao diện chậm?

**Thao tác khác cần cùng khóa phải đợi.**

Nếu giữ khóa lúc nguồn chậm, yêu cầu xem trạng thái bị chặn theo. Đọc mạng ngoài khóa rồi kiểm lại điều kiện khi vào lại vùng đồng bộ.

### 11. 10 JVM có tương đương 10 máy thật không?

**Không. Đó là mười tiến trình dùng chung một máy Windows.**

Mỗi tiến trình có cổng, heap, kho và nhật ký riêng. Chúng chia sẻ CPU, đĩa và ngăn xếp mạng. Luồng ảo giúp xử lý việc chờ nhưng không làm tăng băng thông hay xóa giới hạn RAM.

### 12. Tại sao chọn TCP để truyền tệp?

**Cần luồng byte có thứ tự và xử lý truyền lại trong kết nối.**

Wire.Client.get tận dụng HTTP/TCP, ứng dụng vẫn kiểm hash và lưu tiến độ.

### 13. Tại sao UDP để tìm node?

**Thông điệp tìm ngắn có thể gửi broadcast và thử lại.**

PeerDiscovery.find gửi nhiều địa chỉ/cổng và thu phản hồi trong thời hạn.

### 14. Tại sao không dùng UDP cho toàn hệ thống?

**Truyền tệp cần bổ sung cơ chế tin cậy nếu dùng UDP.**

Phải tự xử lý thứ tự, ACK, truyền lại và tắc nghẽn, tăng phạm vi đề tài.

### 15. Có tự lập trình TCP handshake không?

**Handshake do hệ điều hành thực hiện.**

Client HTTP kích hoạt kết nối khi cần, SYN/ACK không phải lệnh Java tự gửi.

### 16. Chunk 1 MiB là một gói TCP không?

**Đó là đơn vị dữ liệu ứng dụng.**

Một chunk có thể qua nhiều segment và gói IP, JDK trả luồng byte.

### 17. UDP broadcast bị chặn thì sao?

**Nhập URL nguồn thủ công.**

Không tìm thấy qua UDP không chứng minh peer HTTP bị tắt.

### 18. Bốn trả lời UDP có nghĩa bốn máy không?

**Không, ở đây có hai định danh.**

Nhận nhiều bản tin của cùng node thì hợp nhất kết quả. Mã đối chiếu ghép phản hồi với lượt tìm, không xác thực máy gửi.

### 19. HTTP có phải TCP không?

**HTTP thuộc ứng dụng, TCP thuộc vận chuyển.**

Project đặt request/response HTTP trên TCP, HTTPS thêm TLS.

### 20. HTTPS hoạt động thế nào?

**TLS bảo vệ HTTP bằng xác thực và mã hóa phiên.**

Client kiểm chứng thư/tên, hai bên dẫn xuất khóa và bảo vệ dữ liệu.

### 21. Vì sao dùng HttpServer thay ServerSocket?

**Tận dụng parser, request/response và TLS có sẵn.**

Nhóm tập trung phân tán và phục hồi, tự viết framing là hướng khác cần nhiều kiểm thử.

### 22. ServerHello có chứng minh mTLS thành công?

**Chưa đủ, xác thực có thể thất bại sau đó.**

Đối chiếu kết quả phía client. Ngắt kết nối trước mã HTTP không đồng nghĩa với 403. Không đọc mã HTTP từ lưu lượng chưa giải mã.

### 23. Không thấy GET thì có truyền được không?

**Có, TLS che nội dung HTTP.**

So HTTP rõ với HTTPS trên cùng nội dung, sau đó đối chiếu trạng thái và hash cuối ở ứng dụng. Đếm GET hiển thị không đo số yêu cầu thật trong TLS.

### 24. Chứng minh ứng dụng dùng TCP và UDP thế nào?

**Đối chiếu code với capture và hành động demo.**

Wire/HttpServer dùng TCP, DatagramSocket dùng UDP, log ứng dụng không thay capture handshake.

### 25. Log có đủ để chứng minh SYN/ACK không?

**Log chỉ có hành động ứng dụng.**

Cần packet capture để quan sát stack TCP, log giới hạn có thể mất sự kiện cũ.

### 26. Làm sao biết TLS 1.3?

**Xem Supported Versions của ServerHello.**

Giá trị 0x0304 là phiên bản được chọn. Trường tương thích 0x0303 có thể khiến người đọc nhầm nếu bỏ qua phần mở rộng.

### 27. Vì sao không cộng 90 HTTP vào 1.365 frame?

**HTTP đã nằm trong các frame TCP.**

Một frame có nhiều lớp giao thức. Bộ lọc giao thức có thể chọn trùng cùng frame. Đếm theo bản thu và số frame trước khi cộng.

### 28. Vì sao năm nguồn và năm máy nhận có 25 kết nối?

**Có 25 cặp khả dĩ và đỉnh đo thực tế là 25 kết nối TCP phía nguồn.**

T08 lấy mẫu ESTABLISHED trên các cổng nguồn khi cả năm R cùng chạy. Mỗi R lấy khối từ cả năm nguồn. Một cặp có thể mở nhiều kết nối hoặc tái sử dụng, nên không luôn có đúng 25 socket. Đối chiếu các khoảng yêu cầu chồng nhau để giải thích truyền đồng thời.

### 29. Đóng góp được phân chia thế nào và ai quyết định?

**Trưởng nhóm phân công bốn phần trách nhiệm, mỗi phần 25%.**

Toàn điều phối, kiến trúc, HTTP, Web và tích hợp. Huy phụ trách tìm nguồn, TCP, manifest và Wireshark. Tú phụ trách khối, đa luồng, lịch tải và hash. Vũ phụ trách phục hồi, bảo mật và kiểm thử. Tỷ lệ giao việc không chứng minh khối lượng thực hiện hoặc lịch sử commit.

### 30. Vì sao chọn 1 MiB?

**Là tham số ban đầu cân bằng metadata và độ hạt phục hồi.**

Chưa có benchmark chứng minh tối ưu, thay đổi cần xét tương thích manifest.

### 31. Biết hai nguồn có cùng tệp bằng cách nào?

**Gộp theo SHA-256 toàn nội dung.**

Không dựa vào tên, khối nhận vẫn đối chiếu manifest đã chọn.

### 32. Vì sao nhiều nguồn chưa chắc nhanh hơn?

**Cùng một R vẫn chịu giới hạn tốc độ tổng.**

T01 một nguồn mất 1,472 giây, T04 năm nguồn mất 1,510 giây. Mỗi R giới hạn 8 MiB/s. Tệp ngắn chịu chi phí kết nối, kiểm tra hash và đọc trạng thái. Không suy rộng từ một lượt mỗi cấu hình.

### 33. Rarest-first hoạt động thế nào?

**Ưu tiên khối có ít bản sao đã biết.**

order dùng snapshot availability, nguồn chưa biết được thử theo fallback, không biết toàn mạng.

### 34. Availability có thay hash không?

**Chỉ gợi ý nguồn có khối.**

Bitmap có thể lỗi hoặc lỗi thời, fetch vẫn hash mọi khối.

### 35. Giới hạn băng thông áp dụng ở đâu?

**Các lượt nhận khối cùng một node dùng chung hạn mức.**

Ví dụ F6 đặt 512 KiB/s cho R, không cấp riêng 512 KiB/s cho từng nguồn. Giá trị 0 tắt giới hạn này. Không dùng nó làm tốc độ tải lên hay tốc độ toàn card mạng.

### 36. Rarest-first giảm retry trong điều kiện nào?

**Khi P chỉ giữ 0–3 còn A giữ đủ 0–7, RF tránh yêu cầu khối không có tại P.**

Ở ba lượt mỗi lịch, RF hỏi 4–7 trước và thử lại 0 lần. RR hỏi P về 5 và 7, tổng 6 lần thử lại. Chênh lệch trung bình chỉ khoảng 18 ms. Khi dừng A ở mốc 4, cả hai lịch đều có 6 lần thử lại.

### 37. TCP đã đáng tin cậy thì cần checkpoint làm gì?

**TCP bảo đảm luồng byte trong kết nối đang hoạt động.**

Khi JVM bị dừng, kết nối cũ kết thúc. Ứng dụng phải đọc manifest và băm lại các khối trên đĩa. TCP mới không tự nhớ chỉ số khối đã nhận ở phiên trước.

### 38. Mất toàn bộ nguồn thì sao?

**Giữ khối đúng và chuyển WAITING khi không tiến triển.**

Lặp lại sau 2 giây, thời gian tổng còn phụ thuộc request timeout.

### 39. Máy nhận tắt đột ngột thì sao?

**Mở lại kiểm chunk đã lưu và chờ Tiếp tục.**

Chunk đang nhận chưa ghi xong có thể phải tải lại, chưa cam kết fsync chống mất điện.

### 40. Số retry mới nghĩa là gì?

**Yêu cầu lại cùng chỉ số, có bitmap đã thử được lưu qua checkpoint.**

Không phải TCP retransmission, lần lặp sau resume/restart cũng được tính nếu lịch sử đã thử được lưu. Phạm vi legacy hoặc checkpoint thiếu được ghi rõ.

### 41. Số chuyển nguồn mới nghĩa là gì?

**Thử ứng viên tiếp theo sau lỗi cùng khối.**

Không đếm việc hai worker bình thường nhận từ hai nguồn khác nhau.

### 42. R tải gì sau khi khởi động lại?

**Chỉ năm chỉ số còn thiếu trong F.**

R đã xác minh 0 đến 5 và 8. Phần bù trong tập từ 0 đến 11 là 6, 7, 9, 10, 11. Thứ tự yêu cầu có thể khác thứ tự ghép.

### 43. TCP tin cậy vì sao còn SHA-256?

**Cần kiểm đúng nội dung theo manifest và dữ liệu lưu trên đĩa.**

Hash phát hiện byte sai từ nguồn, khối lưu bị hỏng và sai ghép, vượt phạm vi một TCP connection.

### 44. Nguồn gửi sai dữ liệu thì sao?

**Loại khối và thử nguồn khác.**

Không đặt done trước khi size và hash đúng, lỗi được ghi.

### 45. Manifest không đáng tin thì sao?

**Hash không tự chứng minh nguồn đáng tin.**

Kẻ thay metadata và dữ liệu có thể giữ chúng nhất quán, cần trust/TLS và chính sách nhận nguồn.

### 46. mTLS khác TLS thường ở đâu?

**Server còn yêu cầu chứng thư client.**

NeedClientAuth bật ở HttpsServer, client cần khóa/chứng thư được server tin.

### 47. SHA-256 mã hóa dữ liệu không?

**SHA-256 là hàm băm một chiều.**

Hash không che nội dung truyền, TLS xử lý bảo vệ đường truyền.

### 48. Token quản trị bảo vệ gì?

**Giới hạn thao tác điều khiển từ trang localhost.**

Cùng với remote loopback và Host guard, token không xác thực peer trên LAN.

### 49. Cipher Suite có cho biết chứng thư client không?

**Không, cần kiểm tra riêng yêu cầu xác thực.**

Bộ mã của TLS 1.3 mô tả thuật toán bảo vệ bản ghi và hàm băm phục vụ dẫn xuất khóa. Hai luồng chọn cùng bộ mã vẫn có thể khác kết quả xác thực.

### 50. Nguồn hiện RESPONDED có chắc còn online không?

**Đó là kết quả yêu cầu gần nhất.**

Chưa có heartbeat liên tục, tên trạng thái phải đọc đúng phạm vi.

### 51. Xóa chunk tạm có mất khả năng chia sẻ không?

**Job hoàn tất đọc từ tệp cuối.**

cleanup chỉ thực hiện sau khi kiểm hash tệp hoàn tất.

### 52. R có lưu nguồn gốc mỗi khối qua restart không?

**R lưu số đóng góp theo nguồn và dấu chờ khi công bố khối, không lưu bảng nguồn bền vững cho mọi chỉ số.**

restorePending kiểm tra dấu chờ của khối đang ghi. Sau khi hoàn tất, các khối phục hồi có thể có màu riêng. Không thể suy ra từng nguồn từ số tổng.

### 53. 352 và 411 là hai số đếm gì?

**Số điều kiện kiểm tra của hai đợt hồi quy.**

352 thuộc đợt cũ. Báo cáo 40.1 ghi 411/411 sau khi thêm chọn tệp. Không cộng hai đợt hoặc quy đổi thành số lần thử LAN.

### 54. Vì sao tám khối nhưng có chín lượt đóng góp?

**Một khối từng hợp lệ đã bị hỏng hoặc mất rồi được tải lại.**

T20 và T21 xác nhận tám khối hợp lệ cuối cùng. Bộ đếm nguồn phản ánh lịch sử nhận, còn tiến độ đếm chỉ số hiện có. Không trừ tùy ý một lượt khỏi bất kỳ nguồn nào.

### 55. Tệp 4.194.323 byte có bao nhiêu khối?

**Năm khối, cuối cùng dài 19 byte.**

Lấy kích thước trừ bốn lần 1.048.576. Kiểm đúng số byte còn lại để tránh coi khối ngắn hợp lệ là lỗi.

### 56. Hạn chế lớn nhất của phép đo là gì?

**T08 chạy trên một laptop. Phiên V1 hai máy chỉ kiểm tra chức năng.**

T08 đạt 24,057 MiB/s tổng cho năm R. Mỗi R chỉ đạt 4,811–5,133 MiB/s. Cần lặp trên máy riêng với cùng tệp và lịch sự cố trước khi kết luận về Wi-Fi, Ethernet hoặc ảnh hưởng của mất gói.

### 57. Đĩa đầy khi lưu chunk thì sao?

**Phiên có thể sang ERROR và giữ chunk trước đó.**

Không đánh done cho write thất bại, giải phóng dung lượng rồi resume.

### 58. Mất điện có bảo đảm không mất chunk không?

**Chunk được kiểm tra lại khi mở, chưa có cam kết fsync.**

Atomic rename tránh công bố nửa file nhưng độ bền còn phụ thuộc hệ thống tệp/phần cứng.

### 59. Checkpoint thống kê có chính xác tuyệt đối khi máy mất điện không?

**Chunk được kiểm hash lại, còn thống kê có thể thiếu phần sau checkpoint gần nhất.**

Ghi chunk và checkpoint thống kê là hai thao tác, chưa có transaction/fsync chung. Nếu tổng byte lưu nhỏ hơn byte khối khôi phục, historyCoverage ghi checkpoint-gap. Không tự cộng bù nguồn chưa ghi nhận.

### 60. Vì sao F có 17 GET nhưng 12 khối?

**GET chỉ ghi nhận lần yêu cầu.**

Nguồn lỗi khiến một chỉ số có thể được hỏi nhiều lần. Chỉ đếm khối hoàn tất sau khi xác minh và ghi thành công. Không suy số retry từ hiệu hai số.

### 61. Một laptop đủ để kiểm tra phần nào?

**Ba JVM có thể thực hiện ba vai trò.**

Loopback cho phép dừng riêng từng tiến trình. Phiên V1 mới kiểm tra đường truyền giữa hai máy khác nhau.

### 62. Có thực sự truyền qua mạng không?

**Có, các tiến trình dùng socket và giao thức mạng của hệ điều hành.**

Trên 127.0.0.1, dữ liệu chỉ đi trong máy. Phiên V1 dùng hai máy Windows đã kiểm tra đường truyền qua LAN riêng.

### 63. R có lưu từng khối trước khi cả đợt hoàn tất?

**Có, từng khối hợp lệ được lưu và cập nhật thống kê.**

Đợt song song tối đa bốn tác vụ. Cần phân biệt thời điểm ghi từng khối với thời điểm chờ cả đợt trong DownloadJob.

### 64. Checkpoint nằm ở đâu?

**Trong data-netbeans-R/transfers/<ID> của cấu hình R.**

manifest.txt mô tả tệp, peers.txt lưu nguồn, statistics.properties lưu bộ đếm. Tệp .chunk chứa dữ liệu. Thống kê hỏng không tự làm mất mọi khối hợp lệ.

### 65. Nếu sửa một byte trong khối thì sao?

**R kiểm tra lại độ dài và SHA-256.**

DownloadJob.validateSaved loại khối không khớp khỏi tập hợp lệ để tìm lại từ nguồn. Không sửa kho demo chính thức khi tập.

### 66. Vì sao A đỏ mà R vẫn hoàn thành?

**Đỏ biểu thị yêu cầu gần nhất lỗi. B vẫn cấp được phần thiếu.**

A đã cấp 14 khối, B cấp 114. Round-robin đổi thứ tự ưu tiên, không cam kết chia đều khi một nguồn ngừng.

### 67. Vì sao chỉ cần thêm 76 khối từ B?

**128 trừ 52 còn 76 khối.**

Từ 38 lên 114 là tăng 76. Sau khi mở lại, processBytes của B là 79 691 776 byte còn A là 0.

### 68. Vì sao có tới 218 yêu cầu lỗi?

**Một khối có thể được hỏi nhiều lần.**

A có 134 lỗi, B có 84. failedRequests đếm yêu cầu lỗi. retryRequests đếm yêu cầu lại khối từng thử. failoverAttempts đếm lượt thử nguồn kế sau lỗi cùng khối, kể cả khi lượt thử đó thất bại. Phiên này có 218 lỗi, 218 yêu cầu lại và 134 lượt thử nguồn kế.

### 69. Vì sao phục hồi đúng 52 khối?

**R tìm được và kiểm tra lại 52 khối hợp lệ trong phiên này.**

14 khối của A và 38 của B được ghi nhận trước khi tải tiếp. 52/128 bằng 40,625%, giao diện bỏ phần lẻ. Mốc phụ thuộc lúc dừng.

### 70. WAITING khác RECOVERY và PAUSED thế nào?

**WAITING tự thử lại. Phiên dở mở lại chờ người dùng bấm Tiếp tục.**

RECOVERY là nhãn khi có bằng chứng kiểm tra lại từ đĩa. Tạm dừng thủ công cũng là PAUSED nhưng không nhất thiết là phục hồi.

### 71. Retry khác failover thế nào?

**Retry hỏi lại chỉ số đã thử. Failover thử nguồn kế sau lỗi của cùng khối.**

Một yêu cầu có thể thuộc cả hai nhóm. Cả phiên có 218 và 134, tiến trình sau restart thêm 42 và 38. Không cộng chúng để suy ra số khối.

### 72. Hiệu ứng đường truyền dựa trên gì?

**Trang so processBytes của từng nguồn giữa hai mẫu DOWNLOADING.**

Khi byte tăng và trạng thái phù hợp, sơ đồ chuyển động ngắn. Đây là tiến độ ứng dụng, không đếm gói TCP hay chứng minh nguồn khác đã tắt.

### 73. SHA-256 có phải mã hóa không?

**Không. Đây là hàm băm để đối chiếu nội dung.**

Không thể giải mã chuỗi băm để lấy lại tệp. R kiểm từng khối và tệp ghép. Mã khớp chưa tự xác thực người gửi.

### 74. TLS và mTLS khác nhau thế nào?

**Ở chế độ TLS của nhóm, client kiểm chứng máy chủ. mTLS yêu cầu thêm chứng thư client.**

TlsSettings cấu hình kho tin cậy. Không suy ra mTLS chỉ từ ServerHello. Phiên F6 chính dùng HTTP.

### 75. Ảnh danh mục có chứng minh UDP thành công không?

**Không. Có thể đã lưu nguồn hoặc nhập thủ công.**

Cần đối chiếu nhật ký UDP hoặc capture riêng. Ảnh giao diện chứng minh R thấy hai địa chỉ cho một ID.

### 76. Tại sao có nhiều phiên và tổng 256 MiB?

**R giữ các phiên theo ID nội dung trong cùng kho.**

Hai phiên 128 MiB cộng thành 256 MiB. Trước đó 128 cộng 52 là 180. Chọn đúng ID eddd6e95… để đọc số liệu riêng.

### 77. Có thể dùng chung thư mục cho ba JVM không?

**Phải tách kho để tránh lẫn dữ liệu và trạng thái.**

Cổng khác nhau chỉ tách đầu cuối mạng. Mỗi cấu hình dùng thư mục riêng, khi mở lại R phải dùng đúng kho cũ.

### 78. Biểu đồ tốc độ được tính thế nào?

**Giao diện lưu mẫu trung bình phiên trong khoảng 60 giây.**

DownloadJob.json dùng byte của lượt chạy chia cho thời gian của lượt đó khi đang chạy. Khi dừng trả về 0. Đây không phải tốc độ tức thời của đường truyền.

### 79. Cần thay đổi gì khi chuyển sang ba máy?

**Dùng IP LAN phù hợp và cổng truy cập được thay cho địa chỉ loopback.**

Mở giao diện quản trị trên localhost từng máy. Kiểm tra đường truyền và chính sách mạng. Không dùng kết quả một máy để suy ra hiệu năng Wi-Fi.

### 80. Vì sao từng có 127/128 khối ghi nguồn mà tệp đúng?

**Thống kê và tính toàn vẹn là hai phép kiểm tra khác nhau.**

Khoảng gián đoạn giữa ghi khối và cập nhật thống kê có thể làm thiếu ghi nhận. Dấu chờ giúp khôi phục khi đủ bằng chứng. Không tự gán nguồn cho khối chưa rõ.

### 81. Vì sao dùng UDP để tìm nguồn?

**Một thông điệp có thể hỏi nhiều nút mà không cần mở kết nối trước.**

R phát LANFILE-DISCOVER/1, đối chiếu nonce của LANFILE-NODE/1 rồi gộp theo ID. UDP có thể mất gói. Thử nhập địa chỉ nguồn nếu mạng chặn quảng bá.

### 82. Vì sao dùng TCP để truyền tệp?

**HTTP của dự án cần một luồng byte tin cậy và đúng thứ tự.**

TCP xử lý truyền lại trong kết nối. Một khối ứng dụng có thể đi qua nhiều đoạn TCP. Khi kết nối đứt, ứng dụng vẫn phải yêu cầu lại phần thiếu.

### 83. Phân biệt HTTP, HTTPS, TLS và mTLS?

**HTTP quy định yêu cầu và phản hồi. HTTPS bảo vệ HTTP bằng TLS.**

TLS thường xác thực máy chủ. Với mTLS, máy chủ cũng kiểm tra chứng thư máy khách. Phải đối chiếu cả ca thiếu chứng thư và ca hợp lệ, ngoài ServerHello.

### 84. Hai nguồn cùng máy có phải đa nguồn?

**Có ở mức tiến trình và địa chỉ dịch vụ.**

A và B phục vụ khối qua hai cổng. Thống kê 14 và 114 khối cho thấy cả hai thực sự cấp dữ liệu. Máy chủ vật lý vẫn là điểm phụ thuộc chung.

### 85. Vì sao hai máy có ba nút?

**Mỗi nút là một tiến trình, mỗi máy có thể chạy nhiều tiến trình.**

Máy [IP máy gửi] chạy A và B ở 8081 và 8082. Máy [IP máy nhận] chạy R ở 8083. Sơ đồ có hai máy Windows.

### 86. Vì sao Receiver hiển thị 127.0.0.1?

**Trình duyệt trên R mở trang quản trị cục bộ.**

127.0.0.1 luôn trở về chính máy đang dùng. Xem địa chỉ nguồn trong yêu cầu lấy khối để biết kết nối LAN đi tới đâu.

### 87. Vì sao A báo lỗi nhưng phiên vẫn hoàn thành?

**B có đủ những khối còn thiếu và R tiếp tục hỏi B.**

Lỗi cho biết kết quả yêu cầu, không chứng minh máy đã tắt. Khi B cũng dừng, R phải chờ. Chỉ hoàn tất sau khi ghép và xác minh.

### 88. Vì sao chỉ tải bổ sung 76 khối?

**R đọc và xác minh được 52 khối trên đĩa, còn 128 − 52 = 76.**

52 khối cũ gồm 14 của A và 38 của B. B cung cấp thêm 76 nên tổng B là 114. Không cộng 52 lần nữa vào tổng đóng góp.

### 89. Vì sao Retry và Failover cao?

**Nhiều yêu cầu có thể thất bại trong cùng một lần dừng nguồn.**

Bộ đếm tích lũy LAN là 186 và 118, riêng tiến trình cuối là 42 và 38. Không suy ra số lần rút dây hay số gói TCP truyền lại.

### 90. Có truyền được video, âm thanh và tài liệu?

**Hệ thống truyền byte, không cần giải mã nội dung.**

V2 có thử MP4 trên một máy. V1 có xác nhận thủ công mở nghe bản ghi ở máy nhận. Kiểm tra chọn PDF khác với xác minh mở mọi định dạng.

### 91. Loopback khác LAN như thế nào?

**Loopback giữ lưu lượng trong máy. LAN đi giữa thiết bị qua mạng nội bộ.**

10 JVM gồm 5 nguồn và 5 tiến trình nhận trên một máy. F6 và V1 có lịch ngắt khác nhau, không xếp hạng tốc độ từ 310,1 và 382,7 giây.

### 92. Hai nguồn chung máy có hạn chế gì?

**Cùng phụ thuộc nguồn điện, đĩa và giao diện mạng.**

Dừng A riêng vẫn cho phép B trả lời. Mất cả máy có thể làm cả hai ngừng phục vụ. Muốn kiểm tra độc lập phần cứng cần đặt A, B, R trên ba máy.
