# Kịch bản thuyết trình V3

Thời lượng đề xuất 10–15 phút, điều chỉnh theo lịch được giảng viên xác nhận. Các thành viên cần tự diễn đạt và đối chiếu đóng góp thật.

## Slide 1 Xây dựng hệ thống truyền tệp
phân tán đa nguồn trong mạng LAN
có khả năng phục hồi
khi mất kết nối

Tên đầy đủ của đề tài là Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối. Giới thiệu bài toán và phạm vi hiện tại.

Điểm chuyển. Chuyển sang Đề tài và thành viên.

## Slide 2 Đề tài và thành viên

Thông tin thành viên theo Excel. Phân công ở phần cuối là đề xuất, cần khớp đóng góp thật.

Điểm chuyển. Chuyển sang Lý do chọn đề tài.

## Slide 3 Lý do chọn đề tài

Phân tích nhu cầu, không tuyên bố mọi ứng dụng một nguồn đều không hỗ trợ resume.

Điểm chuyển. Chuyển sang Bài toán và phạm vi.

## Slide 4 Bài toán và phạm vi

Tốc độ cải thiện cần đo. Bản hiện tại chưa xác nhận LAN nhiều máy vật lý hoặc WAN.

Điểm chuyển. Chuyển sang Chức năng và giao diện.

## Slide 5 Chức năng và giao diện

Mở UI một phút. Lưới tối đa 256 ô. Tỷ lệ byte nguồn thuộc tiến trình hiện tại, tốc độ là trung bình phiên.

Điểm chuyển. Chuyển sang Kiến trúc node ngang hàng.

## Slide 6 Kiến trúc node ngang hàng

Không có tracker trung tâm. UI quản trị mở tại localhost từng máy. Nguồn tham chiếu LanNode, DownloadJob.

Điểm chuyển. Chuyển sang Công nghệ và mô hình TCP IP.

## Slide 7 Công nghệ và mô hình TCP IP

OSI tầng 4 tương ứng TCP/UDP, tầng 3 IP, các tầng dưới Ethernet/Wi-Fi. JDK/OS quản lý phần truyền vận. Xem KIEN_THUC_LAP_TRINH_MANG.md.

Điểm chuyển. Chuyển sang TCP và bắt tay kết nối.

## Slide 8 TCP và bắt tay kết nối

Sơ đồ minh họa. TCP giữ độ tin cậy trong kết nối, không lưu tiến độ tệp sau restart. Nguồn https://www.rfc-editor.org/rfc/rfc9293.html

Điểm chuyển. Chuyển sang HTTP trên TCP.

## Slide 9 HTTP trên TCP

Không tự theo redirect. HTTP không đồng nghĩa TCP. Một request có thể tái sử dụng kết nối. Nguồn Java HttpURLConnection và source Wire.get.

Điểm chuyển. Chuyển sang UDP discovery.

## Slide 10 UDP discovery

LANFILE-DISCOVER/1 nonce, LANFILE-NODE/1 nonce port instance [https]. Nonce không xác thực peer. Tìm 8080–8090 mặc định, tối đa 32 cổng. Nguồn PeerDiscovery, RFC768.

Điểm chuyển. Chuyển sang HTTP API và dữ liệu.

## Slide 11 HTTP API và dữ liệu

Tất cả peer endpoint dùng GET. /api/* quản trị yêu cầu loopback, Host và token. Toàn bộ 20 route/method trong tài liệu kiến thức mạng, gồm /.

Điểm chuyển. Chuyển sang HTTPS TLS và mTLS.

## Slide 12 HTTPS TLS và mTLS

Mặc định HTTP, HTTPS là chế độ tùy chọn đã có kiểm thử. TLS 1.2/1.3 được cho phép. Minh họa TLS1.3 giản lược, trao đổi khóa tạo bí mật chung, mã hóa đối xứng bảo vệ phiên. Nguồn RFC8446 và TlsSettings.

Điểm chuyển. Chuyển sang Manifest chunk và SHA-256.

## Slide 13 Manifest chunk và SHA-256

Manifest LANFILE/1 có ID, tên Base64 UTF8, size, chunkSize, hashes. Chunk 1MiB khác TCP segment. Hash phát hiện sai với manifest, không tự xác thực nguồn.

Điểm chuyển. Chuyển sang Thuật toán tải đa nguồn.

## Slide 14 Thuật toán tải đa nguồn

ChunkPlanner.refresh/order/candidates. Snapshot có thể cũ, legacy fallback vẫn hash. Không cam kết đây là scheduler tối ưu toàn cục.

Điểm chuyển. Chuyển sang Luồng dữ liệu.

## Slide 15 Luồng dữ liệu

Giải thích dữ liệu vào/ra mỗi bước. atomicWrite dùng file tạm/rename, chưa cam kết fsync trước mất điện.

Điểm chuyển. Chuyển sang Mất kết nối và phục hồi.

## Slide 16 Mất kết nối và phục hồi

Khoảng chờ 2 giây sau lượt không tiến triển, thời gian phát hiện phụ thuộc timeout. Mở lại receiver thiếu dữ liệu ở PAUSED. Phân biệt TCP retry và checkpoint.

Điểm chuyển. Chuyển sang Demo và quan sát mạng.

## Slide 17 Demo và quan sát mạng

Demo tách lượt khi cần. Đặt cap để đủ thời gian thao tác. Log không quan sát SYN/ACK. Tham khảo KICH_BAN_DEMO.md.

Điểm chuyển. Chuyển sang Kiểm thử hiện tại.

## Slide 18 Kiểm thử hiện tại

Ban đầu 262. Assertion là điều kiện kiểm tra, không phải 282 test case. Các suite dùng socket thật trên cùng máy và fault injection. Benchmark có trial cố ý FAIL nhưng suite kiểm đúng kết quả lỗi.

Điểm chuyển. Chuyển sang Thực nghiệm và giới hạn.

## Slide 19 Thực nghiệm và giới hạn

Benchmark code đã có. Không mặc định đa nguồn nhanh hơn. Máy chưa có Wireshark, có hướng dẫn capture. Dữ liệu benchmark mới xem tổng kết, không tự ghi số hiệu năng chưa đo.

Điểm chuyển. Chuyển sang Phân công và timeline đề xuất.

## Slide 20 Phân công và timeline đề xuất

Tuần1 phân tích,2 một nguồn,3 đa nguồn,4 phục hồi/giữa kỳ,5 LAN/đo,6 hoàn thiện. Không phải ngày báo cáo chính thức hay bằng chứng đóng góp thật.

Điểm chuyển. Chuyển sang Hạn chế và hướng cuối kỳ.

## Slide 21 Hạn chế và hướng cuối kỳ

Giới hạn hiện tại 16 nguồn,4 phiên,4 worker,100GiB/tệp. TLS có rồi, cuối kỳ ưu tiên đánh giá/hoàn thiện chứ không ghi TLS chưa triển khai.

Điểm chuyển. Chuyển sang Thảo luận.

## Slide 22 Thảo luận

Chuẩn bị thêm 42 câu hỏi trong CAU_HOI_PHAN_BIEN.md. Tham khảo RFC9293,768,9110,8446, tài liệu Java và mã nguồn. AI hỗ trợ phác giao diện/phát triển, không chạy trong luồng truyền tệp.

Điểm chuyển. Mời giảng viên và các bạn đặt câu hỏi.