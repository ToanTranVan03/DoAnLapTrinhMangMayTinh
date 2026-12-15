# Lời thuyết trình chi tiết cho 22 slide V3

Tài liệu luyện tập, đối chiếu đúng 22 slide PowerPoint V3 hiện hành ngày 15/12/2026. Đã đọc toàn bộ text và speaker notes trong PPTX, kịch bản cũ, README và mã nguồn.

Hai phương án **đề xuất**: 10 phút = 8 phút lời nói + 2 phút demo; 15 phút = 12 phút lời nói + 3 phút demo. Không phải thời lượng chính thức do giảng viên xác nhận. Thời gian dưới đây là ngân sách tập nói, cần bấm giờ và diễn đạt lại tự nhiên; không đọc cả hai bản liên tiếp.

Bản 10 phút dùng đoạn ngắn. Bản 15 phút dùng đoạn đầy đủ thay thế đoạn ngắn. Các câu hỏi và giải thích mở rộng là phần ôn tập, không đọc hết trong thời gian trình bày.

## Bảng thời gian

| Slide | Tên | Lời nói bản 10 phút | Lời nói bản 15 phút |
|---:|---|---:|---:|
| 1 | Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối | 22 giây | 31 giây |
| 2 | Đề tài và thành viên | 21 giây | 30 giây |
| 3 | Lý do chọn đề tài | 21 giây | 32 giây |
| 4 | Bài toán và phạm vi | 22 giây | 32 giây |
| 5 | Chức năng và giao diện | 23 giây | 31 giây |
| 6 | Kiến trúc node ngang hàng | 18 giây | 30 giây |
| 7 | Công nghệ và mô hình TCP IP | 21 giây | 28 giây |
| 8 | TCP và bắt tay kết nối | 23 giây | 37 giây |
| 9 | HTTP trên TCP | 25 giây | 33 giây |
| 10 | UDP discovery | 20 giây | 36 giây |
| 11 | HTTP API và dữ liệu | 22 giây | 30 giây |
| 12 | HTTPS TLS và mTLS | 21 giây | 35 giây |
| 13 | Manifest chunk và SHA-256 | 20 giây | 34 giây |
| 14 | Thuật toán tải đa nguồn | 23 giây | 38 giây |
| 15 | Luồng dữ liệu | 23 giây | 31 giây |
| 16 | Mất kết nối và phục hồi | 22 giây | 38 giây |
| 17 | Demo và quan sát mạng | 22 giây | 34 giây |
| 18 | Kiểm thử hiện tại | 20 giây | 34 giây |
| 19 | Thực nghiệm loopback và giới hạn | 24 giây | 32 giây |
| 20 | Phân công và timeline đề xuất | 20 giây | 29 giây |
| 21 | Hạn chế và hướng cuối kỳ | 23 giây | 32 giây |
| 22 | Thảo luận | 24 giây | 33 giây |

Cộng lời nói: **480 giây / 720 giây**. Dừng tại slide 17 để demo thêm **120 giây / 180 giây**. Tổng lần lượt **600 / 900 giây**, chưa tính hỏi đáp ngoài chương trình.

## Slide 1. Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối

**Mục tiêu:** Giới thiệu đúng bài toán và phạm vi.

**Thời lượng lời nói:** 22 giây ở bản 10 phút; 31 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Kính thưa thầy cô, nhóm em trình bày hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối. Trọng tâm là cơ chế mạng, kiểm tra dữ liệu và giữ tiến độ khi nguồn gián đoạn.

**Lời thoại bản 15 phút**

> Trong đồ án này, một máy nhận có thể lấy các phần của cùng tệp từ nhiều nguồn. Nhóm không chỉ xây dựng màn hình tải tệp mà còn tìm hiểu cách UDP giúp phát hiện node, HTTP trên TCP truyền dữ liệu, và lớp ứng dụng lưu tiến độ. Phần demo đã kiểm chứng trên một máy với các tiến trình độc lập; nhóm chưa coi đó là nghiệm thu LAN nhiều máy. Sau đây nhóm sẽ đi từ kiến trúc, giao thức đến quá trình tải và phục hồi.

**Cần chỉ trên màn hình:** Tên đề tài; nhấn cụm đa nguồn và phục hồi.

**Thuật ngữ cần hiểu:** node, LAN, phân tán.

**Liên hệ code:** [Main.java.main](../src/main/java/vn/doan/laptrinhmang/Main.java#L7). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang đề tài và thành viên.”

**Giảng viên có thể hỏi:** Phân tán ở điểm nào?

**Gợi ý trả lời:** Các nguồn là node độc lập; máy nhận lập lịch và xác minh khối. Không có tracker trung tâm; phân tán không có nghĩa đã kiểm chứng trên nhiều máy vật lý.

## Slide 2. Đề tài và thành viên

**Mục tiêu:** Giới thiệu bốn người và vai trò node.

**Thời lượng lời nói:** 21 giây ở bản 10 phút; 30 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Nhóm gồm Trần Văn Toàn, Dương Gia Huy, Nguyễn Chí Tú và Nguyễn Dương Trường Vũ. Mỗi node trong hệ thống có thể vừa nhận vừa cung cấp dữ liệu. Phân chia thuyết trình hôm nay là phương án tập báo cáo của nhóm.

**Lời thoại bản 15 phút**

> Bốn thành viên cùng cần nắm phần mạng, dù mỗi người trình bày sâu một phần. Vai trò nguồn và máy nhận là vai trò trong một lần truyền, không phải hai phần mềm khác nhau. Ví dụ lúc đầu R nhận từ A và B; khi có các khối hợp lệ, R có thể cung cấp lại cho node khác. Phân công trong tài liệu là đề xuất tổ chức trình bày, không tự nhận đó là lịch sử đóng góp đã được xác nhận.

**Cần chỉ trên màn hình:** Tên đủ bốn thành viên và dòng node vừa nhận vừa cung cấp.

**Thuật ngữ cần hiểu:** peer, source, receiver.

**Liên hệ code:** [LanNode.java.advertised](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L314). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang lý do chọn đề tài.”

**Giảng viên có thể hỏi:** R chưa tải xong có chia sẻ được không?

**Gợi ý trả lời:** Có, những khối đã xác minh có thể được quảng bá và phục vụ. Node khác vẫn phải kiểm hash; R không được công bố các khối chưa có.

## Slide 3. Lý do chọn đề tài

**Mục tiêu:** Nêu nhu cầu mà không hứa tốc độ tuyệt đối.

**Thời lượng lời nói:** 21 giây ở bản 10 phút; 32 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Trong LAN, cùng một tệp có thể tồn tại ở nhiều máy. Nếu chỉ phụ thuộc một máy nguồn thì khi máy đó dừng, phiên tải có thể gián đoạn. Nhóm muốn tận dụng nhiều bản sao và giữ phần dữ liệu đã tải đúng.

**Lời thoại bản 15 phút**

> Ví dụ nhóm cùng phân phối bộ tài liệu lớn, hai thành viên đã có cùng nội dung. Máy nhận không cần chọn cố định một nguồn cho toàn bộ tệp mà có thể lấy các khối ở nhiều nguồn. Khi nguồn A dừng, dữ liệu tốt đã lưu không bị bỏ đi. Tuy nhiên, nhóm không khẳng định đa nguồn luôn nhanh hơn: tốc độ còn bị giới hạn bởi ổ đĩa, mạng, máy nhận và lịch tải. Đó là lý do cần đo và ghi rõ điều kiện thử nghiệm.

**Cần chỉ trên màn hình:** Ba lý do; không dùng từ luôn nhanh hơn.

**Thuật ngữ cần hiểu:** bản sao nội dung, availability, bottleneck.

**Liên hệ code:** [DownloadJob.java.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L235). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang bài toán và phạm vi.”

**Giảng viên có thể hỏi:** Đa nguồn có chắc nhanh gấp đôi không?

**Gợi ý trả lời:** Không. Băng thông nhận, CPU, ổ đĩa hoặc các nguồn chung đường mạng có thể là nút thắt; phải so sánh nhiều lượt trong cùng điều kiện.

## Slide 4. Bài toán và phạm vi

**Mục tiêu:** Giới hạn sản phẩm đang báo cáo.

**Thời lượng lời nói:** 22 giây ở bản 10 phút; 32 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Phạm vi hiện tại là Java 21 trở lên, khám phá IPv4 và giao diện quản trị tại localhost. Sản phẩm hướng đến tải đa nguồn, kiểm tra toàn vẹn và phục hồi. Các phép chạy đã có là loopback; LAN ba máy cần nghiệm thu riêng.

**Lời thoại bản 15 phút**

> Nhóm tách rõ phần đã có mã với phần đã kiểm chứng triển khai. HTTP, UDP và TLS đã có kiểm thử dùng socket thật trên cùng máy. Những kiểm tra đó giúp phát hiện lỗi logic nhưng chưa tái hiện firewall, Wi-Fi isolation hoặc mất mạng của ba máy vật lý. Giao diện quản trị chỉ mở trên máy đang chạy node; peer endpoint phục vụ dữ liệu mới là phần truy cập từ LAN. Như vậy, localhost không có nghĩa toàn bộ hệ thống chỉ thiết kế cho một máy.

**Cần chỉ trên màn hình:** Java 21+, IPv4 và localhost.

**Thuật ngữ cần hiểu:** loopback, bind, peer endpoint.

**Liên hệ code:** [LanNode.java.handle](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L173). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang chức năng và giao diện.”

**Giảng viên có thể hỏi:** Vì sao máy khác không mở được trang quản trị?

**Gợi ý trả lời:** Đây là ranh giới quản trị chủ động: kiểm loopback và Host. Máy khác dùng peer API để trao đổi dữ liệu, không dùng bảng điều khiển từ xa.

## Slide 5. Chức năng và giao diện

**Mục tiêu:** Cho người xem nhận diện luồng thao tác.

**Thời lượng lời nói:** 23 giây ở bản 10 phút; 31 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Đây là giao diện thật của ứng dụng. Người dùng công bố tệp ở nguồn, tìm node và danh mục tại máy nhận, sau đó tải. Dashboard cho biết hoạt động mạng; bảng nguồn và lưới chunk giúp quan sát quá trình thay vì chỉ xem phần trăm.

**Lời thoại bản 15 phút**

> Ảnh trên slide là node R trước khi cấu hình nguồn nên các số ban đầu bằng không. Khi demo, nhóm sẽ chỉ riêng vùng phiên tải: hai nguồn phải có số byte hợp lệ lớn hơn không mới chứng minh đã cấp dữ liệu thật. Màu khối hỗ trợ quan sát, nhưng vẫn cần đọc chú giải và trạng thái chữ. Các thông tin nguồn là kết quả yêu cầu gần nhất, không phải heartbeat liên tục; tốc độ cũng là trung bình phiên, không phải đồ thị tức thời.

**Cần chỉ trên màn hình:** Ảnh thật; dashboard, danh mục, thẻ tải.

**Thuật ngữ cần hiểu:** dashboard, chunk bin, source contribution.

**Liên hệ code:** [DownloadJob.java.json](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L366). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang kiến trúc node ngang hàng.”

**Giảng viên có thể hỏi:** Thấy hai nguồn trong cấu hình đã đủ chứng minh đa nguồn chưa?

**Gợi ý trả lời:** Chưa. Phải xem cả hai hàng có byte hoặc khối hợp lệ đã nhận; sau cùng kiểm tra tệp đầu ra.

## Slide 6. Kiến trúc node ngang hàng

**Mục tiêu:** Giải thích cấu trúc ngang hàng bằng đường đi dữ liệu.

**Thời lượng lời nói:** 18 giây ở bản 10 phút; 30 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> A và B cung cấp cùng nội dung, nhận diện bằng SHA-256. R lập lịch lấy khối, kiểm tra và lưu. Khi có khối hợp lệ, R cũng có thể làm nguồn; hệ thống không cần tracker trung tâm.

**Lời thoại bản 15 phút**

> Trong sơ đồ, mũi tên A tới R và B tới R là đường truyền dữ liệu của ứng dụng qua HTTP hoặc HTTPS. Trước đó, UDP có thể giúp R biết địa chỉ node. R hỏi manifest để biết kích thước và hash, rồi chọn từng khối còn thiếu. Một node chỉ quảng bá những nội dung đang được phép chia sẻ. Cấu trúc này là ngang hàng trong phạm vi thiết kế; hiện chưa có cơ chế tìm peer xuyên NAT hay mạng Internet công cộng.

**Cần chỉ trên màn hình:** Hai mũi tên nguồn tới R; vai trò R có thể thay đổi.

**Thuật ngữ cần hiểu:** P2P, tracker, manifest.

**Liên hệ code:** [LanNode.java.advertised](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L314). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang công nghệ và mô hình TCP IP.”

**Giảng viên có thể hỏi:** Khác hệ thống tải client-server đơn nguồn thế nào?

**Gợi ý trả lời:** Một phiên có nhiều server nguồn; cùng một chương trình node có thể vừa nhận vừa phục vụ khối. Máy nhận vẫn là bên điều phối phiên tải của chính mình.

## Slide 7. Công nghệ và mô hình TCP IP

**Mục tiêu:** Đặt từng giao thức vào đúng tầng và code.

**Thời lượng lời nói:** 21 giây ở bản 10 phút; 28 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> HTTP là giao thức ứng dụng để hỏi metadata và lấy byte. Nó dùng TCP để truyền luồng byte. UDP dùng cho tìm node. Nếu bật HTTPS thì HTTP nằm trong TLS, TLS sử dụng TCP. Chương trình không tự tạo SYN hay ACK.

**Lời thoại bản 15 phút**

> Nhóm phân biệt vai trò thay vì chỉ liệt kê tên công nghệ. PeerDiscovery dùng DatagramSocket cho gói discovery; Wire dùng HttpURLConnection hoặc HttpsURLConnection cho request/response. LanNode nhận yêu cầu bằng HttpServer hoặc HttpsServer. TCP đảm bảo thứ tự byte trong kết nối còn hoạt động; lớp ứng dụng vẫn cần hash và checkpoint cho nội dung và các lần chạy khác nhau. Chuỗi LANFILE trong payload là định dạng của ứng dụng, không phải giao thức vận chuyển mới thay TCP.

**Cần chỉ trên màn hình:** UDP bên cạnh TCP; TLS giữa HTTP và TCP.

**Thuật ngữ cần hiểu:** application, transport, TCP/IP, LANFILE.

**Liên hệ code:** [Wire.java.get](../src/main/java/vn/doan/laptrinhmang/Wire.java#L24). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang tCP và bắt tay kết nối.”

**Giảng viên có thể hỏi:** HTTP có phải là TCP không?

**Gợi ý trả lời:** Không. HTTP định nghĩa ngữ nghĩa request/response ở tầng ứng dụng; TCP cung cấp luồng byte. HTTPS bổ sung TLS cho HTTP.

## Slide 8. TCP và bắt tay kết nối

**Mục tiêu:** Trình bày ba bước bắt tay TCP chính xác.

**Thời lượng lời nói:** 23 giây ở bản 10 phút; 37 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Với một kết nối TCP mới, client gửi SYN có seq bằng x. Server trả SYN-ACK với seq bằng y, ack bằng x cộng một. Client gửi ACK với ack bằng y cộng một. SYN tiêu thụ một số thứ tự. Hệ điều hành thực hiện các bước này.

**Lời thoại bản 15 phút**

> Wire chỉ yêu cầu thư viện mở kết nối và gửi HTTP; nhóm không viết tay ba gói bắt tay. ACK trong sơ đồ xác nhận số thứ tự tiếp theo mong đợi, không phải mã xác nhận của một chunk 1 MiB. Sau bắt tay, TCP truyền luồng byte có thể được chia thành nhiều segment. Một HTTP request không bắt buộc tương ứng một TCP connection mới vì thư viện có thể tái sử dụng kết nối. Muốn chứng minh ba gói trong chính ứng dụng, cần bắt Wireshark từ trước khi kết nối được mở; nhóm chưa có capture đó trong hồ sơ hiện tại.

**Cần chỉ trên màn hình:** Sơ đồ SYN → SYN-ACK → ACK; chỉ x+1, y+1.

**Thuật ngữ cần hiểu:** sequence number, acknowledgement, SYN, ACK.

**Liên hệ code:** [Wire.java.get](../src/main/java/vn/doan/laptrinhmang/Wire.java#L24). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang hTTP trên TCP.”

**Giảng viên có thể hỏi:** Mỗi lần GET chunk có ba gói bắt tay mới không?

**Gợi ý trả lời:** Không chắc. HTTP có thể dùng lại TCP connection; chỉ kết nối TCP mới cần bắt tay. Cần PCAP để xác nhận phiên cụ thể.

## Slide 9. HTTP trên TCP

**Mục tiêu:** Diễn giải một HTTP request và response thực tế.

**Thời lượng lời nói:** 25 giây ở bản 10 phút; 33 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Ví dụ R gửi GET tới /peer/chunk kèm ID tệp và chỉ số khối. LanNode kiểm tham số rồi trả byte nếu khối tồn tại. Wire chỉ chấp nhận HTTP 200, đọc có giới hạn và đóng tài nguyên. Timeout kết nối là hai giây, đọc là sáu giây mỗi lần chờ.

**Lời thoại bản 15 phút**

> Request gồm method, đường dẫn, query và header; response gồm status, header và body. ID cho biết nội dung tệp còn index chỉ ra khối, không phải đường dẫn tùy ý trên đĩa máy nguồn. TCP đưa byte đến đúng thứ tự, nhưng DownloadJob vẫn kiểm tra độ dài và hash của body. Read timeout sáu giây không phải hạn chót toàn bộ phiên tải: mỗi lần chờ dữ liệu đọc có giới hạn riêng. Khi đọc theo giới hạn tốc độ, việc chờ token của ứng dụng cũng là thời gian khác với chờ socket.

**Cần chỉ trên màn hình:** GET, status 200, body và hai timeout.

**Thuật ngữ cần hiểu:** method, query, header, response body, timeout.

**Liên hệ code:** [LanNode.java.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L267). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang uDP discovery.”

**Giảng viên có thể hỏi:** Server trả 404 thì sao?

**Gợi ý trả lời:** Wire coi là IOException; fetchObserved ghi nhận lỗi và thử ứng viên tiếp theo. Nếu cả lượt không tiến triển, phiên vào WAITING.

## Slide 10. UDP discovery

**Mục tiêu:** Giải thích cách tìm địa chỉ node bằng UDP.

**Thời lượng lời nói:** 20 giây ở bản 10 phút; 36 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> R gửi gói LANFILE-DISCOVER/1 kèm nonce tới loopback và các địa chỉ broadcast IPv4 trên cổng đã chọn. Node nghe trả nonce, cổng và mã instance. R kiểm phản hồi, loại chính mình và gộp địa chỉ trước khi người dùng lưu nguồn.

**Lời thoại bản 15 phút**

> UDP không thiết lập kết nối và không bảo đảm phản hồi sẽ đến. Bởi vậy discovery là best effort, có cửa sổ nhận và người dùng vẫn nhập URL thủ công được. Nonce giúp ghép câu trả lời với lượt tìm đang chạy, nhưng không phải chữ ký hay chứng thực peer. Instance giúp gộp các địa chỉ cùng node; loopback được ưu tiên khi phù hợp. UDP và HTTP có thể cùng số cổng vì thuộc hai không gian giao thức khác nhau. Khi bật HTTPS, phản hồi có scheme phù hợp, còn việc xác minh danh tính diễn ra ở bước TLS.

**Cần chỉ trên màn hình:** Nonce → phản hồi → kiểm tra/gộp; nút Tìm node.

**Thuật ngữ cần hiểu:** broadcast, datagram, nonce, instance, best effort.

**Liên hệ code:** [PeerDiscovery.java.find](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java#L52). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang hTTP API và dữ liệu.”

**Giảng viên có thể hỏi:** Nonce có chống giả mạo node hoàn toàn không?

**Gợi ý trả lời:** Không. Nó ghép lượt tìm và loại phản hồi không phù hợp. Discovery chưa xác thực; TLS mới giúp kiểm chứng danh tính kết nối dữ liệu.

## Slide 11. HTTP API và dữ liệu

**Mục tiêu:** Phân biệt metadata và byte tệp.

**Thời lượng lời nói:** 22 giây ở bản 10 phút; 30 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> API peer tách danh mục, manifest, availability và chunk. Danh mục cho biết có tệp nào; manifest mô tả nội dung cần nhận; availability là ảnh chụp các khối nguồn hiện có; chunk mới là dữ liệu. Header hash không thay cho việc tự băm body.

**Lời thoại bản 15 phút**

> R không tải toàn tệp chỉ để biết tên hay trạng thái khối. Nó hỏi metadata trước, gộp các nguồn theo ID và lập lịch. Peer endpoint không nhận đường dẫn hệ thống do người khác tùy ý gửi. API quản trị để công bố tệp hoặc chỉnh cấu hình có token và kiểm tra loopback/Host. Header X-Chunk-SHA256 là thông tin phía nguồn trả; trong luồng tải hiện tại DownloadJob kiểm body với hash trong manifest, không coi header là bằng chứng độc lập tuyệt đối.

**Cần chỉ trên màn hình:** Bốn loại API; phân biệt /peer/ và /api/.

**Thuật ngữ cần hiểu:** metadata, availability bitmap, admin token.

**Liên hệ code:** [LanNode.java.handlePeer](../src/main/java/vn/doan/laptrinhmang/LanNode.java#L267). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang hTTPS TLS và mTLS.”

**Giảng viên có thể hỏi:** Availability đảm bảo chunk tải về đúng không?

**Gợi ý trả lời:** Không. Nó chỉ là thông tin chọn lịch, có thể cũ hoặc không đáng tin. Mỗi body vẫn phải kiểm độ dài và SHA-256.

## Slide 12. HTTPS TLS và mTLS

**Mục tiêu:** Phân biệt mã hóa và xác thực một/hai chiều.

**Thời lượng lời nói:** 21 giây ở bản 10 phút; 35 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Khi bật HTTPS, SSLContext của từng node được tạo từ keystore và truststore. Client kiểm tra chứng thư được tin cậy và có hostname phù hợp. mTLS bổ sung yêu cầu chứng thư client. Khóa riêng và mật khẩu không được đưa vào repository.

**Lời thoại bản 15 phút**

> Keystore chứa khóa riêng và chứng thư của chính node; truststore chứa chứng thư dùng để quyết định tin ai. LanNode đặt HttpsConfigurator và setNeedClientAuth theo tùy chọn. Wire cấu hình SSLSocketFactory nhưng giữ hostname verifier mặc định. Nhóm không coi chứng chỉ tự ký là tự động được Windows tin cậy. Các ca trust sai, hostname sai, thiếu hoặc sai chứng thư client đã có kiểm thử loopback. Ảnh HTTPS chỉ là HTTPS một chiều, không chứng minh mTLS. Slide minh họa cơ chế TLS ở mức khái quát, không phải capture đầy đủ các bản tin TLS 1.3.

**Cần chỉ trên màn hình:** Sơ đồ TLS; ba khái niệm key, trust và client certificate.

**Thuật ngữ cần hiểu:** TLS, SSLContext, PKCS12, SAN, mTLS.

**Liên hệ code:** [TlsSettings.java.load](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java#L13). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang manifest chunk và SHA-256.”

**Giảng viên có thể hỏi:** SHA-256 có thay HTTPS được không?

**Gợi ý trả lời:** Không. Hash kiểm nội dung theo manifest; TLS bảo vệ đường truyền và xác thực peer theo trust/hostname. Nếu manifest không đáng tin thì hash đúng chưa chứng minh ai gửi.

## Slide 13. Manifest chunk và SHA-256

**Mục tiêu:** Nêu chính xác quan hệ tệp, khối và hash.

**Thời lượng lời nói:** 20 giây ở bản 10 phút; 34 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Manifest chứa ID SHA-256 toàn nội dung, tên, kích thước, kích thước khối và hash từng khối. Với 10 MiB, ta có mười khối 1 MiB, chỉ số không đến chín. DownloadJob xác minh từng khối rồi kiểm toàn tệp sau ghép.

**Lời thoại bản 15 phút**

> Manifest.create đọc lần lượt các khối, vừa tính hash mỗi khối vừa cập nhật digest toàn tệp. Hai tệp khác tên nhưng cùng nội dung có thể chung ID; cùng tên nhưng khác nội dung có ID khác. SHA-256 cho ra 32 byte, thường hiển thị bằng 64 ký tự hex; nó không mã hóa và không phải chữ ký. Khối cuối có thể ngắn hơn 1 MiB, nên code dùng Manifest.length(index) để kiểm độ dài thật. Một chunk được nhận qua nhiều lần đọc socket và nhiều TCP segment, không có quan hệ một-một giữa chunk với packet.

**Cần chỉ trên màn hình:** ID, 1 MiB và hash từng khối/toàn tệp.

**Thuật ngữ cần hiểu:** digest, content ID, MiB, chunk index.

**Liên hệ code:** [Manifest.java.create](../src/main/java/vn/doan/laptrinhmang/Manifest.java#L38). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang thuật toán tải đa nguồn.”

**Giảng viên có thể hỏi:** SHA-256 toàn tệp có phải nối các hash chunk không?

**Gợi ý trả lời:** Không. Digest toàn tệp được cập nhật bằng byte nội dung theo thứ tự. Danh sách hash chunk là metadata kiểm từng khối, không dùng thay byte để tạo ID.

## Slide 14. Thuật toán tải đa nguồn

**Mục tiêu:** Phân biệt thứ tự khối và thứ tự thử nguồn.

**Thời lượng lời nói:** 23 giây ở bản 10 phút; 38 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Project mới mặc định rarest-first, không giới hạn tốc độ. Demo cố ý dùng round-robin và 1024 KiB/s để dễ quan sát. Round-robin giữ thứ tự khối thiếu và xoay nguồn; rarest-first hỏi availability, ưu tiên khối ít bản sao đã biết rồi xoay các nguồn phù hợp.

**Lời thoại bản 15 phút**

> Cụ thể, nếu A có khối không đến ba còn B có không đến chín, các khối bốn đến chín chỉ có một bản sao, nên rarest-first ưu tiên chúng. Round-robin không hỏi availability và thường bắt đầu từ không đến ba; có thể thử một nguồn chưa giữ khối rồi mới failover. Trong cả hai chế độ, tối đa bốn khối được gọi song song mỗi đợt. Khi hai nguồn đều giữ toàn bộ tệp, độ hiếm bằng nhau nên ảnh màu chunk có thể trông gần giống nhau. Phép chạy thật có nguồn A một phần được ghi riêng; không suy rằng rarest-first luôn tải nhanh hơn.

**Cần chỉ trên màn hình:** Dòng rarest-first, luân phiên nguồn và 4 worker.

**Thuật ngữ cần hiểu:** rarest-first, round-robin, snapshot, batch.

**Liên hệ code:** [ChunkPlanner.java.order](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java#L41). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang luồng dữ liệu.”

**Giảng viên có thể hỏi:** Đổi lịch có khởi động lại ứng dụng không?

**Gợi ý trả lời:** Không. Chọn lịch trong UI và bấm Lưu. Vòng run phát hiện thay đổi trước đợt tiếp theo; không nhất thiết hủy ngay các request đang chạy.

## Slide 15. Luồng dữ liệu

**Mục tiêu:** Theo dõi một khối xuyên suốt các lớp.

**Thời lượng lời nói:** 23 giây ở bản 10 phút; 31 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> R lấy manifest, lập danh sách khối thiếu và chọn nguồn. Worker gọi Wire lấy body, kiểm độ dài và hash, rồi atomicWrite xuống đĩa. Sau mỗi đợt có checkpoint. Khi đủ khối, chương trình ghép theo chỉ số, kiểm SHA-256 toàn tệp rồi mới công bố hoàn tất.

**Lời thoại bản 15 phút**

> DownloadJob.run dùng invokeAll để đợi các task của một đợt. Mỗi task xử lý khối khác nhau nên không cố ý ghi chung một tệp chunk. Phần cập nhật done, byte và thống kê nguồn nằm trong monitor ngắn, còn băm và I/O lớn tránh giữ khóa không cần thiết. Việc nhiều worker hoàn thành không có nghĩa thứ tự hoàn thành giống thứ tự gửi. AtomicWrite giảm nguy cơ nhìn thấy tệp đang ghi dở; nó không đồng nghĩa có transaction chung hoặc bảo đảm fsync khi mất điện.

**Cần chỉ trên màn hình:** Ba hộp Manifest → nhận/hash/lưu → ghép/hash.

**Thuật ngữ cần hiểu:** virtual thread, Callable, invokeAll, atomic move, monitor.

**Liên hệ code:** [DownloadJob.java.run](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L179). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang mất kết nối và phục hồi.”

**Giảng viên có thể hỏi:** Chạy song song có làm byte tệp bị đảo thứ tự không?

**Gợi ý trả lời:** Các khối được lưu thành tệp theo index. assemble ghép theo index tăng dần, không theo thời điểm worker hoàn thành.

## Slide 16. Mất kết nối và phục hồi

**Mục tiêu:** Nối retry, failover, WAITING và resume.

**Thời lượng lời nói:** 22 giây ở bản 10 phút; 38 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Nếu request lỗi hoặc hash sai, worker thử ứng viên tiếp theo cho cùng khối. Nếu một lượt không tăng số khối tốt, phiên vào WAITING và thử lại sau hai giây. Restart R sẽ kiểm lại khối trên đĩa và chờ người dùng Tiếp tục.

**Lời thoại bản 15 phút**

> Retry là thử lại một khối đã từng được yêu cầu. Failover ở bộ đếm này là lần thử nguồn kế sau lỗi trong cùng lời gọi fetch, không phải số TCP reconnect hay số máy đã chết. Checkpoint lưu manifest, peer và statistics cùng những tệp chunk tốt. Khi khôi phục, code không chỉ đọc phần trăm cũ mà tự băm lại từng tệp chunk. Nếu hỏng thì loại và tải lại. TCP không thay thế cơ chế này vì TCP không giữ tiến độ tác vụ qua process chết. Trạng thái WAITING vẫn là một phiên đang chạy; thời gian chờ làm giảm tốc độ trung bình.

**Cần chỉ trên màn hình:** Sơ đồ trạng thái; phân biệt tạm dừng và chờ nguồn.

**Thuật ngữ cần hiểu:** retry, failover, checkpoint, resume, WAITING.

**Liên hệ code:** [DownloadJob.java.fetchObserved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L235). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang demo và quan sát mạng.”

**Giảng viên có thể hỏi:** Mất điện có bảo đảm giữ tuyệt đối mọi byte không?

**Gợi ý trả lời:** Không. Chưa có transaction/fsync chung giữa chunk và thống kê. Khởi động lại sẽ kiểm hash và có thể tải lại phần thiếu; lịch sử có thể mất đuôi.

## Slide 17. Demo và quan sát mạng

**Mục tiêu:** Dẫn một demo có tín hiệu quan sát cụ thể.

**Thời lượng lời nói:** 22 giây ở bản 10 phút; 34 giây ở bản 15 phút. Demo riêng thêm 120/180 giây theo kịch bản ngay dưới.

**Lời thoại bản 10 phút**

> Bây giờ nhóm chuyển sang R. Đầu tiên, xin thầy cô xem cả A và B đều có byte hợp lệ. Nhóm sẽ ngắt A, rồi ngắt B để quan sát Chờ nguồn; mở lại B, tạm dừng và restart R để kiểm tra khôi phục.

**Lời thoại bản 15 phút**

> Trước khi bấm, nhóm kiểm tra cổng và số khối còn thiếu để không ngắt nguồn sau khi tải đã xong. Mỗi thao tác sẽ đối chiếu ba tín hiệu: số byte hợp lệ, bảng trạng thái nguồn và log có thời gian. Khi khởi động lại R, các khối phục hồi có màu lam và trạng thái PAUSED; nhóm sẽ bấm Tiếp tục. Tệp hoàn thành được kiểm hash bằng công cụ độc lập. Nếu thời gian báo cáo ngắn, nhóm ưu tiên hai nguồn, WAITING và phục hồi; không đợi hết một mẫu lớn bằng mọi giá.

**Cần chỉ trên màn hình:** Hai hàng đóng góp và lưới chunk; chuyển sang tab R.

**Thuật ngữ cần hiểu:** source bytes, recovered chunks, SHA-256.

**Liên hệ code:** [DownloadJob.java.json](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L366). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang kiểm thử hiện tại.”

**Giảng viên có thể hỏi:** Ảnh 1,4 MiB/s có mâu thuẫn cap 1024 không?

**Gợi ý trả lời:** Ảnh cũ chạy 2048 KiB/s, round-robin; demo-control hiện đặt 1024. Đây là hai phiên. Ảnh WAITING hiển thị trung bình phiên và có thời gian chờ, không phải tốc độ tức thời.

## Slide 18. Kiểm thử hiện tại

**Mục tiêu:** Trình bày kiểm thử mà không thổi phồng số lượng.

**Thời lượng lời nói:** 20 giây ở bản 10 phút; 34 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Phiên bản đã đạt 342 assertion trong bảy chương trình kiểm thử. Có truyền HTTP, UDP, HTTPS/mTLS, lỗi nguồn, phục hồi và các hồi quy. Nhóm cũng clean build bản sao chỉ chứa file repository và khởi động JAR bằng Java 21.

**Lời thoại bản 15 phút**

> Assertion là một điều kiện kiểm tra, không tương đương một ca kiểm thử độc lập hay một người dùng đã thử. Các suite sử dụng socket thật trên loopback và dữ liệu riêng; một số nguồn lỗi được tạo chủ động để kiểm nhánh xử lý. Chương trình DeploymentTest có trial cố ý FAIL để kiểm báo cáo lỗi; suite chỉ đạt khi kết quả đó đúng dự kiến và các điều kiện kiểm tra khác đạt. Demo UI và benchmark là bằng chứng bổ sung, không được cộng vào 342 để làm số liệu lớn hơn.

**Cần chỉ trên màn hình:** Bảng tổng assertion và tên suite.

**Thuật ngữ cần hiểu:** assertion, regression, fault injection, clean build.

**Liên hệ code:** [AcceptanceRegressionTest.java.main](../src/test/java/vn/doan/laptrinhmang/AcceptanceRegressionTest.java#L174). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang thực nghiệm loopback và giới hạn.”

**Giảng viên có thể hỏi:** Có test nghĩa là không còn lỗi không?

**Gợi ý trả lời:** Không. Test xác nhận các điều kiện đã thiết kế trong môi trường cụ thể; LAN thật, thao tác người dùng và lỗi môi trường vẫn cần kiểm riêng.

## Slide 19. Thực nghiệm loopback và giới hạn

**Mục tiêu:** Đọc số benchmark cùng điều kiện và giới hạn.

**Thời lượng lời nói:** 24 giây ở bản 10 phút; 32 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Các số trên slide là median từ ba lượt cho A, B và A+B, dùng mẫu 3 MiB cộng 17 byte trên cùng máy. Tất cả chín lượt đã kiểm hash. Đây là thực nghiệm loopback, không đủ để kết luận tốc độ mạng LAN hoặc tăng tốc gấp đôi.

**Lời thoại bản 15 phút**

> Median của A là 0,0830 giây, B là 0,0556 và A+B là 0,0552. Với tệp nhỏ, ảnh hưởng JIT, cache, tạo phiên và độ hạt thời gian có thể lớn. A+B trong kết quả này thực sự nhận khối ở cả hai nguồn; điều đó chứng minh sử dụng nhiều nguồn, nhưng mức chênh lệch thời gian rất nhỏ không chứng minh ưu thế tổng quát. Phép đo 10 MiB giới hạn tốc độ mới phục vụ giải thích limiter và lịch khối, không được tráo làm số liệu của benchmark cũ trên slide.

**Cần chỉ trên màn hình:** Dung lượng, số lượt, median; đọc dòng loopback trước.

**Thuật ngữ cần hiểu:** median, trial, baseline, wall time.

**Liên hệ code:** [Benchmark.java.run](../src/main/java/vn/doan/laptrinhmang/Benchmark.java#L47). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang phân công và timeline đề xuất.”

**Giảng viên có thể hỏi:** Tại sao không lấy một lượt nhanh nhất?

**Gợi ý trả lời:** Một lượt chịu nhiễu lớn. Công cụ lưu từng lượt và lấy median; vẫn cần kiểm soát điều kiện và tăng quy mô đo trên LAN thật.

## Slide 20. Phân công và timeline đề xuất

**Mục tiêu:** Giải thích kế hoạch đề xuất và tránh nhận đóng góp giả.

**Thời lượng lời nói:** 20 giây ở bản 10 phút; 29 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Bảng phân công trên slide là phương án kỹ thuật đề xuất: Toàn phần HTTP/kiến trúc, Huy manifest/hash, Tú tải và phục hồi, Vũ giao diện/demo. Timeline sáu tuần là tương đối, nhóm cần xác nhận theo lịch và đóng góp thực tế.

**Lời thoại bản 15 phút**

> Để luyện bảo vệ, nhóm còn có phương án phân chia thuyết trình riêng, không nhất thiết trùng hoàn toàn với người viết từng lớp. Mỗi người đều phải hiểu đường đi TCP/HTTP, discovery UDP, hash và checkpoint. Khi chuyển người trình bày, người sau tiếp tục từ dữ liệu hoặc giao thức người trước vừa giải thích. Nhóm sẽ không dùng nội dung đề xuất này làm bằng chứng chấm đóng góp cá nhân hay tự đặt ngày báo cáo chính thức.

**Cần chỉ trên màn hình:** Bốn mảng kỹ thuật và chữ đề xuất.

**Thuật ngữ cần hiểu:** phân công thuyết trình, trách nhiệm kỹ thuật.

**Liên hệ code:** [Main.java.main](../src/main/java/vn/doan/laptrinhmang/Main.java#L7). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang hạn chế và hướng cuối kỳ.”

**Giảng viên có thể hỏi:** Ai thực sự viết phần nào?

**Gợi ý trả lời:** Nhóm cần trả lời theo lịch sử commit và công việc được thành viên xác nhận. Tài liệu này chỉ đề xuất cách học và trình bày, không xác nhận tác giả từng phần.

## Slide 21. Hạn chế và hướng cuối kỳ

**Mục tiêu:** Thừa nhận phần chưa kiểm chứng và ưu tiên hợp lý.

**Thời lượng lời nói:** 23 giây ở bản 10 phút; 32 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Việc cần làm trước là chạy ba máy LAN thật và capture Wireshark của chính ứng dụng. Sau đó mới đo nút thắt thực tế và cân nhắc quota, heartbeat hoặc lưu nguồn gốc khối bền vững. Đây là hướng phát triển, chưa phải chức năng đã hoàn thành.

**Lời thoại bản 15 phút**

> Các ảnh và phép chạy hiện tại đủ giúp giải thích logic ứng dụng nhưng chưa tái hiện mất Wi-Fi, firewall hoặc các chứng chỉ được cấu hình trên máy khác. Word V3 đã có nội dung và ảnh thật nhưng chưa nghiệm thu phân trang bằng Office vì môi trường thiếu bộ render. Khi đề xuất tối ưu, nhóm phải bắt đầu từ phép đo: nếu ổ đĩa đã nghẽn thì thêm worker không chắc giúp nhanh hơn. Nhóm giữ kiến trúc ổn định trong giai đoạn chuẩn bị giữa kỳ.

**Cần chỉ trên màn hình:** Cột LAN/Wireshark và danh sách hướng phát triển.

**Thuật ngữ cần hiểu:** quota, heartbeat, bottleneck, PCAP.

**Liên hệ code:** [BandwidthLimiter.java.acquire](../src/main/java/vn/doan/laptrinhmang/BandwidthLimiter.java#L16). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Từ phần này, nhóm chuyển sang thảo luận.”

**Giảng viên có thể hỏi:** Tại sao chưa thêm tính năng mới?

**Gợi ý trả lời:** Ưu tiên kiểm chứng và hiểu hệ thống hiện có để báo cáo đúng. Chỉ sửa mã khi có lỗi tái hiện, tránh mở rộng phạm vi làm thiếu thời gian nghiệm thu.

## Slide 22. Thảo luận

**Mục tiêu:** Chốt ba luận điểm để sẵn sàng phản biện.

**Thời lượng lời nói:** 24 giây ở bản 10 phút; 33 giây ở bản 15 phút.

**Lời thoại bản 10 phút**

> Nhóm xin kết thúc bằng ba điểm: TCP giữ luồng byte, checkpoint giữ tiến độ tác vụ; hash kiểm nội dung còn TLS bảo vệ và xác thực kết nối; tải đa nguồn phải chứng minh bằng đóng góp dữ liệu thật. Nhóm xin nhận câu hỏi của thầy cô.

**Lời thoại bản 15 phút**

> Nếu được hỏi sâu, nhóm sẽ mở đúng phương thức và bằng chứng liên quan thay vì trả lời bằng tên công nghệ. Ví dụ câu hỏi resume dẫn đến validateSaved và checkpoint, câu hỏi đa nguồn dẫn đến sourceDetails và tệp nhận có hash đúng, câu hỏi bảo mật dẫn đến TlsSettings.load và kiểm hostname ở Wire. Những nội dung chưa kiểm chứng như PCAP hay LAN vật lý, nhóm sẽ nói rõ chưa làm và nêu kế hoạch kiểm tra, không dùng hình minh họa lý thuyết để thay kết quả thực nghiệm.

**Cần chỉ trên màn hình:** Ba câu hỏi cuối; để cửa sổ nguồn và log sẵn.

**Thuật ngữ cần hiểu:** ranh giới OS/JDK/ứng dụng, evidence.

**Liên hệ code:** [DownloadJob.java.validateSaved](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L79). Đọc định nghĩa và một nơi gọi trước khi tập.

**Chuyển tiếp:** “Nhóm xin mời thầy cô đặt câu hỏi; nhóm sẽ mở mã và minh chứng phù hợp.”

**Giảng viên có thể hỏi:** TCP tin cậy rồi tại sao còn resume?

**Gợi ý trả lời:** TCP chỉ phục vụ luồng byte trong các kết nối cụ thể. Khi tiến trình hoặc nguồn dừng, ứng dụng cần lưu và kiểm lại tiến độ tác vụ ở lần chạy sau.

## Demo ở slide 17

Để kiểm soát thời gian, tập bằng **mẫu 10 MiB, cap 256 KiB/s, round-robin**, kho nhận mới. Đây là cấu hình luyện tập khác với demo-control mặc định 128 MiB/1024 KiB/s và ảnh cũ 128 MiB/2048 KiB/s. Nếu dùng mặc định 128 MiB, bản 10 phút không nên chờ truyền hết; dùng tệp đã kiểm chứng trước và nói rõ thời điểm.

### Bản 10 phút — 120 giây

| Mốc | Người thao tác/nói | Thao tác và câu nói |
|---|---|---|
| 0–20 s | Toàn | Tìm node UDP, Lưu nguồn, Tìm tệp: “UDP giúp tìm URL; dữ liệu đi bằng HTTP/TCP.” |
| 20–40 s | Vũ | Bấm tải mẫu 10 MiB, chỉ hai hàng byte nguồn: “Cả hai nguồn đã cấp byte hợp lệ.” |
| 40–75 s | Tú | StopA, StopB, chờ WAITING, StartB: “Không tiến triển thì chờ nguồn; khối tốt vẫn giữ.” |
| 75–100 s | Tú | Pause, RestartR, mở lại tab, chỉ khối phục hồi, Resume. |
| 100–120 s | Huy | Chỉ hash đầu ra; nếu chưa hoàn tất, chỉ phép kiểm hash của lượt đã chạy và nói rõ đây là kết quả trước. |

Không cố tắt nguồn nếu tệp đã xong. Nếu WAITING chậm, ưu tiên thể hiện một trạng thái đúng; không bấm liên tục hoặc sửa dữ liệu để tạo ảnh.

### Bản 15 phút — 180 giây

Giữ 120 giây trên, thêm 20 giây xem request/response và log, 20 giây đối chiếu checkpoint trước/sau restart, 20 giây kiểm hash độc lập và chỉ R phục vụ lại. Nếu chưa kịp chia sẻ lại trực tiếp, dùng ảnh thật lượt trước, ghi rõ phạm vi thay vì nói đang chạy.

Chuẩn bị đủ tại [checklist thực hành](CHECKLIST_THUC_HANH_TRUOC_BAO_CAO.md). Kịch bản rarest-first có nguồn một phần dùng để tập riêng hoặc trả lời phản biện; không ép vào demo 2 phút.

## Những câu không được nói nhầm

- Không nói HTTP là TCP hoặc một chunk là một packet.
- Không nói nonce UDP xác thực peer, SHA-256 mã hóa, hoặc ảnh HTTPS chứng minh mTLS.
- Không nói mỗi GET luôn có một TCP handshake mới.
- Không gọi 342 assertion là 342 test case hay coi loopback là LAN ba máy.
- Không nói round-robin hiểu availability; nhánh này dùng fallback, có thể thử nguồn chưa có chunk.
- Không dùng tốc độ ảnh 2048 KiB/s để đánh giá bộ demo hiện đặt 1024 KiB/s.
- Không nhận phân công đề xuất là lịch sử đóng góp đã xác nhận.
