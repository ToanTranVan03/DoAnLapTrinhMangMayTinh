# Thực nghiệm nhiều node trên một laptop

Nhóm 1 đã chạy 25 kịch bản trên Windows ngày 15/12/2026. Cả 25 đạt tiêu chí chức năng. Ở cấu hình lớn nhất, năm máy nhận chạy đồng thời với năm nguồn. Mỗi máy nhận lưu riêng một tệp 8 MiB và xác minh đúng SHA-256.

| Hạng mục | Kết quả | Ý nghĩa khi bảo vệ |
|---|---|---|
| T01–T08 | 17/17 tệp đúng | Năm phiên nhận cùng hoạt động ở T08. |
| T09–T19 | 11/11 ca đạt | Giữ tiến độ, phân biệt chờ nguồn và tạm dừng. |
| T20–T25 | 6/6 ca đạt | Phát hiện khối lỗi và kiểm tra lại tệp đầu ra. |
| Hai thuật toán | 18 lượt chính | Sáu lượt thăm dò tách khỏi trung bình. |
| Hồi quy | 352/352 | Bảy bộ kiểm tra trên bản dựng riêng. |

![05-ket-qua](images/nhieu-node/05-ket-qua.png)

### Phạm vi có thể khẳng định

Các JVM trao đổi qua địa chỉ 127.0.0.1, dùng chung CPU, bộ nhớ và ổ đĩa. Thí nghiệm kiểm tra hành vi phần mềm khi nhiều tiến trình cùng chạy. Chưa đo băng thông LAN vật lý, ảnh hưởng của Wi-Fi hay độ trễ giữa hai máy.

Điểm đáng trình bày nhất là khả năng giữ khối sau khi mở lại R và chọn khối hiếm trước. Với một nguồn chỉ có một phần tệp, Rarest-first tránh được sáu lượt thử lại trong ba lần chạy. Chênh lệch thời gian nhỏ và tùy kịch bản.

### Cách đọc số liệu

Một ca có thể gồm nhiều tệp hoặc nhiều máy nhận. Bảng kết quả chi tiết có 43 đầu ra của T01–T25 và một tệp HTTPS. Cả 44 đều khớp hash. Các lượt so sánh thuật toán được ghi riêng. PASS yêu cầu đạt mục tiêu của ca và kiểm tra lại tệp trên đĩa.

## Quy mô và thông lượng truyền

Mỗi nguồn có cùng tệp tạo bằng hạt giống 32. Mỗi máy nhận giới hạn 8 MiB/s, dùng Round-robin và tối đa bốn khối mỗi đợt. Đo từ lúc phát lệnh tải đến khi quan sát tất cả máy nhận đã hoàn thành. Không tính khởi động JVM.

| Ca | Gửi × nhận | TCP | MiB | Giây | MiB/s | Khối trên mỗi R |
|---|---|---|---|---|---|---|
| T01 | 1 × 1 | 4 | 8 | 1,472 | 5,436 | A=8 |
| T02 | 2 × 1 | 4 | 8 | 1,501 | 5,328 | A=4 B=4 |
| T03 | 3 × 1 | 5 | 8 | 1,494 | 5,353 | A=3 B=3 C=2 |
| T04 | 5 × 1 | 5 | 8 | 1,510 | 5,297 | A=2 B=2 C=2 D=1 E=1 |
| T05 | 2 × 2 | 8 | 16 | 1,460 | 10,958 | A=4 B=4 |
| T06 | 2 × 3 | 12 | 24 | 1,553 | 15,457 | A=4 B=4 |
| T07 | 3 × 3 | 15 | 24 | 1,552 | 15,466 | A=3 B=3 C=2 |
| T08 | 5 × 5 | 25 | 40 | 1,663 | 24,057 | A=2 B=2 C=2 D=1 E=1 |

![01-nguon](images/nhieu-node/01-nguon.png)

Một nguồn hoàn tất trong 1,472 giây, năm nguồn trong 1,510 giây. Giới hạn áp dụng chung trên mỗi R. Thêm nguồn không nhân giới hạn này. Chi phí truy vấn và thời điểm đọc trạng thái đều ảnh hưởng đến tệp ngắn.

![02-dong-thoi](images/nhieu-node/02-dong-thoi.png)

TCP là đỉnh số kết nối ESTABLISHED phía nguồn lấy mẫu trên các cổng thử, gồm cả kết nối có thể tái sử dụng. T08 đạt 25 kết nối. Tổng thông lượng bằng tổng MiB chia thời gian của máy chậm nhất. Mỗi cấu hình đo một lượt.

## So sánh cách chọn khối

Mỗi lịch chạy ba lần trong từng tình huống, đổi thứ tự ở cặp thứ hai. Dùng kho mới, tệp 8 MiB, hai nguồn, bốn khối song song và giới hạn tổng 4 MiB/s trên R. RR là Round-robin, RF là Rarest-first. Cột thử lại cộng cả ba lượt.

| Nguồn | Lịch | TB (s) | Trung vị | Min (s) | Max (s) | MiB/s | Thử lại |
|---|---|---|---|---|---|---|---|
| Đủ khối | RR | 2,438 | 2,450 | 2,400 | 2,465 | 3,281 | 0 |
| Đủ khối | RF | 2,487 | 2,491 | 2,446 | 2,523 | 3,218 | 0 |
| Một phần | RR | 2,490 | 2,494 | 2,469 | 2,508 | 3,213 | 6 |
| Một phần | RF | 2,473 | 2,491 | 2,426 | 2,501 | 3,236 | 0 |
| Dừng A | RR | 2,470 | 2,478 | 2,441 | 2,492 | 3,239 | 6 |
| Dừng A | RF | 2,465 | 2,463 | 2,433 | 2,497 | 3,246 | 6 |

![03-thuat-toan](images/nhieu-node/03-thuat-toan.png)

### Thứ tự yêu cầu quan sát được

Nguồn A có khối 0–7. P là một JVM nhận tạm dừng chỉ còn 0–3, được xác minh qua availability. Trong cả ba lượt, bốn yêu cầu đầu của RF thuộc nhóm 4–7. RR bắt đầu bằng 0–3 và sau đó thử lấy 5 và 7 từ P. Hai lần đó phải chuyển sang A.

Thứ tự trong cùng một đợt có thể thay đổi do đa luồng. Cột requests ghi sự kiện REQUEST theo thời gian của ứng dụng, dưới dạng khối@cổng. Đây là thứ tự ghi nhật ký trước khi gọi HTTP. Không suy diễn thứ tự gói trên dây.

### Đánh đổi giữa số lần thử và tốc độ

Mỗi lượt đủ khối chia A/B = 4/4. Khi P có một phần, A/P = 6/2. Khi dừng A ở mốc bốn khối, A/B = 2/6. Cả hai lịch đều có sáu lần thử lại trong ba lượt dừng A. Với nguồn một phần, RF giảm thời gian trung bình khoảng 0,018 giây. Ba mẫu mỗi lịch chưa đủ chứng minh ưu thế tốc độ chung.

Cả 24 lượt khớp SHA-256. Sáu lượt thăm dò dừng A ở mốc 2, 2, 4, 3, 4, 2. Ba lượt lệch mốc dự kiến ban đầu. Giữ cả sáu dòng pilot và đo lại toàn bộ sáu lượt dừng ở mốc 4 cho nhóm main.

## Gián đoạn và phục hồi phiên

T09–T19 dùng giới hạn 2 MiB/s. Bảng ghi số khối trước và sau sự kiện, số còn thiếu ngay sau đó và phân phối cuối. Mọi ca hoàn tất với 8/8 khối. Thời gian toàn ca trong CSV bao gồm cả gián đoạn và mở lại JVM.

| Ca | Sự kiện | Trước → sau | Thiếu | Kết thúc | Thử lại |
|---|---|---|---|---|---|
| T09 | Dừng A | 2 → 3 | 5 | A=2 B=6 | 2 |
| T10 | Dừng A rồi B | 2 → 4 → 6 | 4 rồi 2 | B=3 C=5 | 5 |
| T11 | Hết nguồn, chờ | 2 → 2 | 6 | A=4 B=4 | 12 |
| T12 | Chờ rồi bật B | 2 → 3 → 4 | 5 rồi 4 | A=1 B=7 | 14 |
| T13 | Mở lại R | 2 → 2 | 6 | A=4 B=4 | 2 |
| T14 | Mở R hai lần | 2 → 3, 4 → 4 | 5 rồi 4 | A=4 B=4 | 4 |
| T15 | Mở R khi chờ | 2 → 2 | 6 | A=7 B=1 | 15 |
| T16 | Mở R, chỉ bật B | 4 → 4 | 4 | A=2 B=6 | 10 |
| T17 | Tạm dừng | 2 → 3 | 5 | A=5 B=3 | 1 |
| T18 | Mở tệp đã xong | 8 → 8 | 0 | A=4 B=4 | 0 |
| T19 | Kiểm đếm nguồn | 2 → 2 | 6 | A=4 B=4 | 2 |

![04-phuc-hoi](images/nhieu-node/04-phuc-hoi.png)

T12 tự nhận thêm khối sau 3,758 giây kể từ khi bắt đầu bật B. Khi R khởi động lại trong WAITING, T15 trở về PAUSED và cần nhấn Tiếp tục. T16 giữ A/B = 2/2. Chỉ B được bật lại và cấp bốn khối cuối. T19 giữ nguyên hai khối của B rồi kết thúc 4/4.

T14 tăng từ hai lên ba khối giữa lần đọc và khi dừng. Cả hai khối đã quan sát trước đó còn nguyên. Cột retained đếm giao của hai tập chỉ số có hash đúng. Các lần đọc API và ổ đĩa không đồng thời. T11 có một mẫu API ghi 4 trong khi đĩa đã có 5.

Thời gian mở lại R dao động 0,591–0,650 giây trong bảy lần không phá dữ liệu. Phép đo kết thúc khi đọc được trạng thái, tách khỏi thời gian đến khối tiếp theo sau lệnh Tiếp tục.

## Kiểm tra toàn vẹn và giao thức

### Sáu kịch bản dữ liệu

| Ca | Can thiệp | Quan sát và đối chiếu |
|---|---|---|
| T20 | Đổi một byte | Bản sao còn 2/3 khối hợp lệ. Tải tiếp 6, kết thúc 8/8. |
| T21 | Xóa một khối | Bản sao còn 1/2 khối hợp lệ. Tải tiếp 7, kết thúc 8/8. |
| T22 | Cùng tên, khác nội dung | Hai SHA-256 và hai tệp đầu ra có tiền tố khác nhau. |
| T23 | Cùng nội dung, khác tên | Một ID trong danh mục, hai nguồn, một đầu ra đúng. |
| T24 | Sáu kích thước biên | 0, 1, 1.048.575, 1.048.576, 1.048.577 và 4.194.323 byte lần lượt tạo 0, 1, 1, 1, 2 và 5 khối. |
| T25 | Bốn tệp đồng thời | Quan sát bốn phiên đang chạy trên một R. Cả bốn tệp đúng hash. |

T20 và T21 đều ghi chín lượt nhận khối hợp lệ trong lịch sử, gồm một khối đã nhận rồi bị hỏng hoặc bị xóa. DownloadJob kiểm tra lại dữ liệu và giữ bộ đếm đóng góp tích lũy. Không cộng các lượt truyền lại để suy ra số khối duy nhất đang có trên đĩa.

### Gói tin trong phạm vi thử nghiệm

TShark đọc bản bắt loopback 7.616 byte. Bộ lọc chỉ cho phép TCP 21211 và UDP 21211–21213 giữa các địa chỉ 127.0.0.1. Sáu khung đầu cho thấy ba cặp hỏi đáp UDP. Trình thử gửi trực tiếp đến ba cổng và kiểm tra nonce, cổng trả lời cùng ba mã phiên khác nhau. Chưa thử broadcast qua mạng vật lý.

| Khung | Bằng chứng | Kết quả |
|---|---|---|
| 7–9 | SYN, SYN/ACK, ACK | Bắt tay TCP trên luồng 0 |
| 10/14 và 23/27 | GET index và manifest | HTTP 200, lần lượt 64 và 163 byte |
| 36/40 và 49/53 | GET availability và chunk | HTTP 200, lần lượt 96 và 1 byte |

### Xác thực hai chiều

Dùng bản sao setup-tls.ps1 tạo hai danh tính tạm S và X tin cậy lẫn nhau. Phiên kiểm tra đến S thương lượng TLS 1.3. Không có chứng thư khách, máy chủ từ chối với cảnh báo BAD_CERTIFICATE. Với mTLS, X tải đủ 8 MiB từ S trong 2,642 giây và tệp khớp SHA-256. Không dùng kho cá nhân hoặc thay đổi danh sách tin cậy của Windows.

CSV khung gói chỉ giữ trường kỹ thuật đã chọn. Đã dọn bản bắt và kho khóa tạm. Không có dữ liệu giải mã TLS trong báo cáo.

## Điều kiện đo và cách kiểm chứng

| Thành phần | Điều kiện thực tế |
|---|---|
| Máy thử | Intel Core i5-14400F, 10 nhân và 16 luồng. Windows có 15,78 GiB RAM sử dụng được, còn 4,12 GiB lúc kiểm tra. Ổ D còn 15,13 GiB. |
| Công cụ | JDK 22.0.2, biên dịch release 21. Maven 3.9.6 đi kèm NetBeans 22. Wireshark và TShark 5.0.0, Npcap đang chạy. |
| Tiến trình | JVM riêng, heap 16–128 MiB, ActiveProcessorCount=2. Trước JVM thứ mười còn 3.811 MiB RAM. Không đo CPU hay RSS theo ca. |
| Kho và cổng | Nguồn A–E dùng 21081–21085, P dùng 21086. R1–R5 dùng 21101–21105. TLS dùng 21201–21202. Kho, cấu hình, log và checkpoint tách theo tiến trình. |
| Ảo hóa | Chỉ thấy docker-desktop trong WSL2 và đang dừng. Không truy vấn được danh sách Hyper-V. Chưa có môi trường mạng ảo độc lập sẵn sàng. |

### Bộ kiểm thử tự động

Chạy build.ps1 -Test trên bản sao nguồn. Bảy bộ Integration, NetworkExtension, SecurityLifecycle, TransferOptimization, Deployment, Observability và AcceptanceRegression lần lượt đạt 35, 55, 47, 66, 59, 20 và 70 phép kiểm tra. Tổng 352/352. Cảnh báo đọc giá trị broken xuất hiện trong ca cố ý làm hỏng thống kê.

### Kiểm tra tệp và số liệu

Trình thử dùng đồng hồ đơn điệu, đọc trạng thái định kỳ và băm lại từng khối theo manifest. Sau đó băm độc lập toàn tệp bằng Python, so với SHA-256 ban đầu. Mẫu 8 MiB có mã dưới đây.

33e79c9fefcb549580b143d6fdb414e3b2092015ddabcf7ddb9fde2505f36623

Thử nhanh bằng lệnh .\multi-node.ps1 quick tại gốc dự án. Đối chiếu hai cột expected và actual, cột valid với chunks và trạng thái COMPLETED. Dùng PHUC_HOI_NHIEU_NODE.csv để phân biệt thời điểm mở phiên với thời điểm tải thêm khối.

### Trước khi báo cáo

Dùng thử nghiệm F6 128 MiB đã xác nhận làm bằng chứng riêng. Không dùng lại ID đã hoàn tất để minh họa tải mới. Kiểm tra máy chiếu, chạy thử lệnh demo và bấm giờ. Chỉ trình bày kết quả loopback khi chưa có phép đo trên các máy vật lý.

## Dữ liệu và mã tái hiện

[GIAO_THUC_NHIEU_NODE](GIAO_THUC_NHIEU_NODE.csv) · [KET_QUA_KIEM_THU_NHIEU_NODE](KET_QUA_KIEM_THU_NHIEU_NODE.csv) · [KHUNG_GOI_NHIEU_NODE](KHUNG_GOI_NHIEU_NODE.csv) · [MA_TRAN_NHIEU_NODE](MA_TRAN_NHIEU_NODE.csv) · [PHUC_HOI_NHIEU_NODE](PHUC_HOI_NHIEU_NODE.csv) · [SO_SANH_THUAT_TOAN](SO_SANH_THUAT_TOAN.csv) · [THONG_KE_THUAT_TOAN](THONG_KE_THUAT_TOAN.csv)

[Hướng dẫn](HUONG_DAN_DEMO_NHIEU_NODE.md) · [Đánh giá](DANH_GIA_SAN_SANG_BAO_CAO.md) · [Script](../multi-node.py) · [DownloadJob](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) · [ChunkPlanner](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java) · [F6](THUC_NGHIEM_NETBEANS_F6.md)
