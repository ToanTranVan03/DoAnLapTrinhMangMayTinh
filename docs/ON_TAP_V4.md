# Bảo vệ V4 • Từ mã nguồn tới bản thu

## Luyện bảo vệ với bộ ảnh NetBeans

Đọc [ảnh và số liệu](THUC_NGHIEM_NETBEANS_F6.md) rồi tập theo [kịch bản demo](KICH_BAN_DEMO_V9.md). Che cột cuối trước khi trả lời.

| Người | Slide V9 | Câu hỏi khi tập | Điểm cần nói |
|---|---|---|---|
| Toàn | 1–9, 32 | Vì sao phải dừng JVM R? | Đóng trình duyệt vẫn để Java chạy. So 7 + 5 với 116 + 12 ở hai lượt riêng. |
| Huy | 10–15 | Chứng minh được giao thức nào ở ảnh 05? | Có GET manifest bằng HTTP. Cách có địa chỉ ban đầu chưa xác định. |
| Tú | 16–21 | Khi nào có thể bỏ qua khối cũ? | Đối chiếu chỉ số, độ dài và SHA-256. Không chỉ đọc số phần trăm. |
| Vũ | 22–31 | Vì sao 714 lỗi vẫn ghép đúng? | Đếm yêu cầu, mỗi chỉ số có thể lặp. B tăng 12, R đủ 128. Chỉ thử loopback. |


## Tìm mã trong 30 giây

Mở thư mục chứa pom.xml. Trong VS Code dùng Ctrl+P tìm tên lớp rồi Ctrl+Shift+O tìm phương thức. Trong NetBeans dùng Navigate → Go to Type và cửa sổ Navigator. Xem [giao diện](../src/main/resources/web/index.html) để tìm lệnh gọi API, sau đó tìm chuỗi đường dẫn trong LanNode. [Test](../src/test/java/vn/doan/laptrinhmang/) cho biết điều kiện mong đợi. Thư mục docs chứa tài liệu, target là đầu ra build.

|Lớp|Tìm phương thức|Điểm cần giải thích|
|---|---|---|
|[Main](../src/main/java/vn/doan/laptrinhmang/Main.java)|main, tlsSettings|Đọc tham số, chọn HTTP hoặc HTTPS và tạo node|
|[LanNode](../src/main/java/vn/doan/laptrinhmang/LanNode.java)|start, handle, handlePeer, discover, download|Phân biệt API điều khiển với yêu cầu peer, tạo hoặc tiếp tục job|
|[PeerDiscovery](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java)|find, listen|Dùng DatagramSocket để gửi và nhận thông điệp ngắn|
|[Wire](../src/main/java/vn/doan/laptrinhmang/Wire.java)|get, atomicWrite|Client dùng HTTP trên TCP, hỗ trợ ghi tệp qua bản tạm|
|[Manifest](../src/main/java/vn/doan/laptrinhmang/Manifest.java)|create, decode, length, hashFile|Lập danh sách hash và kiểm độ dài kể cả khối cuối|
|[Availability](../src/main/java/vn/doan/laptrinhmang/Availability.java)|has, encode, decode|Diễn giải từng bit khả dụng theo chỉ số|
|[ChunkPlanner](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)|refresh, order, candidates|Xếp thứ tự khối rồi chọn nguồn cho từng khối|
|[DownloadJob](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)|run, fetchObserved, checkpoint, validateSaved, assemble|Nhận theo đợt, xác minh, lưu tiến độ và ghép lại|
|[TransferPolicy](../src/main/java/vn/doan/laptrinhmang/TransferPolicy.java)|update, scheduler|Kiểm tra cấu hình và đọc thuật toán hiện tại|
|[BandwidthLimiter](../src/main/java/vn/doan/laptrinhmang/BandwidthLimiter.java)|configure, acquire|Chia ngân sách tốc độ cho tác vụ tải|
|[SharingPreferences](../src/main/java/vn/doan/laptrinhmang/SharingPreferences.java)|enabled, set|Quyết định có cho chia sẻ nội dung hay không|
|[TlsSettings](../src/main/java/vn/doan/laptrinhmang/TlsSettings.java)|load|Nạp vật liệu xác thực dùng cho TLS|
|[Benchmark](../src/main/java/vn/doan/laptrinhmang/Benchmark.java)|main, run, trial, median|Chạy các lượt độc lập và tính trung vị, cần tham số riêng|

## Tự lần theo một khối

1. Main.main → LanNode.start. Kiểm tra cổng và đường dẫn dữ liệu trong Output trước khi mở trình duyệt.
2. A và B dùng addShare để lập manifest. R lấy URL từ PeerDiscovery.find hoặc người dùng, gọi discover và remoteManifest để nhóm theo ID.
3. LanNode.download tạo hoặc tìm job. DownloadJob.start chạy run. Chỉ ra order và candidates trong ChunkPlanner để phân biệt chọn khối với chọn máy.
4. Chọn khối 0 trong [bảng khối](wireshark/chunks.csv). Đọc GET 50 và phản hồi 204. Trong fetchObserved tìm Wire.Client.get và so độ dài, hash. Một khối đi qua 26 đoạn TCP, do đó đếm packet không cho số khối.
5. Tìm atomicWrite và checkpoint. Thử giải thích nếu khối đã ghi nhưng bộ đếm chưa lưu. Khi mở lại, validateSaved kiểm tra dữ liệu thực. Khi đủ, assemble đọc theo thứ tự rồi đối chiếu hash toàn tệp.
6. Đổi sang bản thu gây lỗi để xem khối 5 chuyển nguồn. Tự trình bày [17 tình huống Wireshark](wireshark/CHECKLIST_17_ANH.md) theo thứ tự bản thu → lọc → trường cần mở → điều thấy được → điều phải kiểm tra từ ứng dụng.

Đọc sâu hơn trong [15 bài học](HOC_SOURCE_CODE_TU_DAU.md) và [giải thích mã](GIAI_THICH_SOURCE_CODE.md). Luyện [80 câu](PHAN_BIEN_V4.md) và [15 bước demo có lời thoại](DEMO_NETBEANS_V4.md).

## Lời thuyết trình theo 21 slide

Phân đoạn tập nói đề xuất cho Toàn 1–7, Huy 8–10, Tú 11–15 và Vũ 16–21. Nhóm chốt người phụ trách thực tế trước khi lên lớp.

### 1. LAN Transfer

Nếu máy gửi tắt giữa chừng, làm sao giữ lại phần đã nhận đúng? Nhóm em dùng hai máy nguồn và một máy nhận để trả lời câu hỏi đó. Hôm nay cả ba chạy trên một laptop.

**Điểm cần chỉ trên slide** Nhóm 1 • Lập trình mạng máy tính

### 2. Phân công đề xuất của nhóm 1

Kế hoạch sáu tuần dành hai tuần đầu cho thiết kế và chia tệp, hai tuần tiếp cho lập lịch và phục hồi, hai tuần cuối cho đo kiểm và hoàn thiện. Đây là kế hoạch đề xuất. AI hỗ trợ phác thảo giao diện và tài liệu.

**Điểm cần chỉ trên slide** Kế hoạch 6 tuần và phân công đề xuất.

### 3. Khi máy gửi tắt giữa chừng

Một kết nối mới với B không biết A đã truyền gì. Vì vậy máy nhận phải tự quản lý danh sách khối, nguồn có thể cấp và điều kiện chấp nhận từng khối.

**Điểm cần chỉ trên slide** Tải lại toàn bộ sẽ lãng phí phần đã lưu đúng.

### 4. Ba tiêu chí để kiểm tra bản tải

Em dùng bảng đóng góp để kiểm tra tiêu chí đầu. Với tiêu chí thứ hai em đối chiếu checkpoint và các GET sau restart. Cuối cùng em băm lại tệp đã ghép bằng công cụ độc lập.

**Điểm cần chỉ trên slide** Mỗi tiêu chí cần một loại minh chứng riêng.

### 5. Công nghệ ở từng lớp

Main mở dịch vụ theo tham số. Luồng ảo phục vụ các tác vụ chờ mạng. JDK xử lý kết nối TCP, còn ứng dụng tự quyết định sẽ tải khối nào và thử lại ở đâu.

**Điểm cần chỉ trên slide** Maven 3.9.6 và JDK 22.0.2 đã build thành công.

### 6. Mỗi node vừa nhận vừa có thể chia sẻ

Theo mũi tên từ LanNode qua DownloadJob tới Wire.Client. Khi có khối đã xác minh và được phép chia sẻ, R cũng có thể phục vụ node khác. Không cần máy chủ điều phối trung tâm.

**Điểm cần chỉ trên slide** Trình duyệt điều khiển R. Tiến trình Java của R kết nối tới các nguồn.

### 7. UDP tìm địa chỉ, TCP truyền tệp

Trong luồng 0, cổng tạm 58744 kết nối tới 19481 của A. Hệ điều hành đảm nhiệm bắt tay. TCP không ghi nhớ khối ứng dụng sau khi tiến trình bị đóng.

**Điểm cần chỉ trên slide** GET đầu tiên xuất hiện ở frame 4, sau khi TCP bắt tay.

### 8. Hai yêu cầu UDP nhận bốn phản hồi

PeerDiscovery.find gửi nonce để ghép trả lời với lượt hỏi. Bốn phản hồi chỉ đến từ hai định danh. Nonce không chứng minh danh tính người gửi. Nếu không tìm được node, nhập URL trực tiếp.

**Điểm cần chỉ trên slide** Bản thu UDP có hai node trả lời.

### 9. Manifest mô tả tệp trước khi tải

R giải mã manifest, kiểm tra ID có đúng tệp đang chọn và tra độ dài dự kiến. Danh mục cho biết tệp nào tồn tại, còn manifest cho biết phải xác minh từng phần thế nào.

**Điểm cần chỉ trên slide** Trong bản thu đa nguồn, frame 10 → 14 trả manifest 885 byte.

### 10. Một khối có thể trải qua nhiều gói TCP

Tính số khối bằng cách chia kích thước cho một MiB rồi làm tròn lên. Dùng Manifest.length cho khối cuối để tránh chờ thêm byte. Lưới này thuộc demo giao diện riêng.

**Điểm cần chỉ trên slide** Màu trên lưới biểu diễn trạng thái khối của ứng dụng.

### 11. Hai nguồn cùng đóng góp dữ liệu

Trong chunks.csv, mỗi nguồn hoàn thành sáu khối. Hai khoảng frame giao nhau cho thấy có lúc cả hai yêu cầu đều đang xử lý. Ảnh bên trên là bảng đóng góp tại một thời điểm của demo giao diện riêng.

**Điểm cần chỉ trên slide** Hai yêu cầu chồng thời gian trong cùng bản thu 12 MiB.

### 12. Chọn khối và chọn nguồn là hai việc

ChunkPlanner.order sắp thứ tự các khối. candidates xếp các nguồn cho từng khối. Khi hai nguồn đều đủ tệp, phép chia đều chưa chứng minh lợi thế của rarest-first.

**Điểm cần chỉ trên slide** Bitmap cho biết khả năng cung cấp tại lúc hỏi.

### 13. Khi A ngừng trả lời

Đừng đếm mọi GET thành một khối thành công. Trong lượt gây lỗi có 17 GET khối nhưng chỉ 12 khối được xác nhận. Khi một vòng không tiến triển, R chờ rồi thử lại.

Ảnh minh họa thuộc phiên giao diện 128 MiB riêng.

**Điểm cần chỉ trên slide** Khi cả hai nguồn mất, R chuyển sang WAITING.

### 14. Sau khi R khởi động lại

Các chỉ số 0 đến 5 và 8 đã qua kiểm tra. Năm chỉ số còn lại có thể đến khác thứ tự. WAITING tự thử lại khi tiến trình còn sống, còn PAUSED sau restart cần người dùng tiếp tục.

**Điểm cần chỉ trên slide** Số liệu từ lượt gây lỗi 12 MiB. Ảnh từ demo 128 MiB.

### 15. SHA-256 kiểm tra hai lần

Hash khối giúp cô lập phần sai. Hash toàn tệp phát hiện ghép sai. Khi đối chiếu phải dùng đủ 64 ký tự, tiền tố trên slide chỉ để nhận diện. Nếu manifest bị thay cùng tệp, cần một nguồn tin cậy độc lập.

Ảnh minh họa thuộc phiên giao diện 128 MiB riêng.

**Điểm cần chỉ trên slide** Hai lượt 12 MiB cùng cho hash bắt đầu bằng f584e58c7d83.

### 16. HTTPS và mTLS xác thực những ai?

Trong bản thu mTLS, luồng 0 và 1 đều có ServerHello. Chỉ nhìn gói đó chưa biết xác thực có thành công. Đối chiếu nhật ký client, không suy ra mã HTTP từ dữ liệu mã hóa.

**Điểm cần chỉ trên slide** Hai kết quả do client ghi lại trong hai lần thăm dò riêng.

### 17. Đọc bản thu TLS trong Wireshark

Mở phần mở rộng supported_versions của ServerHello thay vì đọc trường phiên bản tương thích 0x0303. Các số frame chỉ có nghĩa trong đúng tệp. Bảng tls15_handshakes.csv lưu kết quả phân tích bằng TShark.

**Điểm cần chỉ trên slide** Không giải mã nội dung. Bản thu HTTP đối chứng đọc được 8 GET.

### 18. Kết quả truyền trên một laptop

Thời gian hoạt động của hai lượt là 8,969 và 47,671 giây. Chúng khác cả giới hạn tốc độ lẫn sự cố. Ngoài các phép truyền này, bảy bộ kiểm thử đã đạt 342 phép khẳng định ở bản cũ và 352 ở bản hiện tại.

**Điểm cần chỉ trên slide** Hai lượt 12 MiB khác điều kiện nên không dùng để xếp hạng thuật toán.

### 19. Demo trực tiếp với tệp 128 MiB

Em chỉ số khối đã lưu trước khi ngắt. Sau khi R đọc lại checkpoint, em bấm Tiếp tục rồi so hash bản nhận. Nếu demo bị gián đoạn, em chuyển sang bản thu đã lưu và nói rõ thời điểm đo.

**Điểm cần chỉ trên slide** Theo dõi WAITING, PAUSED và COMPLETED.

### 20. Những gì cần thử trên LAN vật lý

Bước kế tiếp là kiểm tra discovery qua card mạng thật và xác minh từng máy đóng góp. Khi đánh giá tốc độ, giữ cố định các điều kiện khác. Báo cả lượt lỗi để tránh chọn riêng kết quả tốt.

**Điểm cần chỉ trên slide** Đo nhiều lần và báo trung vị cùng độ phân tán.

### 21. Mất kết nối vẫn giữ được phần đã kiểm tra

TCP giữ đúng thứ tự byte trong một kết nối. Checkpoint giữ tiến độ giữa nhiều kết nối, kể cả khi đổi nguồn hoặc khởi động lại. Nhóm em xin mời thầy và các bạn đặt câu hỏi.

**Điểm cần chỉ trên slide** Câu hỏi thảo luận • Vì sao TCP tin cậy mà vẫn cần checkpoint?
