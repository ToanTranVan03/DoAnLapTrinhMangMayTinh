# Kịch bản giữa kỳ và câu hỏi

## Chuẩn bị trước buổi trình bày

Build và chạy test theo README. Khởi chạy hai nguồn và một máy nhận. Kiểm tra các máy cùng mạng, cổng và quyền Firewall Private. Chuẩn bị một tệp mẫu không nhạy cảm đủ lớn để nhìn thấy tiến độ. Hai nguồn cần có cùng nội dung. Mỗi node dùng thư mục dữ liệu riêng. Mở sẵn UI localhost và thư mục downloads của máy nhận. Chạy thử LAN thật trước giờ báo cáo; kiểm thử loopback không chứng minh điều kiện Wi-Fi của lớp.

## Thuyết trình 10–12 phút đề xuất

| Thời lượng | Nội dung | Minh chứng |
|---|---|---|
| 1 phút | Tên đề tài, vấn đề cần giải quyết | Slide tên/lý do |
| 2 phút | Thành viên, mục tiêu, kiến trúc | Phân công đề xuất và sơ đồ |
| 3 phút | Chunk, HTTP/TCP, SHA-256, phục hồi | Luồng dữ liệu, trạng thái, HTTPS |
| 3 phút | Demo đa nguồn và rớt kết nối | UI, nhật ký, tệp đích |
| 1–3 phút | Timeline, giới hạn, hỏi đáp | Kế hoạch và câu hỏi |

## Demo A — nhiều nguồn

1. Công bố cùng tệp ở nguồn A và B.
2. Ở máy nhận lưu hai URL, tìm tệp. Chỉ ra một ID có hai nguồn.
3. Bắt đầu tải. Mở nhật ký và chỉ ra khối từ cả hai nguồn.
4. Khi hoàn tất, kiểm tra kích thước và hash so với bản gốc:

   ```powershell
   Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\duong-dan\tep-goc.bin'
   Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\DoAnLapTrinhMang\demo-data\receiver\downloads\idprefix-tep-goc.bin'
   ```

   Thay cả hai đường dẫn bằng đường dẫn thật, không dùng nguyên ví dụ. Hash phải giống nhau.

## Demo B — mất một nguồn

Chọn tệp chưa hoàn tất hoặc tệp mới. Tắt node A trong lúc tải. Chỉ ra lỗi nguồn A và các khối nhận từ B. Tệp vẫn hoàn tất nếu B còn cung cấp toàn bộ khối. Nêu rõ mất kết nối có thể cần hết timeout mới được phát hiện.

## Demo C — mất tất cả nguồn, tải tiếp

1. Tải tệp mới, chờ có một số khối đã xác minh.
2. Tắt cả A và B. Máy nhận chuyển WAITING, số khối đã tải không trở về 0.
3. Khởi động lại một nguồn với đúng thư mục dữ liệu. Máy nhận còn chạy sẽ tự thử và tiếp tục.
4. Nếu cần chứng minh lưu qua lần chạy, tắt máy nhận khi chưa hoàn tất rồi chạy lại với cùng `--data`. Tải lại trang trình duyệt để lấy token mới. Phiên hiện PAUSED. Nhấn Tiếp tục. Máy nhận hash lại chunk lưu sẵn và chỉ yêu cầu phần còn thiếu.

Nếu tệp demo tải quá nhanh để thao tác, dùng tệp lớn hơn hoặc sử dụng kết quả kiểm thử có nguồn chậm giả lập. Không gọi dữ liệu giả lập là kết quả đo LAN thật.

## Câu hỏi có thể gặp

**TCP đã truyền tin cậy, vì sao cần phục hồi?** TCP giữ thứ tự và truyền lại trong một kết nối. Khi ứng dụng/kết nối kết thúc, TCP không giữ trạng thái “đã nhận khối nào” cho lần chạy sau. Checkpoint trên đĩa giải quyết việc đó.

**Làm sao biết hai nguồn có cùng tệp?** Gộp theo SHA-256 toàn nội dung, sau đó xác minh độ dài và hash từng chunk nhận. Tên giống nhau không đủ.

**Có lấy dữ liệu từ hai nguồn thật không?** Các worker tải khối có chỉ số khác nhau từ các URL khác nhau. UI đếm khối theo nguồn, nhật ký ghi nguồn mỗi chunk. Bộ test yêu cầu cả hai nguồn đều đóng góp.

**Một nguồn trả khối sai thì sao?** Bỏ byte sai, không ghi hoàn thành, thử nguồn khác. Khi đủ khối vẫn hash lại toàn tệp.

**Tại sao 1 MiB và 4 worker?** Là tham số khởi đầu để dễ demo và giới hạn bộ nhớ mỗi đợt. Chưa có benchmark chứng minh tối ưu. Có thể khảo sát 256 KiB/1 MiB/4 MiB và các mức song song sau khi có đo đạc.

**Có nhanh gấp đôi với hai nguồn không?** Không bảo đảm. Có thể cùng bị giới hạn bởi Wi-Fi, NIC máy nhận, ổ đĩa hoặc chi phí hash. Cần đo cùng tệp, cùng mạng, lặp nhiều lần và so sánh thời gian thực.

**Mất điện khi đang ghi một khối?** Chỉ ghi ra file chính sau khi đã nhận và kiểm tra, dùng file tạm + đổi tên. Mở lại hash lại chunk, loại chunk hỏng. Chưa cam kết chống mất điện ở mức fsync/phần cứng.

**Hash có mã hóa hoặc chứng minh người gửi không?** Không. Hash phát hiện lệch nội dung so với manifest. HTTPS/TLS và xác thực peer mới xử lý mã hóa/xác thực trên đường truyền.

**HTTPS đã chạy chưa?** Đã có chế độ HTTPS/TLS, mTLS tùy chọn và kiểm thử chứng thư/truyền tệp. Mặc định vẫn HTTP; xem TRIEN_KHAI_TIEP.md để bật TLS. Slide V2 là bản cũ nên cần bổ sung nội dung này.

**Tại sao không dùng UDP?** Tệp cần truyền đủ và đúng. HTTP/TCP giảm phần tự thiết kế truyền lại/thứ tự. UDP hiện được dùng để tìm node tự động; byte tệp vẫn đi qua HTTP/TCP hoặc HTTPS/TLS/TCP.

**Có cần tracker không?** Bản này không cần tracker. Đổi lại người dùng phải nhập nguồn và hỏi danh mục trực tiếp. Khi số node lớn, cần thiết kế discovery/registry phù hợp.

**“AI” trong đề tài nằm đâu?** AI hỗ trợ chuẩn bị thiết kế, code, slide và test. Luồng truyền tệp khi chạy không dùng mô hình AI. Cụm “phát thảo AI” trong D1 còn cần đối chiếu cách gọi của Thầy.

**Từng thành viên đã làm gì?** Dùng phân công đề xuất làm cơ sở, thay bằng đóng góp thực tế và minh chứng commit/review của nhóm trước khi báo cáo. Không đọc phân công đề xuất như kết quả công việc đã được xác nhận.
