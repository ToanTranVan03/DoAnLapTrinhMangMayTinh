# Khôi phục phiên tải 128 MiB trên NetBeans 22

**R giữ được 116 khối sau khi khởi động lại.** Khi chỉ bật lại B, máy nhận tải thêm 12 khối và ghép đủ 128 MiB. PowerShell xác nhận hai bản nguồn và tệp nhận có cùng SHA-256.

Người trực tiếp chạy đồ án xác nhận đã dùng F6 khởi động cả ba cấu hình, thao tác trên Web, dừng A rồi B, khởi động lại R, chỉ mở lại B và nhấn Tiếp tục. Sáu ảnh gốc nằm trong thư mục cục bộ `evidence/netbeans-f6`, hai ảnh cuối ở Bo_sung. Các hình dưới đây trích vùng dữ liệu từ ảnh gốc. Việc đối chiếu tệp, mã nguồn và số liệu trên đĩa do Codex thực hiện độc lập. [Phép thử Maven CLI trước đó](progress/PROMPT_30_NETBEANS_F6.md) là một lần chạy riêng.

## 1. Mục tiêu và môi trường

Kiểm tra xem việc dừng JVM nhận khi không còn nguồn có làm mất khối đã xác minh hoặc mất thống kê theo nguồn hay không. Một laptop Windows chạy Apache NetBeans 22, JDK 22 và ba JVM qua loopback 127.0.0.1. Không có số đo phần cứng độc lập cho CPU hoặc đĩa. Cả ba tiến trình dùng cùng máy.

| Vai trò | Profile F6 | HTTP | Thư mục |
|---|---|---|---|
| A | RunSourceA | http://127.0.0.1:8081 | data-netbeans-A/shared |
| B | RunSourceB | http://127.0.0.1:8082 | data-netbeans-B/shared |
| R | RunReceiverR | http://127.0.0.1:8083 | data-netbeans-R/transfers và downloads |

```mermaid
flowchart LR
  UI[Trình duyệt] -->|Điều khiển| R[R cổng 8083]
  R -->|HTTP GET| A[A cổng 8081]
  R -->|HTTP GET| B[B cổng 8082]
  A -->|Khối| R
  B -->|Khối| R
  R -->|Kiểm tra và lưu| K[(transfers)]
  K -->|Ghép theo chỉ số| F[(downloads)]
```

## 2. Nhận diện nguồn và đặt tốc độ

![Ảnh 05. Một tệp có hai nguồn](images/netbeans-f6/05.png)

Ảnh 05 cho thấy một mục sample-128MiB.bin có hai URL. Nhật ký trong ảnh gốc ghi HTTP GET manifest tại cả hai cổng. [LanNode.discover](../src/main/java/vn/doan/laptrinhmang/LanNode.java) dùng danh sách peer và truy vấn HTTP. Cả cấu hình R chuẩn bị từ trước và peers.txt của phiên có hai URL. Không có sự kiện discovery bằng UDP trong phần nhật ký quan sát được. Không xác định được người chạy đã nhập tay, dùng lại danh sách hay bấm Tìm node. Trạng thái UDP sẵn sàng chỉ cho biết dịch vụ có thể sử dụng.

![Ảnh 06. Lịch luân phiên và giới hạn chung](images/netbeans-f6/06.png)

Ảnh 06 khớp settings.properties của R. Lịch round-robin, giới hạn tổng 1024 KiB/s. Tệp 134 217 728 byte chia thành 128 khối, mỗi khối 1 048 576 byte. R xử lý tối đa bốn khối song song mỗi phiên. Tốc độ thực tế còn phụ thuộc thời gian chờ và lỗi.

## 3. Trình tự và kết quả

| Giai đoạn | A | B | Tổng khối | Còn thiếu | Trạng thái |
|---|---:|---:|---:|---:|---|
| Mất cả hai nguồn | 30 | 86 | 116 | 12 | WAITING |
| Mở lại R trong cùng kho | 30 | 86 | 116 | 12 | PAUSED |
| Chỉ bật B rồi nhấn Tiếp tục | 30 | 98 | 128 | 0 | COMPLETED |

![Ảnh 01. R chờ nguồn ở 116 MiB](images/netbeans-f6/01.png)

R đã xác minh 116/128 khối, giao diện hiển thị 90%. A dừng trước, B còn phục vụ cho tới khi bị dừng. Khi một đợt không lấy được khối, DownloadJob.run đợi khoảng hai giây rồi thử lại. Khoảng này chưa gồm thời gian kết nối. Đóng trình duyệt chỉ đóng giao diện điều khiển. Muốn ngắt node phải dừng đúng tiến trình Java.

![Ảnh 02. R tạm dừng sau khi mở lại](images/netbeans-f6/02.png)

Dòng RECOVERY trên ảnh gốc xác nhận đã kiểm tra lại 116 khối khi mở phiên. R đang PAUSED, hiện nút Tiếp tục. Hai số 30 và 86 giữ nguyên. Màu khối khôi phục biểu diễn dữ liệu đọc từ đĩa. Trạng thái quan sát nguồn trong JVM mới có thể trống dù bộ đếm tích lũy vẫn còn.

![Ảnh 03. R hoàn tất khi chỉ B trở lại](images/netbeans-f6/03.png)

B có toàn bộ tệp. Sau khi nhấn Tiếp tục, B tăng đúng 12 khối và A không tăng. Cột số khối, số byte, lưới khối và mã băm nhất quán với việc tái sử dụng 116 khối. Không có bản thu gói tin đầy đủ để đếm độc lập mọi GET của lượt này.

| Nguồn | Trước và sau khi mở R | Tăng | Cuối | Byte hợp lệ | Tỷ lệ cuối | Yêu cầu lỗi |
|---|---:|---:|---:|---:|---:|---:|
| A | 30 | 0 | 30 | 31 457 280 | 23,4% | 374 |
| B | 86 | 12 | 98 | 102 760 448 | 76,6% | 340 |

## 4. Dữ liệu trên đĩa và cách đọc bộ đếm

Trong `data-netbeans-R/transfers/<SHA-256>/`, manifest.txt giữ kích thước và băm từng khối, peers.txt ghi địa chỉ, statistics.properties ghi thống kê. Tệp có tên chỉ số kèm đuôi .chunk chứa chính dữ liệu. [DownloadJob.java](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) kiểm tra qua validateSaved trước khi khôi phục thống kê. Nếu một tệp khối sai độ dài hoặc mã băm, R loại tệp đó và cần lấy lại chỉ số tương ứng trong phiên dở.

commitChunk khóa từng phiên khi ghi. R lưu bộ đếm cũ và dấu chờ chứa ID, chỉ số, nguồn trước khi công bố khối. Sau khi ghi thành công, ứng dụng cộng đóng góp và lưu checkpoint không còn dấu chờ. restorePending đối chiếu dấu chờ với tệp đã xác minh. Cơ chế này xử lý [khoảng trống từng gặp khi dừng đột ngột](BAO_CAO_KHAC_PHUC_RESTART.md). Lượt F6 cho thấy thống kê được bảo toàn, chưa chứng minh máy dừng đúng giữa hai lần ghi. Tệp thống kê cuối ghi recoveryCount=1 và historyCoverage=complete.

| Mốc ảnh | failedRequests | Lỗi A + B | retryRequests | failoverAttempts |
|---|---:|---:|---:|---:|
| 01 | 404 | 216 + 188 | 400 | 216 |
| 02 | 708 | 368 + 340 | 704 | 368 |
| 03 | 714 | 374 + 340 | 714 | 374 |

- **Yêu cầu lỗi.** fetchObserved tăng failedRequests khi việc lấy hay kiểm tra khối phát sinh IOException hoặc IllegalArgumentException. Một chỉ số có thể bị hỏi nhiều lần. Nhật ký cuối có Connection refused ở A, sau đó R nhận khối từ B. Chỉ còn 25 sự kiện nên không thể quy toàn bộ 714 lỗi cho một nguyên nhân hay suy ra số lần dữ liệu từng bị hỏng.
- **Thử lại.** Một yêu cầu tăng retryRequests nếu chỉ số đã có trong attempted. Từ ảnh 02 đến 03, số này tăng 10. Ở mốc PAUSED, 116 khối đã xong và bốn chỉ số 116–119 từng được hỏi. Tám chỉ số cuối còn lại có lần hỏi đầu tiên khi tiếp tục. Như vậy 8 lần đầu cộng 10 lần thử lại phù hợp với 12 lần nhận thành công và 6 lỗi mới.
- **Thử nguồn kế.** failoverAttempts tăng khi thử nguồn khác sau lỗi trong cùng lượt xử lý chỉ số. Số tăng 6 ở giai đoạn cuối. Một lượt chuyển có thể đồng thời là thử lại. Không cộng hai cột. Số lần thử nguồn kế cũng không bảo đảm từng lần đều thành công.
- **Toàn vẹn.** Kiểm tra độc lập trên đĩa cho thấy 128/128 khối khớp SHA-256 trong manifest, không có khối sai còn lưu. TCP retransmission thuộc cơ chế truyền lại của một kết nối. Phục hồi ở đây dùng dữ liệu trên đĩa của ứng dụng sau khi JVM cũ và các kết nối cũ đã kết thúc.

## 5. Kiểm tra độc lập bằng PowerShell

![Ảnh 04. Chỉ ba đường dẫn của phiên NetBeans](images/netbeans-f6/04.png)

Ba dòng đầu trong ảnh 04 thuộc phiên này. Các đường dẫn demo-data phía dưới thuộc những lần chạy khác. Get-FileHash đã được chạy lại trên đúng ba tệp và so đủ 64 ký tự với ảnh. [CSV kết quả](SHA256_NETBEANS_F6.csv).

| Node | Tên tệp | Byte | SHA-256 | Kết quả |
|---|---|---:|---|---|
| A | sample-128MiB.bin | 134217728 | CE2C108F9FD7162B95CC6BA1F8C18AD74FAB5273D9D7D1B7DDE00BB309A4E998 | Khớp |
| B | sample-128MiB.bin | 134217728 | CE2C108F9FD7162B95CC6BA1F8C18AD74FAB5273D9D7D1B7DDE00BB309A4E998 | Khớp |
| R | ce2c108f9fd7-sample-128MiB.bin | 134217728 | CE2C108F9FD7162B95CC6BA1F8C18AD74FAB5273D9D7D1B7DDE00BB309A4E998 | Khớp |

## 6. Bản JSON sau lần mở lại thứ hai

Đối chiếu tệp cục bộ `lan-evidence-2026-12-15T07-44-45-011Z.json` (LANFILE-EVIDENCE/1). Các thời điểm dưới đây dùng giờ UTC+7. JSON có một phiên của R, HTTP 8083, Windows 10 theo Java, amd64, Java 22.0.2. Hai nguồn 8081 và 8082, round-robin và 1024 KiB/s khớp ảnh 05–06. Không có sự kiện UDP để xác định cách lập danh sách peer.

| Thời điểm | Chứng cứ | Ý nghĩa |
|---|---|---|
| 14:23:32 | Ảnh 01, WAITING | 116 khối đúng, hai nguồn đều dừng. |
| 14:25:08 | Ảnh 02, RECOVERY | Lần mở lại thứ nhất với 116 khối. R ở PAUSED, còn thiếu 12. |
| 14:27:19 | Ảnh 03, sự kiện hoàn tất và checkpoint | Đủ 128 khối, recoveryCount lưu trên đĩa bằng 1. |
| 14:44:21 | RECOVERY trong JSON | Lần mở lại thứ hai sau khi hoàn thành, đã xác minh lại 128 khối. |
| 14:44:45 | collectedAt trong JSON | COMPLETED, recoveryCount bằng 2, không chạy lượt tải mới. |

JSON ghi nhận 128 phần tử chunkBins, mỗi phần tử ứng với một chỉ số từ 0 đến 127 và có verified=1, restored=1, failed=0. Khi mở lại, DownloadJob đọc bộ đếm đã lưu rồi tăng recoveryCount trong bộ nhớ nếu có dữ liệu. Khi bản ghép đã đúng băm, ứng dụng cũng có thể đánh dấu toàn bộ chỉ số hoàn tất. Bởi vậy việc kiểm tra riêng 128 tệp khối trên đĩa là đối chứng cần thiết.

**Phân biệt các phạm vi đếm.** Ảnh 03 cho thấy tiến trình vừa hoàn thành đã thử lại 10 lần và thử nguồn kế 6 lần. Trong JSON sau đó, processRetryRequests, processFailoverAttempts và processBytes của từng nguồn đều bằng 0. Cả hai nguồn có trạng thái UNKNOWN vì JVM mới chưa quan sát yêu cầu khối. Các giá trị này không cho biết nguồn còn trực tuyến hay đã dừng. Lịch sử tích lũy vẫn ghi A/B là 30/98, số lỗi 374/340, 714 lần thử lại và 374 lần thử nguồn kế. Không cộng hai lần mở lại thành hai lượt tải.

ID trong JSON khớp đúng thư mục checkpoint, manifest, ảnh 04 và ba kết quả Get-FileHash. Các trường size, received, downloadedBytes cùng bằng 134 217 728. activeMillis là 306 614 ms, averageBytesPerSecond là 437 741 B/s (khoảng 427,5 KiB/s). Đây là trung bình trong thời gian hoạt động của phiên đã có gián đoạn. Bản xuất gốc giữ cục bộ vì có thông tin giao diện mạng của máy.

## 7. Phạm vi và cách lặp lại

Lượt F6 dùng một laptop. Hai lượt 12 MiB là [thực nghiệm Wireshark riêng](wireshark/BAO_CAO_THUC_NGHIEM.md). Lượt F giữ 7 và tải tiếp 5. Đối chứng HTTP, HTTPS, mTLS dùng 4 MiB + 19 byte. Không dùng thời gian các lượt khác điều kiện để xếp hạng thuật toán hoặc kết luận tốc độ LAN.

Làm theo [kịch bản V9](KICH_BAN_DEMO_V9.md). Chọn phiên mới trước khi tải. Giữ đúng kho R khi mở lại, so tiến độ trước và sau rồi mới bật B. Tiêu chí là giữ các khối hợp lệ, tải đủ phần thiếu và khớp băm. Mốc dừng và tỷ lệ nguồn thay đổi theo thời điểm thao tác.
