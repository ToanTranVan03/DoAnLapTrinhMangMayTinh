# Đọc bằng chứng từ gói tin tới mã Java

Quy ước U/M/F và cổng từng lượt ở [mục lục](README.md). Tất cả IP nguồn và đích dưới đây là 127.0.0.1, ngày 15/12/2026 UTC+7.

## U · UDP Discovery

| Frame | Giờ | Cổng gửi | Cổng nhận | Byte frame | Byte payload | Bản tin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 11:12:01.405939 | 60180 | 19381 | 83 | 51 | LANFILE-DISCOVER/1 2a458288c096423ba890cca7c18afc33 |
| 2 | 11:12:01.406055 | 60180 | 19382 | 83 | 51 | LANFILE-DISCOVER/1 2a458288c096423ba890cca7c18afc33 |
| 3 | 11:12:01.413827 | 19381 | 60180 | 118 | 86 | LANFILE-NODE/1 2a458288c096423ba890cca7c18afc33 19381 061b9862be974d919c751f37cfadb686 |
| 4 | 11:12:01.413986 | 19381 | 60180 | 118 | 86 | LANFILE-NODE/1 2a458288c096423ba890cca7c18afc33 19381 061b9862be974d919c751f37cfadb686 |
| 5 | 11:12:01.414401 | 19382 | 60180 | 118 | 86 | LANFILE-NODE/1 2a458288c096423ba890cca7c18afc33 19382 e0f83f62818742809ac94b55222ce06e |
| 6 | 11:12:01.414548 | 19382 | 60180 | 118 | 86 | LANFILE-NODE/1 2a458288c096423ba890cca7c18afc33 19382 e0f83f62818742809ac94b55222ce06e |

[PeerDiscovery.java](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java) · find tạo nonce 32 ký tự hex cho một lượt, socket tạm 60180 gửi hai yêu cầu, listener trả nonce, cổng và instance. Phản hồi 3/4 giống nhau, 5/6 cũng vậy. Không đủ bằng chứng kết luận nguyên nhân trùng. Ứng dụng gộp theo instance và chỉ trả hai nguồn. Nonce ghép phản hồi với lượt tìm hiện tại, không xác thực danh tính. UDP không cần thiết lập kết nối, phù hợp thăm dò nhiều đích trong thời gian ngắn nhưng có thể mất hoặc lặp bản tin. Đây là loopback unicast. Broadcast LAN dùng địa chỉ quảng bá từng interface. [Bảng gốc đã lọc](udp.csv)

## M · Bắt tay TCP trên stream 0

| Frame | Chiều cổng | Seq tương đối | Ack | Flags | Từ SYN |
| --- | --- | --- | --- | --- | --- |
| 1 | 58744 → 19481 | 0 | 0 (không hiệu lực) | 0x0002 SYN | 0 µs |
| 2 | 19481 → 58744 | 0 | 1 | 0x0012 SYN, ACK | 37,3 µs |
| 3 | 58744 → 19481 | 1 | 1 | 0x0010 ACK | 52,7 µs |

R mở kết nối từ cổng tạm và gửi số thứ tự ban đầu. A xác nhận SYN của R rồi gửi SYN riêng. R xác nhận SYN của A. Mỗi SYN chiếm một vị trí trong không gian số thứ tự. 52,7 µs là chênh lệch thời gian capture giữa frame 1 và 3, không phải thời gian tải. Bật Relative sequence numbers trong Wireshark để đọc cùng quy ước.

[Wire.Client.get](../../src/main/java/vn/doan/laptrinhmang/Wire.java) dùng HttpURLConnection, phía [LanNode](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) dùng HttpServer. Hệ điều hành xử lý bắt tay. Stream 0 có GET index ở frame 4, manifest ở 10 và chunk 0 ở 50. R là client dùng cổng tạm thay vì cổng phục vụ 19483. Không mở trình duyệt nguồn trong phiên thu. Điều khiển R trên 19483 bị loại. Phân biệt bằng URI /peer/, Host, User-Agent Java/21.0.9 và nhật ký, không chỉ dựa vào IP.

## M · Các trao đổi HTTP thực tế

H là ID SHA-256 bên dưới. Tất cả ví dụ đi đến Host 127.0.0.1:19481 qua GET. Xem [HTTP CSV](http.csv) để có URI đầy đủ, cổng tạm, User-Agent, Content-Type, Content-Length và từng cặp frame.

| Frame | URI | Status | Content-Type | Byte | Mục đích |
|---|---|---:|---|---:|---|
|4 → 8|/peer/index|200|text/plain, UTF-8|64|Danh sách ID, ở đây có một ID|
|10 → 14|/peer/manifest?id=H|200|text/plain, UTF-8|885|Mô tả tệp, các hash|
|37 → 43|/peer/availability?id=H&format=bitmap|200|text/plain, UTF-8|89|Bitmap các khối sẵn có để xếp lịch|
|50 → 204|/peer/chunk?id=H&index=0|200|application/octet-stream|1048576|Nội dung khối 0|

LanNode.handlePeer xử lý các đường dẫn. LanNode.discover lấy index, remoteManifest lấy mô tả. [ChunkPlanner.refresh](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java) lấy availability trong lịch rarest-first. [DownloadJob.fetchObserved](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) lấy khối. /peer/catalog có nhánh trả JSON trong source nhưng không xuất hiện trong hai lượt này. Không gán frame hoặc status cho endpoint đó.

## Manifest M frame 14

[Manifest.encode/decode](../../src/main/java/vn/doan/laptrinhmang/Manifest.java) dùng LANFILE/1, ID, tên Base64 bGFiMTIuYmlu giải mã thành lab12.bin, kích thước 12582912, khối 1048576, rồi 12 hash. H = **f584e58c7d83b42956ae43a3e650a95e71aa3a13126182bff513fa53bc162e9e**.

| Index | SHA-256 trong manifest trùng tệp khối |
| --- | --- |
| 0 | a5eab3fb0c8a4fd495556e003b57dbb834a823bd66609dcb48f04585f75990ca |
| 1 | 8f9914d709eac154263bfc4aec2a0f0edb58aa8e8843177b81b946d43baf1531 |
| 2 | 0145e327f62f82ca5d2f797d52875ef23e9fa3fed5d912d984a49170683b3bb2 |
| 3 | 413313c6f7329ae74c5a2783fd6d2a5ed93f346a0f4b05d37d688c13a2862815 |
| 4 | e7fbd8dfe16bbcdc41816aacc8edded3a412d5e20b23dafa44ab77176d9fafd3 |
| 5 | 1ef8809279f79f7b35c20227776bf577106616f282539f68a24750da199d08c7 |
| 6 | 456fa530546bb3bc6e5f4697c481a5edf5619d1ae7e1ce4a2908c0ec220abfe0 |
| 7 | e3c966e20ea12f25e385e90b89baabd88e138cd154379c8e74c79fe7b3b0ada9 |
| 8 | b8b278a3c564fbbb045712019cd5b26bfae534f6f74e319c46ddcab87f778e38 |
| 9 | 0fded8c9500ff80d3dbdfaebc2fcab04d1da26432f963724f330ecfbe46d0b30 |
| 10 | 1bd1407691062100ad14b62e3437c77ceab4b07b1c09ed69a52bbe93cf765a85 |
| 11 | 5efc2e9f109562f84862f304adf85e906ff753d2759e1f63ff682f765b6ba6ba |

## Theo dấu khối 0

1. R1 dùng rarest-first. Khi hai nguồn cùng có đủ khối, lịch ưu tiên các chỉ số nhỏ trong nhóm đồng hạng. Nhiều worker nên thứ tự frame không bắt buộc tăng theo chỉ số.
2. Nhật ký chọn A lúc 11:12:37.745792. Frame 50 gửi yêu cầu index=0 trên stream 0.
3. A trả HTTP 200. Wireshark hiển thị thông điệp ghép xong tại 204, tổng 1.048.981 byte TCP tái hợp gồm cả header, phần thân 1.048.576 byte.
4. Trường tcp.segment.count cho biết 26 đoạn tham gia ghép. TCP là luồng byte, ranh giới chunk do ứng dụng đặt. Phân đoạn, gom dữ liệu và offload trên loopback có thể cho kích thước khác mạng vật lý. Không suy ra MTU từ phép chia này.
5. Nhật ký xác minh lúc 11:12:40.558234. Bộ giới hạn tốc độ kiểm soát đọc ở ứng dụng nên thời điểm xác minh có thể muộn hơn thời điểm capture.
6. DownloadJob kiểm độ dài và SHA-256 rồi gọi Wire.atomicWrite cho 0.chunk. validateSaved kiểm lại khi phục hồi, assemble kiểm tệp cuối. Gói tin chứng minh trao đổi HTTP. Trạng thái ghi đĩa, hash thực và checkpoint cần nhật ký và đọc lại tệp.

## Phân biệt khi gặp lỗi

TCP retransmission là gửi lại byte theo sequence trên cùng kết nối. Không thấy cờ phân tích retransmission trong các tệp. Retry của ứng dụng là lần thử tải khối mới, kể cả qua kết nối khác. Failover là chuyển sang nguồn khác khi nguồn cũ lỗi. Checkpoint giữ phần hợp lệ trên đĩa để khởi động lại không phải tải từ đầu. F có RST và FIN thực tế nhưng WAITING là trạng thái của DownloadJob.run, không phải một cờ TCP.
