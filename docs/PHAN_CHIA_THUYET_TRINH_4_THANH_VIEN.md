# Phân chia thuyết trình cho bốn thành viên

Đây là **phương án thuyết trình đề xuất**, không phải lịch sử đóng góp hay xác nhận tác giả code. Nhóm cần thống nhất và có thể đổi vai khi tập. Cả bốn người đều phải hiểu phần mạng và có khả năng trả lời câu hỏi ngoài phần được giao.

Thời gian là đề xuất 10/15 phút, không phải yêu cầu chính thức của giảng viên. Lời thoại chi tiết hai phiên bản nằm trong [tài liệu 22 slide](LOI_THUYET_TRINH_CHI_TIET_22_SLIDE.md). Câu hỏi lấy từ [bộ 45 câu](CAU_HOI_PHAN_BIEN.md).

## Tổng phân bổ

| Thành viên | Slide | Lời nói 10 phút | Demo 10 phút | Lời nói 15 phút | Demo 15 phút |
|---|---|---:|---:|---:|---:|
| Trần Văn Toàn | 1–7 | 148 s | 20 s | 214 s | 20 s |
| Dương Gia Huy | 8–13 | 131 s | 20 s | 205 s | 40 s |
| Nguyễn Chí Tú | 14–16 | 68 s | 60 s | 107 s | 75 s |
| Nguyễn Dương Trường Vũ | 17–22 | 133 s | 20 s | 194 s | 45 s |

Tổng: lời nói 480/720 giây, demo 120/180 giây. Phần demo diễn ra ở slide 17 với các thành viên tham gia theo vai; không cộng lại ngân sách slide 17 một lần nữa.

## Trần Văn Toàn

**Slide phụ trách:** 1–7.

**Thời lượng tổng:** 168 giây ở phương án 10 phút; 234 giây ở phương án 15 phút, đã gồm phần demo của mình.

**Kiến thức cần học:** Kiến trúc node, tầng ứng dụng/vận chuyển, HTTP/TCP so với UDP; ranh giới quản trị và peer.

**File Java cần đọc:** Main.java, LanNode.java, PeerDiscovery.java.

**Method cần hiểu:** Main.main/tlsSettings; LanNode constructor/start/handle/advertised; PeerDiscovery.find.

**Demo cần thực hiện:** Thực hiện Tìm node UDP, lưu nguồn và nói rõ dữ liệu tệp đi HTTP/TCP. Nhận câu hỏi về bind, localhost, peer và tracker.

**Câu phản biện cần chuẩn bị:** Câu 1,2,4,5,19,21,26 trong bộ 45 câu.

### Lời thoại có thể dùng để tập bản 10 phút

**Slide 1 — Xây dựng hệ thống truyền tệp**

> Kính thưa thầy cô, nhóm em trình bày hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối. Trọng tâm là cơ chế mạng, kiểm tra dữ liệu và giữ tiến độ khi nguồn gián đoạn.

**Slide 2 — Đề tài và thành viên**

> Nhóm gồm Trần Văn Toàn, Dương Gia Huy, Nguyễn Chí Tú và Nguyễn Dương Trường Vũ. Mỗi node trong hệ thống có thể vừa nhận vừa cung cấp dữ liệu. Phân chia thuyết trình hôm nay là phương án tập báo cáo của nhóm.

**Slide 3 — Lý do chọn đề tài**

> Trong LAN, cùng một tệp có thể tồn tại ở nhiều máy. Nếu chỉ phụ thuộc một máy nguồn thì khi máy đó dừng, phiên tải có thể gián đoạn. Nhóm muốn tận dụng nhiều bản sao và giữ phần dữ liệu đã tải đúng.

**Slide 4 — Bài toán và phạm vi**

> Phạm vi hiện tại là Java 21 trở lên, khám phá IPv4 và giao diện quản trị tại localhost. Sản phẩm hướng đến tải đa nguồn, kiểm tra toàn vẹn và phục hồi. Các phép chạy đã có là loopback; LAN ba máy cần nghiệm thu riêng.

**Slide 5 — Chức năng và giao diện**

> Đây là giao diện thật của ứng dụng. Người dùng công bố tệp ở nguồn, tìm node và danh mục tại máy nhận, sau đó tải. Dashboard cho biết hoạt động mạng; bảng nguồn và lưới chunk giúp quan sát quá trình thay vì chỉ xem phần trăm.

**Slide 6 — Kiến trúc node ngang hàng**

> A và B cung cấp cùng nội dung, nhận diện bằng SHA-256. R lập lịch lấy khối, kiểm tra và lưu. Khi có khối hợp lệ, R cũng có thể làm nguồn; hệ thống không cần tracker trung tâm.

**Slide 7 — Công nghệ và mô hình TCP IP**

> HTTP là giao thức ứng dụng để hỏi metadata và lấy byte. Nó dùng TCP để truyền luồng byte. UDP dùng cho tìm node. Nếu bật HTTPS thì HTTP nằm trong TLS, TLS sử dụng TCP. Chương trình không tự tạo SYN hay ACK.

**Chuyển người trình bày:** “Em vừa giới thiệu kiến trúc và vai trò giao thức. Sau đây Huy giải thích cách các kết nối và bản tin thực sự hoạt động.”

Bản 15 phút: dùng đoạn đầy đủ tương ứng từng slide trong tài liệu lời thuyết trình, không đọc thêm cả đoạn ngắn. Khi tập, người nghe phải chỉ ra được một lần người nói dẫn từ giao thức sang đúng method.

## Dương Gia Huy

**Slide phụ trách:** 8–13.

**Thời lượng tổng:** 151 giây ở phương án 10 phút; 245 giây ở phương án 15 phút, đã gồm phần demo của mình.

**Kiến thức cần học:** SYN/SYN-ACK/ACK, HTTP request/response, nonce UDP, TLS/mTLS và hash; phân biệt xác thực với toàn vẹn.

**File Java cần đọc:** Wire.java, PeerDiscovery.java, TlsSettings.java, Manifest.java.

**Method cần hiểu:** Wire.Client.get/get; PeerDiscovery.listen/find; TlsSettings.load; Manifest.create/hash/hashFile/length.

**Demo cần thực hiện:** Đọc request/response hoặc log khi cần, kiểm Get-FileHash độc lập và giải thích ảnh HTTPS không chứng minh mTLS.

**Câu phản biện cần chuẩn bị:** Câu 3,6,7,8,9,11,13,22,23,24.

### Lời thoại có thể dùng để tập bản 10 phút

**Slide 8 — TCP và bắt tay kết nối**

> Với một kết nối TCP mới, client gửi SYN có seq bằng x. Server trả SYN-ACK với seq bằng y, ack bằng x cộng một. Client gửi ACK với ack bằng y cộng một. SYN tiêu thụ một số thứ tự. Hệ điều hành thực hiện các bước này.

**Slide 9 — HTTP trên TCP**

> Ví dụ R gửi GET tới /peer/chunk kèm ID tệp và chỉ số khối. LanNode kiểm tham số rồi trả byte nếu khối tồn tại. Wire chỉ chấp nhận HTTP 200, đọc có giới hạn và đóng tài nguyên. Timeout kết nối là hai giây, đọc là sáu giây mỗi lần chờ.

**Slide 10 — UDP discovery**

> R gửi gói LANFILE-DISCOVER/1 kèm nonce tới loopback và các địa chỉ broadcast IPv4 trên cổng đã chọn. Node nghe trả nonce, cổng và mã instance. R kiểm phản hồi, loại chính mình và gộp địa chỉ trước khi người dùng lưu nguồn.

**Slide 11 — HTTP API và dữ liệu**

> API peer tách danh mục, manifest, availability và chunk. Danh mục cho biết có tệp nào; manifest mô tả nội dung cần nhận; availability là ảnh chụp các khối nguồn hiện có; chunk mới là dữ liệu. Header hash không thay cho việc tự băm body.

**Slide 12 — HTTPS TLS và mTLS**

> Khi bật HTTPS, SSLContext của từng node được tạo từ keystore và truststore. Client kiểm tra chứng thư được tin cậy và có hostname phù hợp. mTLS bổ sung yêu cầu chứng thư client. Khóa riêng và mật khẩu không được đưa vào repository.

**Slide 13 — Manifest chunk và SHA-256**

> Manifest chứa ID SHA-256 toàn nội dung, tên, kích thước, kích thước khối và hash từng khối. Với 10 MiB, ta có mười khối 1 MiB, chỉ số không đến chín. DownloadJob xác minh từng khối rồi kiểm toàn tệp sau ghép.

**Chuyển người trình bày:** “Các giao thức đã đưa byte và metadata đến máy nhận. Tú sẽ trình bày cách chọn khối, tải song song và phục hồi.”

Bản 15 phút: dùng đoạn đầy đủ tương ứng từng slide trong tài liệu lời thuyết trình, không đọc thêm cả đoạn ngắn. Khi tập, người nghe phải chỉ ra được một lần người nói dẫn từ giao thức sang đúng method.

## Nguyễn Chí Tú

**Slide phụ trách:** 14–16.

**Thời lượng tổng:** 128 giây ở phương án 10 phút; 182 giây ở phương án 15 phút, đã gồm phần demo của mình.

**Kiến thức cần học:** Chọn khối/nguồn, song song có giới hạn, retry/failover, WAITING, checkpoint và resume; TCP không giữ tiến độ tác vụ.

**File Java cần đọc:** ChunkPlanner.java, DownloadJob.java, TransferPolicy.java, BandwidthLimiter.java.

**Method cần hiểu:** ChunkPlanner.refresh/fallback/order/candidates; DownloadJob.run/fetchObserved/checkpoint/validateSaved/assemble; TransferPolicy.update.

**Demo cần thực hiện:** StopA, StopB, StartB; đợi trạng thái đúng; Pause, RestartR rồi Resume. Tập riêng lịch tải với A một phần.

**Câu phản biện cần chuẩn bị:** Câu 14,15,16,18,28,31,33,34,38,43,44.

### Lời thoại có thể dùng để tập bản 10 phút

**Slide 14 — Thuật toán tải đa nguồn**

> Project mới mặc định rarest-first, không giới hạn tốc độ. Demo cố ý dùng round-robin và 1024 KiB/s để dễ quan sát. Round-robin giữ thứ tự khối thiếu và xoay nguồn; rarest-first hỏi availability, ưu tiên khối ít bản sao đã biết rồi xoay các nguồn phù hợp.

**Slide 15 — Luồng dữ liệu**

> R lấy manifest, lập danh sách khối thiếu và chọn nguồn. Worker gọi Wire lấy body, kiểm độ dài và hash, rồi atomicWrite xuống đĩa. Sau mỗi đợt có checkpoint. Khi đủ khối, chương trình ghép theo chỉ số, kiểm SHA-256 toàn tệp rồi mới công bố hoàn tất.

**Slide 16 — Mất kết nối và phục hồi**

> Nếu request lỗi hoặc hash sai, worker thử ứng viên tiếp theo cho cùng khối. Nếu một lượt không tăng số khối tốt, phiên vào WAITING và thử lại sau hai giây. Restart R sẽ kiểm lại khối trên đĩa và chờ người dùng Tiếp tục.

**Chuyển người trình bày:** “Từ cơ chế chọn khối và phục hồi, Vũ sẽ chỉ minh chứng thực tế và giới hạn của kết quả kiểm tra.”

Bản 15 phút: dùng đoạn đầy đủ tương ứng từng slide trong tài liệu lời thuyết trình, không đọc thêm cả đoạn ngắn. Khi tập, người nghe phải chỉ ra được một lần người nói dẫn từ giao thức sang đúng method.

## Nguyễn Dương Trường Vũ

**Slide phụ trách:** 17–22.

**Thời lượng tổng:** 153 giây ở phương án 10 phút; 239 giây ở phương án 15 phút, đã gồm phần demo của mình.

**Kiến thức cần học:** Chứng minh hai nguồn bằng byte hợp lệ, diễn giải trạng thái mạng, phân biệt log ứng dụng/PCAP và loopback/LAN; đọc số đo đúng đơn vị.

**File Java cần đọc:** LanNode.java, DownloadJob.java, Benchmark.java, BandwidthLimiter.java.

**Method cần hiểu:** LanNode.networkSnapshot/handlePeer/evidence; DownloadJob.json/chunkBins; Benchmark.run/trial/summary; BandwidthLimiter.acquire.

**Demo cần thực hiện:** Điều phối tab R, bấm tải và chỉ đóng góp/chunk/log, giữ thời gian, xử lý demo lỗi. Trả lời tại sao cap ảnh cũ khác demo live.

**Câu phản biện cần chuẩn bị:** Câu 17,25,35,39,40,41,45.

### Lời thoại có thể dùng để tập bản 10 phút

**Slide 17 — Demo và quan sát mạng**

> Bây giờ nhóm chuyển sang R. Đầu tiên, xin thầy cô xem cả A và B đều có byte hợp lệ. Nhóm sẽ ngắt A, rồi ngắt B để quan sát Chờ nguồn; mở lại B, tạm dừng và restart R để kiểm tra khôi phục.

**Slide 18 — Kiểm thử hiện tại**

> Phiên bản đã đạt 342 assertion trong bảy chương trình kiểm thử. Có truyền HTTP, UDP, HTTPS/mTLS, lỗi nguồn, phục hồi và các hồi quy. Nhóm cũng clean build bản sao chỉ chứa file repository và khởi động JAR bằng Java 21.

**Slide 19 — Thực nghiệm loopback và giới hạn**

> Các số trên slide là median từ ba lượt cho A, B và A+B, dùng mẫu 3 MiB cộng 17 byte trên cùng máy. Tất cả chín lượt đã kiểm hash. Đây là thực nghiệm loopback, không đủ để kết luận tốc độ mạng LAN hoặc tăng tốc gấp đôi.

**Slide 20 — Phân công và timeline đề xuất**

> Bảng phân công trên slide là phương án kỹ thuật đề xuất: Toàn phần HTTP/kiến trúc, Huy manifest/hash, Tú tải và phục hồi, Vũ giao diện/demo. Timeline sáu tuần là tương đối, nhóm cần xác nhận theo lịch và đóng góp thực tế.

**Slide 21 — Hạn chế và hướng cuối kỳ**

> Việc cần làm trước là chạy ba máy LAN thật và capture Wireshark của chính ứng dụng. Sau đó mới đo nút thắt thực tế và cân nhắc quota, heartbeat hoặc lưu nguồn gốc khối bền vững. Đây là hướng phát triển, chưa phải chức năng đã hoàn thành.

**Slide 22 — Thảo luận**

> Nhóm xin kết thúc bằng ba điểm: TCP giữ luồng byte, checkpoint giữ tiến độ tác vụ; hash kiểm nội dung còn TLS bảo vệ và xác thực kết nối; tải đa nguồn phải chứng minh bằng đóng góp dữ liệu thật. Nhóm xin nhận câu hỏi của thầy cô.

**Chuyển người trình bày:** “Nhóm xin nhận câu hỏi; với nội dung chưa kiểm chứng, nhóm sẽ nói rõ phạm vi và mở đúng bằng chứng.”

Bản 15 phút: dùng đoạn đầy đủ tương ứng từng slide trong tài liệu lời thuyết trình, không đọc thêm cả đoạn ngắn. Khi tập, người nghe phải chỉ ra được một lần người nói dẫn từ giao thức sang đúng method.

## Cách tập nhóm

1. Vòng một: mỗi người giải thích phần mình bằng sơ đồ, không nhìn lời thoại.
2. Vòng hai: đổi vai hỏi đáp. Toàn hỏi Tú vì sao TCP chưa đủ resume; Huy hỏi Vũ bằng chứng đa nguồn; Tú hỏi Huy mTLS; Vũ hỏi Toàn nonce và giới hạn localhost.
3. Vòng ba: chạy đúng ngân sách 10 phút, quay video/ghi thời gian nếu nhóm đồng ý. Không tự coi đó là số liệu đóng góp.
4. Vòng bốn: một người gây lỗi bằng StopA/StopB, người còn lại phải giải thích điều đang thấy trước khi thao tác tiếp.
5. Khi chưa biết: nói “Phần này nhóm chưa kiểm chứng trực tiếp; trong code hiện tại là … và nhóm sẽ kiểm bằng …”. Không ứng biến thành kết quả thực nghiệm.

**Ngưỡng sẵn sàng của từng người:** giải thích được đường đi UDP/HTTP/TCP, một chunk từ request đến đĩa, hash so với TLS, một tình huống mất nguồn, và giới hạn của phép đo loopback. Biết dừng tiến trình demo của mình mà không tắt các ứng dụng khác.
