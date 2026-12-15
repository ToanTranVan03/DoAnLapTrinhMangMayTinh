# 1. Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối

- Báo cáo giữa kỳ môn Lập trình mạng máy tính
- Nhóm 1

Ghi chú thuyết trình: Nguồn: D:/detaimangmaytinh.xlsx, Trang tính1!C2:C5 và D1. Nội dung kỹ thuật đối chiếu mã nguồn project. Tên đề tài giữ nguyên ý và nội dung trong Excel. Giới thiệu bài toán truyền file trong LAN.

---

# 2. Lý do chọn đề tài

- Truyền một nguồn phụ thuộc vào khả năng phục vụ và kết nối của máy gửi.
- Kết nối gián đoạn có thể khiến ứng dụng đơn giản phải gửi lại từ đầu.
- Tệp có nhiều bản sao trong LAN tạo cơ hội tải các phần từ nhiều máy.
- Mục tiêu học tập: HTTP/TCP, lập trình đồng thời và phục hồi cấp ứng dụng.

Ghi chú thuyết trình: Đây là động cơ lựa chọn đề tài, không phải số liệu khảo sát. Không cam kết hai nguồn sẽ nhanh gấp đôi.

---

# 3. Mục tiêu và phạm vi giữa kỳ

- Chạy trong LAN, tìm node qua UDP hoặc nhập URL thủ công.
- Tải nhiều nguồn và chia sẻ lại các khối đã xác minh.
- Giữ tiến độ qua mất mạng và khởi động lại ứng dụng.
- Giao diện localhost, dọn khối tạm sau khi kiểm tra tệp.
- HTTPS/TLS và xác thực peer là phần tiếp theo.

Ghi chú thuyết trình: Phạm vi triển khai chọn theo đề tài và nền Java đã có. Các tính năng chưa làm được nêu rõ, không trình bày như thành quả.

---

# 4. Thành viên và phân công đề xuất

- Trần Văn Toàn: Kiến trúc, HTTP server, tích hợp LAN
- Dương Gia Huy: Manifest, chia khối, kiểm tra SHA-256
- Nguyễn Chí Tú: Tải đa nguồn, lưu trạng thái, phục hồi
- Nguyễn Dương Trường Vũ: Giao diện web, tài liệu, slide và demo

Ghi chú thuyết trình: Nguồn tên: D:/detaimangmaytinh.xlsx, Trang tính1!B2:B5. Phân công là đề xuất cần nhóm xác nhận theo đóng góp thực tế. Mỗi phần có một người khác review.

---

# 5. Timeline đề xuất trong 6 tuần

- Tuần 1: Yêu cầu, kiến trúc, phác thảo giao diện
- Tuần 2: Chia khối và truyền một nguồn
- Tuần 3: Lập lịch tải nhiều nguồn
- Tuần 4: Phục hồi, demo và báo cáo giữa kỳ
- Tuần 5: Kiểm thử LAN thật, đo thời gian và tốc độ
- Tuần 6: Hoàn thiện theo góp ý, TLS và xác thực peer

Ghi chú thuyết trình: Excel không ghi ngày bắt đầu hoặc ngày nộp. Lịch và mốc tuần 4 chỉ là đề xuất. Không dùng timeline này để khẳng định công việc thực tế của nhóm đã diễn ra.

---

# 6. Kiến trúc các node ngang hàng

- Nguồn A
- Nguồn B
- Node nhận
- HTTP chunk và manifest
- UI localhost
- Khối đã xác minh và tệp hoàn tất

Ghi chú thuyết trình: Mỗi node vừa nhận vừa phục vụ khối đúng. Hai node giữ các phần bổ sung có thể cung cấp đủ tệp khi nguồn gốc đã tắt. Không có tracker trung tâm. Xem NetworkExtensionTest và docs/BO_SUNG_MANG_PHAN_TAN.md.

---

# 7. Phác thảo giao diện điều khiển

- Tìm node qua UDP hoặc nhập URL nguồn
- Công bố tệp trên máy
- Danh mục gộp theo SHA-256
- Tiến độ tải và số khối đã chia sẻ lại
- Tạm dừng, tiếp tục và dọn khối tạm

Ghi chú thuyết trình: Phác thảo tương ứng giao diện đã triển khai trong src/main/resources/web/index.html. Cụm "phát thảo AI" ở D1 chưa rõ có phải UI hay AI. Chuẩn bị cả phác thảo UI/kiến trúc và nội dung AI hỗ trợ ở cuối bài.

---

# 8. Các chức năng chính

- Công bố tệp và hỏi danh mục các nguồn.
- Tìm node UDP IPv4, gộp tệp theo SHA-256.
- Tải 4 khối song song và phục vụ khối đã xác minh.
- Chuyển nguồn, tải tiếp và khôi phục tiến độ trên đĩa.
- Tự làm nguồn khi hoàn tất, dọn khối có kiểm tra hash.

Ghi chú thuyết trình: Nguồn: mã Java hiện tại, PeerDiscovery, LanNode, DownloadJob và NetworkExtensionTest. Dọn chunk không xóa tệp hoàn tất; node đọc từ tệp hoàn tất để tiếp tục cung cấp dữ liệu.

---

# 9. Công nghệ sử dụng

- Java 21+ và HttpServer của JDK cho dịch vụ HTTP.
- HTTP/TCP truyền dữ liệu, UDP IPv4 tìm node theo cổng.
- Virtual threads chạy các yêu cầu mạng đồng thời.
- HTML, CSS và JavaScript thuần, không phụ thuộc CDN.
- Tệp manifest và chunk trên đĩa, không cần cơ sở dữ liệu.

Ghi chú thuyết trình: Project biên dịch --release 21. Giao diện gọi API tại chính node. Không cần Maven hay tải dependency Java khi dùng build.ps1. Maven metadata được giữ để VS Code nhận cấu trúc project.

---

# 10. Chia khối và kiểm tra dữ liệu

- Ví dụ tệp 5 MiB + 100 KiB gồm 6 khối
- Khối 0–4: mỗi khối 1 MiB
- Khối 5: 100 KiB
- Mỗi khối có SHA-256 riêng, ID là SHA-256 toàn tệp

Ghi chú thuyết trình: Ví dụ minh họa, không phải kết quả benchmark. N = ceil(size/1048576). Khối cuối dùng đúng số byte còn lại. Tệp rỗng có 0 khối và vẫn kiểm tra hash toàn tệp.

---

# 11. Giao thức HTTP trên TCP/IP

- GET /peer/index và /peer/manifest: danh mục và metadata.
- GET /peer/availability và /peer/chunk: khối đang có.
- POST /api/discover-peers: tìm node UDP trong dải cổng.
- POST /api/cleanup: dọn khối sau khi kiểm tra tệp.
- API quản trị yêu cầu loopback, Host hợp lệ và token.

Ghi chú thuyết trình: HTTP endpoint dựa trên mã nguồn project. UDP mỗi node dùng cùng số cổng với HTTP, mặc định tìm 8080-8090, tối đa 32 cổng. Nonce và instance ID giúp ghép phản hồi/loại trùng, không xác thực peer.

---

# 12. Luồng dữ liệu tải đa nguồn

- 1. Tìm node qua UDP hoặc nhập URL, lấy danh mục và manifest.
- 2. Chọn tối đa 4 khối còn thiếu và phân bổ nguồn.
- 3. Nhận byte, xác minh và ghi chunk nguyên tử.
- 4. Chia sẻ chunk đúng cho node khác, thử nguồn kế khi thiếu.
- 5. Đủ khối: ghép, hash toàn tệp, tự trở thành nguồn.

Ghi chú thuyết trình: Bộ lập lịch xử lý từng đợt tối đa 4 chunk. Nguồn đầu là (index + round) mod số nguồn. Không ghi trạng thái hoàn thành cho chunk lỗi.

---

# 13. Phục hồi khi mất kết nối

- Một nguồn lỗi: khối chưa xong chuyển sang nguồn kế tiếp.
- Tất cả nguồn lỗi: WAITING, giữ khối đúng và thử lại sau 2 giây.
- Nguồn hoạt động lại: phiên đang chạy tự tải phần còn thiếu.
- Mở lại ứng dụng: hash lại khối, bỏ khối hỏng và chờ Tiếp tục.
- Giới hạn 4 phiên hoạt động áp dụng cả khi nhấn Tiếp tục.

Ghi chú thuyết trình: Timeout kết nối 2 giây và đọc 6 giây, vì thế thời gian phát hiện/phục hồi còn phụ thuộc số nguồn và timeout. File tạm + rename không phải cam kết fsync/chống mất điện cấp phần cứng.

---

# 14. HTTPS và cơ chế TLS

- HTTPS bảo vệ HTTP bằng TLS.
- Bắt tay TLS xác lập tham số và khóa bảo vệ phiên.
- Client kiểm tra chứng thư và tên máy chủ trước khi tin nguồn.
- TLS mã hóa và bảo vệ tính toàn vẹn dữ liệu trên đường truyền.
- Demo hiện tại dùng HTTP. SHA-256 không thay thế TLS/xác thực.

Ghi chú thuyết trình: Nguồn: https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Transport_Layer_Security . Chi tiết bắt tay phụ thuộc phiên bản TLS. Mở rộng dự kiến dùng HttpsServer, SSLContext, chứng thư có SAN và truststore. Không vô hiệu hóa kiểm tra chứng thư để demo.

---

# 15. Kịch bản demo giữa kỳ

- Tìm hai node bằng UDP, xác nhận cùng một ID tệp.
- Bắt đầu tải, chỉ ra số khối đến từ từng URL.
- Tắt một nguồn: quan sát lỗi và chuyển nguồn trong nhật ký.
- Tắt mọi nguồn rồi mở lại: tiến độ giữ nguyên và tải tiếp.
- Mở lại máy nhận, Tiếp tục và đối chiếu hash tệp đầu/cuối.

Ghi chú thuyết trình: README hướng dẫn demo cổng 8081/8082/8083 trên cùng máy. Khi demo LAN thật dùng IP nguồn thực. Dùng tệp đủ lớn để thao tác ngắt nguồn. Bộ test có nguồn chậm giả lập, không được gọi đó là benchmark LAN thật.

---

# 16. Kiểm thử và giới hạn

- 35 kiểm tra cũ và 55 kiểm tra mở rộng đều đạt trên JDK 21.
- Hai nguồn chỉ giữ các phần bổ sung vẫn cung cấp đủ tệp.
- Dọn chunk có kiểm tra hash, giữ khả năng chia sẻ tệp.
- Cần kiểm thử LAN thật; TLS và xác thực peer chưa bật.
- Chưa đo hiệu năng LAN thật hoặc giới hạn băng thông.

Ghi chú thuyết trình: Kết quả chạy build.ps1 -Test: 35 assertions của IntegrationTest và 55 của NetworkExtensionTest. Kiểm thử socket HTTP/UDP trên cùng máy, không thay thế kiểm thử LAN thật.

---

# 17. Phác thảo AI và cách làm việc nhóm

- AI hỗ trợ gợi ý kiến trúc, bản nháp mã nguồn, slide và tình huống test.
- Nhóm đọc hiểu, chạy thử và điều chỉnh trước khi trình bày.
- Luồng truyền tệp khi chạy không gọi dịch vụ AI.
- Mỗi phần có người phụ trách và người review, ghi nhận đóng góp thật.
- Đối chiếu lại cách hiểu cụm “phát thảo AI” với yêu cầu của Thầy.

Ghi chú thuyết trình: Nguồn cụm từ: D:/detaimangmaytinh.xlsx, Trang tính1!D1. Không tự kết luận Thầy yêu cầu tích hợp trí tuệ nhân tạo vào ứng dụng. Không gán bản nháp AI thành đóng góp cá nhân đã được xác nhận.

---

# 18. Chuẩn bị trả lời câu hỏi

- Vì sao cần checkpoint khi TCP đã truyền tin cậy?
- Làm sao chứng minh hai nguồn cấp các khối của cùng một tệp?
- Vì sao SHA-256 không xác thực người gửi?
- Những yếu tố nào khiến hai nguồn chưa chắc nhanh gấp đôi?
- Theo Excel: nội dung 50%, trình bày/hỏi đáp 30%, làm việc nhóm 20%.

Ghi chú thuyết trình: Nguồn tỷ lệ: D:/detaimangmaytinh.xlsx, Trang tính2!A1:C1. Câu trả lời chi tiết trong docs/KICH_BAN_DEMO.md. Nhóm nên chia thời gian và tập giải thích cơ chế thay vì chỉ đọc slide.
