# Kiến thức lập trình mạng trong hệ thống truyền tệp
Tài liệu giải thích cơ chế và vị trí áp dụng trong Java. Mặc định HTTP, tùy chọn HTTPS/mTLS. Dashboard quan sát tầng ứng dụng. Các thông số sau là lựa chọn triển khai của nhóm.

## TCP và trách nhiệm từng tầng
TCP thuộc tầng vận chuyển, tương ứng OSI tầng 4 và Transport của TCP/IP. Nó cung cấp luồng byte có thứ tự trong một kết nối. Client mở kết nối bằng SYN, server trả SYN-ACK và client trả ACK. Sequence Number định vị byte, Acknowledgment cho biết vị trí byte tiếp theo được mong đợi. TCP dùng ACK và bộ định thời để truyền lại khi cần. Flow control dựa trên khả năng nhận, congestion control điều chỉnh lượng dữ liệu đang bay theo mạng. Đóng bình thường có FIN/ACK theo hai chiều, RST có thể kết thúc đột ngột.

Hệ điều hành thực hiện TCP/IP, JDK xử lý HTTP/TLS, ứng dụng xử lý manifest, khối và lưu tiến độ. LanNode tạo server, Wire.Client.get mở HttpURLConnection. Node vừa làm client tải vừa làm server phục vụ. Không tự viết SYN/ACK hoặc congestion control. Kết nối HTTP có thể được thư viện tái sử dụng, một GET không nhất thiết có một handshake mới.

Wire.get nhận URL và maxBytes, trả byte[] khi HTTP 200 và không vượt giới hạn. Connect timeout là 2 giây, read timeout là 6 giây mỗi lần chờ đọc, không phải hạn chót toàn phiên. Không tự theo redirect. finally đóng connection. Timeout/HTTP lỗi tạo IOException để thử nguồn khác. Ưu điểm là dùng stack tin cậy có sẵn, hạn chế là TCP không giữ tiến độ sau khi ứng dụng chết. Có thể chứng minh kết nối bằng Wireshark và đối chiếu request với Wire.get. ServerSocket thuần là phương án thay thế nếu cần framing riêng, hiện chưa có lý do phải đổi kiến trúc.

## UDP và discovery
UDP thuộc OSI tầng 4. DatagramSocket gửi/nhận DatagramPacket riêng biệt, không bảo đảm giao hàng hay thứ tự. PeerDiscovery.find dùng socket cổng tạm, setBroadcast(true), gửi tới loopback và broadcast IPv4 của các interface. Node nghe UDP cùng số cổng HTTP/HTTPS. Mặc định tìm 8080–8090, tối đa 32 cổng, receive timeout 150 ms, vòng nhận khoảng 1,2 giây.

Thông điệp thực tế có dạng sau, ngoặc góc là chỗ thay dữ liệu.
~~~text
LANFILE-DISCOVER/1 <nonce32hex>
LANFILE-NODE/1 <nonce32hex> <port> <instance32hex>
LANFILE-NODE/1 <nonce32hex> <port> <instance32hex> https
~~~
find kiểm tra nonce của lượt tìm, instance để gộp trùng, cổng phản hồi và loại self. Nonce giúp ghép phản hồi, không xác thực danh tính. Đầu ra là URL hoặc danh sách rỗng. Không tìm được vẫn nhập IP thủ công. Discovery ngắn phù hợp UDP vì có thể tìm lại. Hạn chế là khác subnet, VLAN, firewall hoặc Wi-Fi isolation có thể chặn broadcast. Kiểm chứng bằng nút Tìm node và capture UDP. Truyền nội dung tệp bằng UDP cần tự bổ sung độ tin cậy, hiện dùng HTTP/TCP.

## HTTP và hợp đồng trao đổi
HTTP thuộc tầng ứng dụng, chạy trên TCP trong project. Request có method, target, header và body khi cần. Response có status, header và body. URL chứa scheme/host/port/path/query.

~~~http
GET /peer/chunk?id=<sha25664hex>&index=0 HTTP/1.1
Host: 127.0.0.1:8081

HTTP/1.1 200 OK
Content-Type: application/octet-stream
X-Chunk-SHA256: <hash-khoi>
Content-Length: <so-byte>

<byte nhi phan>
~~~
Đây là ví dụ cấu trúc, chưa phải capture. HTTP chunked encoding và chunk tệp là hai khái niệm riêng.

| Method | Endpoint | Đầu vào | Đầu ra |
|---|---|---|---|
| GET | / | không | HTML có token, chỉ localhost |
| GET | /peer/index | không | text/plain, ID mỗi dòng |
| GET | /peer/catalog | không | mảng JSON metadata |
| GET | /peer/manifest | id | LANFILE/1 |
| GET | /peer/availability | id, format=bitmap tùy chọn | JSON indices hoặc LANFILE-AVAIL/1 |
| GET | /peer/chunk | id, index | byte và X-Chunk-SHA256 |
| GET | /api/status | không | network, jobs, chunkBins và sourceDetails |
| GET | /api/report | không | JSON môi trường và thống kê |
| POST | /api/settings | downloadLimitKiB, scheduler | lưu chính sách |
| POST | /api/share | path | công bố tệp |
| POST | /api/peers | peers | lưu URL mỗi dòng |
| POST | /api/sharing | id, enabled | bật/ngừng chia sẻ |
| POST | /api/discover | không | files và health |
| POST | /api/discover-peers | ports | tìm UDP, trả URL, không tự lưu |
| POST | /api/download | id | tạo/tiếp tục phiên |
| POST | /api/pause | id | tạm dừng |
| POST | /api/resume | id | tải tiếp |
| POST | /api/cancel | id | hủy bền vững |
| POST | /api/remove | id | xóa phiên đã dừng, giữ tệp hoàn tất |
| POST | /api/cleanup | id | hash tệp cuối rồi dọn chunk |
Peer GET được phục vụ trên LAN. API quản trị yêu cầu loopback, Host localhost/127.0.0.1/[::1] đúng cổng và X-Lan-Token. POST dùng application/x-www-form-urlencoded, body tối đa 16384 byte. Không gửi token cho peer. Endpoint peer không lộ đường dẫn đĩa.

Các mã chính gồm 200 thành công, 400 tham số sai, 403 bị chặn, 404 không có tài nguyên, 405 sai method, 409 nguồn thay đổi, 413 body quá lớn, 500 lỗi xử lý, 503 khi interrupted. Nhánh kiểm tra method/ID có thể chạy trước 404. LanNode.handle phân tuyến, handlePeer phục vụ dữ liệu, Wire.get đọc phản hồi. HTTP dễ kiểm tra bằng công cụ chuẩn, đổi lại có chi phí nhiều request.

## HTTPS TLS và mTLS
HTTPS là HTTP qua TLS trên TCP. TLS nằm giữa HTTP và TCP, khi ánh xạ OSI vào tầng 5/6 chỉ là mô hình giảng dạy gần đúng. Hai phía thương lượng tham số, xác thực chứng thư và tạo khóa phiên. TLS 1.3 dùng trao đổi khóa, chữ ký chứng minh quyền sở hữu private key và khóa đối xứng bảo vệ dữ liệu. Không mô tả TLS 1.3 như gửi nguyên session key bằng RSA.

Chứng thư liên kết danh tính và public key, private key giữ riêng. Keystore PKCS12 có khóa/chứng thư node. Truststore có chứng thư được tin cậy. TLS thông thường xác thực server, mTLS còn yêu cầu chứng thư client. TlsSettings.load nhận store/password, tạo KeyManager, TrustManager rồi SSLContext. LanNode tạo HttpsServer, cho TLS 1.2/1.3, needClientAuth theo cấu hình. Wire giữ kiểm tra hostname và trust, node HTTPS từ chối nguồn HTTP.

Sai mật khẩu/store làm cấu hình thất bại, sai trust/SAN có thể gây SSLHandshakeException. Chứng thư tự ký cần phân phối trust rõ ràng, trình duyệt có thể cảnh báo. Không bỏ kiểm tra trust/hostname.

~~~powershell
powershell -ExecutionPolicy Bypass -File .\setup-tls.ps1 -NodeName report-a
powershell -ExecutionPolicy Bypass -File .\run.ps1 -Port 8443 -Data data-tls-report -TlsKeyStore .tls/report-a/node.p12 -TlsTrustStore .tls/report-a/trusted.p12
~~~
Dùng tên mới nếu thư mục node đã có. Với nhiều node, thêm IP LAN vào SAN qua -IpAddresses, trao đổi node.cer và import vào trusted.p12 bằng keytool -importcert với alias riêng. Dùng -storepass:env LAN_TLS_PASSWORD, không ghi mật khẩu vào báo cáo. Chỉ trao đổi chứng thư công khai. run.ps1 dùng -MutualTls để bật mTLS. Xem TRIEN_KHAI_TIEP.md cho cấu hình nhiều node. SecurityLifecycleTest kiểm chứng HTTPS/mTLS, từ chối trust/hostname sai. Ưu điểm là bảo vệ đường truyền, chi phí là quản lý chứng thư và bắt tay. Dashboard chỉ báo TLS bật khi đang chạy HTTPS.

## Manifest SHA-256 và toàn vẹn
Manifest.create chia tệp thành khối 1 MiB, hash từng khối và toàn nội dung. File ID là SHA-256 toàn tệp. Tên được Base64 UTF-8 để giữ một trường trên một dòng.

~~~text
LANFILE/1
<sha256-toan-tep>
<base64-ten-tep-UTF8>
<size-thap-phan>
1048576
<sha256-khoi-0>
<sha256-khoi-1>
...
~~~
decode kiểm tra ID, tên, giới hạn 100 GiB, chunkSize và số hash. Availability bitmap dùng LANFILE-AVAIL/1, ID, total và Base64 BitSet. Snapshot chỉ gợi ý lập lịch, khối vẫn phải kiểm hash.

fetchObserved kiểm size/hash trước atomicWrite. assemble ghép đúng thứ tự và hash toàn tệp. Sai khối thì bỏ và thử nguồn khác. Đầu vào là byte và manifest, đầu ra là khối hợp lệ hoặc lỗi. Hash phát hiện lệch nội dung với metadata, không mã hóa hay tự xác thực nguồn. Nếu manifest bị thay cùng dữ liệu qua HTTP, hash không bảo đảm nguồn đáng tin. Kiểm chứng bằng nguồn cố tình trả khối sai hoặc Get-FileHash đầu/cuối. Đổi lại phải trả chi phí CPU và I/O.

## Phân tán tải đa nguồn và đồng thời
Mỗi node có thể giữ toàn tệp hoặc khối đã xác minh, không có tracker. UDP/URL là điểm vào. Danh mục gộp theo ID. ChunkPlanner.refresh hỏi availability song song. order ưu tiên khối có ít bản sao đã biết, candidates luân phiên nguồn giữ khối và để nguồn legacy chưa biết availability phía sau. Rarest-first là ảnh chụp cục bộ, không biết toàn bộ mạng.

DownloadJob.run chạy tối đa 4 Callable mỗi đợt bằng invokeAll. Không giao cùng chỉ số cho hai worker trong đợt. Planner được làm mới khi cần, khoảng 2 giây hoặc thay nguồn/chính sách. AtomicBoolean tránh start trùng, synchronized bảo vệ done và snapshot, ConcurrentHashMap quản lý job/nguồn. Virtual threads giúp chờ I/O, không tự làm CPU/đĩa nhanh hơn. Tối đa 4 phiên hoạt động kể cả resume.

BandwidthLimiter là token bucket đồng bộ dùng chung dữ liệu chunk tải vào node, 0 không giới hạn. Không giới hạn upload hoặc toàn NIC. readChunk phục vụ lại khối hợp lệ, sau cleanup có thể đọc từ tệp cuối. SharingPreferences ngừng chia sẻ vẫn giữ dữ liệu. Ưu điểm là nhiều bản sao và failover, hạn chế là NIC/đĩa chung. Đo A/B/A+B cần xác nhận cả hai nguồn đóng góp, không mặc định nhanh gấp đôi.

## Phục hồi khi mất kết nối
Checkpoint gồm manifest, peers, các file chunk và thống kê phụ. Wire.atomicWrite ghi tạm rồi rename, chưa cam kết fsync trước mất điện. validateSaved hash lại chunk lúc mở và resume, loại chunk hỏng. Tệp cuối có size/hash đúng khôi phục COMPLETED. Phiên còn thiếu sau restart ở PAUSED chờ Tiếp tục.

Một nguồn lỗi thì thử ứng viên tiếp theo cùng khối. Không tiến triển thì WAITING, nghỉ 2 giây rồi tìm lại. Nguồn quay lại có thể được phiên còn chạy sử dụng tự động. Pause chờ xử lý đang diễn ra, cancel có marker bền vững, remove chỉ với phiên đã dừng. Thiếu toàn bộ nguồn chứa phần còn thiếu thì chưa thể hoàn tất.

TCP truyền lại segment trong một kết nối. Checkpoint giữ việc đã xong qua nhiều kết nối/lần chạy. Một chunk 1 MiB trải qua nhiều TCP segment và gói IP. Đây là lý do phải có phục hồi tầng ứng dụng. Demo tắt A/B, mở lại B, restart R, sửa chunk thử nghiệm khi node đã dừng rồi kiểm tra rehash.

## Phạm vi số liệu quan sát sau nghiệm thu
chunkBins tối đa 256 ô. Một ô gộp một khoảng chỉ số, tooltip ghi số khối xác minh/đang yêu cầu/khôi phục/lỗi. Nguồn gốc từng chỉ số và trạng thái yêu cầu thuộc tiến trình hiện tại. Khối từ đĩa có màu phục hồi, không đoán nguồn ban đầu.

downloadedBytes và sourceBytes là tổng byte hợp lệ của các lần ghi thành công, có thể gồm tải lại khối từng bị hỏng. received chỉ đếm khối hợp lệ hiện có. Retry đếm yêu cầu lại chỉ số có trong bitmap attempted được lưu, failover đếm lần thử nguồn kế tiếp sau lỗi cùng khối. Số liệu này thuộc ứng dụng, không phải TCP retransmission. Thời gian active không cộng downtime giữa các lần chạy.

Checkpoint vẫn format nền 1, telemetryVersion 2 bổ sung thống kê mới. Legacy history không có byte nguồn được ghi legacy-partial. Lỗi telemetry riêng không làm mất thống kê nền hoặc dữ liệu. Lịch sử hỏng có reset-after-invalid. Nếu phát hiện tổng byte lịch sử thấp hơn dữ liệu đã xác minh, checkpoint-gap ghi rõ. Không cam kết phát hiện mọi khoảng thiếu sau crash, không có transaction/fsync chung giữa chunk và thống kê.

sourceDetails có bytes/failures tích lũy, processBytes/processFailures riêng lần chạy và observedAt cho trạng thái gần nhất. UI tổng hợp nhiều phiên theo observedAt, ưu tiên yêu cầu đang chờ. Sau restart trạng thái là UNKNOWN cho tới yêu cầu mới. RESPONDED không bảo đảm peer vẫn online. Chưa có heartbeat hoặc đo tốc độ tức thời từng nguồn. Tốc độ UI ghi trung bình phiên, vì vậy ở WAITING trung bình có thể vẫn khác 0.

Nhật ký mới dùng Instant UTC và UI sắp theo timestamp. Log cũ chỉ có giờ được giữ nhưng thiếu ngày để sắp hoàn toàn. Log vẫn giới hạn 25 dòng/phiên và 60 dòng/node, poll 1,2 giây có thể bỏ lỡ trạng thái ngắn. Xuất snapshot ngay khi cần bằng chứng.

## Nguồn tham khảo
- [TCP RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html)
- [UDP RFC 768](https://www.rfc-editor.org/rfc/rfc768.html)
- [HTTP RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html)
- [TLS RFC 8446](https://www.rfc-editor.org/rfc/rfc8446.html)
- [Java HttpURLConnection](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/HttpURLConnection.html)
- [Java DatagramSocket](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/DatagramSocket.html)
Mô tả tham số, endpoint và thuật toán dựa trên source của project.

## Giới hạn phản hồi peer đồng thời
LanNode dùng semaphore16 cho các phản hồi peer đang xử lý, đầy thì trả503 và giải phóng permit trong finally. API localhost không dùng chung budget này. Đây là lựa chọn kiểm soát phần bộ nhớ phản hồi byte[], không phải cam kết chống mọi kiểu DoS hoặc timeout ghi cho client chậm.
