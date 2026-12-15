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

- Chạy trên các node Java trong cùng LAN, nhập IP nguồn thủ công.
- Tải các khối của cùng một tệp từ nhiều nguồn, kiểm tra SHA-256.
- Giữ khối đúng khi mất mạng và tiếp tục phần còn thiếu.
- Giao diện web tại localhost cho chia sẻ, tải và theo dõi tiến độ.
- Chưa có TLS, tự tìm node bằng UDP hoặc chia sẻ khối tải dở.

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
- Tuần 6: Hoàn thiện theo góp ý, cân nhắc TLS/discovery

Ghi chú thuyết trình: Excel không ghi ngày bắt đầu hoặc ngày nộp. Lịch và mốc tuần 4 chỉ là đề xuất. Không dùng timeline này để khẳng định công việc thực tế của nhóm đã diễn ra.

---

# 6. Kiến trúc các node ngang hàng

- Nguồn A
- Nguồn B
- Node nhận
- HTTP chunk và manifest
- UI localhost
- Khối đã xác minh và tệp hoàn tất

Ghi chú thuyết trình: Mỗi node có server và bộ nhận. Không có tracker trung tâm. Các nguồn cung cấp toàn tệp, máy nhận lập lịch tải. Tệp hoàn tất cần được công bố nếu muốn làm nguồn tiếp.

---

# 7. Phác thảo giao diện điều khiển

- Cấu hình địa chỉ nguồn
- Công bố tệp trên máy
- Danh mục gộp theo SHA-256
- Tiến độ, số khối và nguồn đã dùng
- Tạm dừng, tiếp tục và nhật ký

Ghi chú thuyết trình: Phác thảo tương ứng giao diện đã triển khai trong src/main/resources/web/index.html. Cụm "phát thảo AI" ở D1 chưa rõ có phải UI hay AI. Chuẩn bị cả phác thảo UI/kiến trúc và nội dung AI hỗ trợ ở cuối bài.

---

# 8. Các chức năng chính

- Công bố tệp và tra cứu danh mục theo địa chỉ các nguồn.
- Nhận diện cùng nội dung qua SHA-256 toàn tệp.
- Tải tối đa 4 khối song song, chia đều nguồn theo vòng tròn.
- Tạm dừng, tự thử lại khi nguồn lỗi và khôi phục sau lần chạy.
- Ghép tệp, kiểm tra hash và chỉ báo hoàn tất khi khớp.

Ghi chú thuyết trình: Chức năng dựa trên LanNode, Manifest, DownloadJob. Tốc độ hiển thị là trung bình phiên hiện tại. Nhật ký và thống kê nguồn không tồn tại qua lần khởi động.

---

# 9. Công nghệ sử dụng

- Java 21+ và HttpServer của JDK cho dịch vụ HTTP.
- HTTP client JDK với timeout kết nối và timeout đọc.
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

- GET /peer/index: danh sách ID tệp tại một nguồn.
- GET /peer/manifest?id=…: metadata và hash từng khối.
- GET /peer/chunk?id=…&index=…: byte của một khối.
- 200 thành công. 404 thiếu tệp. 409 khối nguồn đã thay đổi.
- API điều khiển /api/* yêu cầu loopback, Host hợp lệ và token.

Ghi chú thuyết trình: HTTP/1.1 trên TCP/IP trong bản triển khai. TCP chuyển luồng byte có thứ tự trong một kết nối. Request/response và framing do HTTP xử lý. Nguồn tham khảo: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview . Endpoint và mã trạng thái theo mã nguồn.

---

# 12. Luồng dữ liệu tải đa nguồn

- 1. Máy nhận hỏi danh mục, lấy manifest và gộp theo ID.
- 2. Chọn tối đa 4 khối còn thiếu, phân bổ nguồn theo vòng tròn.
- 3. Nhận byte, kiểm tra độ dài và hash, lưu chunk qua file tạm.
- 4. Nguồn lỗi hoặc dữ liệu sai: thử nguồn khác cho chính khối đó.
- 5. Đủ khối: ghép đúng thứ tự, hash toàn tệp và lưu kết quả.

Ghi chú thuyết trình: Bộ lập lịch xử lý từng đợt tối đa 4 chunk. Nguồn đầu là (index + round) mod số nguồn. Không ghi trạng thái hoàn thành cho chunk lỗi.

---

# 13. Phục hồi khi mất kết nối

- Một nguồn lỗi: khối chưa xong chuyển sang nguồn kế tiếp.
- Tất cả nguồn lỗi: WAITING, giữ khối đúng và thử lại sau 2 giây.
- Nguồn hoạt động lại: phiên đang chạy tự tải phần còn thiếu.
- Mở lại ứng dụng: hash lại khối, bỏ khối hỏng và chờ Tiếp tục.
- TCP không lưu tiến độ ứng dụng qua nhiều lần chạy.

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

- Hai nguồn cùng công bố một tệp, máy nhận hiển thị hai nguồn.
- Bắt đầu tải, chỉ ra số khối đến từ từng URL.
- Tắt một nguồn: quan sát lỗi và chuyển nguồn trong nhật ký.
- Tắt mọi nguồn rồi mở lại: tiến độ giữ nguyên và tải tiếp.
- Mở lại máy nhận, Tiếp tục và đối chiếu hash tệp đầu/cuối.

Ghi chú thuyết trình: README hướng dẫn demo cổng 8081/8082/8083 trên cùng máy. Khi demo LAN thật dùng IP nguồn thực. Dùng tệp đủ lớn để thao tác ngắt nguồn. Bộ test có nguồn chậm giả lập, không được gọi đó là benchmark LAN thật.

---

# 16. Kiểm thử và giới hạn

- Kiểm thử HTTP nhiều node: đa nguồn, khối sai, rớt nguồn và khôi phục.
- Kiểm thử tệp rỗng, tên Unicode và giới hạn chỉ số khối.
- Cần kiểm tra thêm trên Wi-Fi/LAN thật trước buổi báo cáo.
- Chưa đo tốc độ thực, chưa có TLS, UDP discovery hoặc xác thực peer.
- Khối và bản ghép cần thêm dung lượng đĩa, chưa tự dọn sau tải.

Ghi chú thuyết trình: Xem src/test/java/vn/doan/laptrinhmang/IntegrationTest.java và tài liệu kiểm thử. Không có số liệu hiệu năng giả định. Bản này là demo LAN tin cậy, không phải dịch vụ Internet công khai.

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
