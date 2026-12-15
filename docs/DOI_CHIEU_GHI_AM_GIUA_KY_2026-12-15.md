# Đối chiếu ghi âm với yêu cầu giữa kỳ — 15/12/2026

## Phạm vi và độ tin cậy

Nguồn: `C:/Users/ADMIN/Downloads/Thoại 043.m4a`, dài khoảng **15 phút 48 giây**. Đã tạo bản nhận dạng tự động trên toàn bộ file; phần đầu được xử lý lại bằng cách chia đoạn khác và kiểm tra chéo khoảng 00:00–02:05 bằng mô hình đầy đủ hơn. Đây là bản tổng hợp ý nghĩa có mốc thời gian, **không phải biên bản chép nguyên văn đã được người nghe xác nhận từng chữ**.

Bản nhận dạng toàn file có nhiều chỗ nhiễu, lặp và nhận sai từ. Những câu tự động sinh không phù hợp ngữ cảnh đã bị loại khỏi kết luận. Phần sau có các trao đổi khó xác định người nói và một số ngày/tháng không rõ; không dùng chúng để tự chốt lịch hay thêm yêu cầu bắt buộc.

## Nội dung rút ra từ phần đầu

| Mốc gần đúng | Nội dung đủ cơ sở để tóm tắt | Ý nghĩa khi chuẩn bị |
|---|---|---|
| 00:00–00:21 | Có ví dụ ứng dụng chat, đề cập có thể dùng AI hỗ trợ phần giao diện khi chưa có kết quả/sản phẩm cuối cùng | Có thể trình bày phác thảo giao diện và chức năng dự kiến. AI là công cụ hỗ trợ; không có căn cứ coi đây là yêu cầu tích hợp AI vào sản phẩm. Ví dụ chat không làm thay đổi đề tài truyền tệp của nhóm |
| 00:21–00:41 | Không đặt quá nhiều trọng tâm vào tính năng; cần giải thích công nghệ và giao thức mạng áp dụng | Đừng chỉ trình diễn các nút hoặc liệt kê tính năng. Cần giải thích phần mạng của đồ án |
| 00:41–01:09 | Có ví dụ TCP; cần giải thích giao thức là gì, cơ chế hoạt động và ứng dụng vào chỗ nào trong đề tài | Với mỗi giao thức thực sự dùng, trả lời đủ: là gì, hoạt động thế nào, vì sao chọn, nằm ở đâu trong chương trình |
| Khoảng 01:09–01:35 | So sánh với cách trình bày ở những môn lập trình khác và nhấn mạnh kiến thức liên quan đến môn mạng | Phần lý giải kỹ thuật mạng phải liên hệ trực tiếp với thiết kế/code, không chỉ nói chức năng kết quả |
| Khoảng 01:50–02:05 và phần sau | Có nhắc hình thức báo cáo/điểm, trao đổi lớp; câu chữ chưa đủ rõ để chốt chi tiết | Chưa xác nhận được tỷ lệ điểm, ngày nộp hay lịch báo cáo từ âm thanh này |

Các ý trên là diễn giải nội dung, không đặt trong dấu trích dẫn nguyên văn. Trong các bản nhận dạng, tên giao thức và một số từ bị viết sai; dùng ngữ cảnh môn học để chuẩn hóa thuật ngữ, không dùng lỗi nhận dạng làm nội dung báo cáo.

## Những điều chưa thể kết luận từ file

- Chưa có căn cứ xác nhận phải hoàn thiện toàn bộ sản phẩm ngay giữa kỳ. Tuy nhiên cũng không suy ra rằng hoàn toàn không cần code hoặc demo. Đoạn đầu cho phép dùng phác thảo giao diện trong giai đoạn chưa có sản phẩm cuối cùng.
- Không xác nhận yêu cầu bắt buộc viết TCP bằng Socket/ServerSocket thuần, bỏ HTTP hoặc đổi kiến trúc hiện tại.
- Không xác nhận AI phải là một chức năng của ứng dụng. Nội dung đầu phù hợp với việc dùng AI hỗ trợ làm/phác giao diện.
- Không gán các con số ngày/tháng ở phần sau thành hạn nộp chính thức. Ngày sửa/tên file không đủ để suy ra ngày giảng viên nói hoặc lịch tương đối của lớp.
- Không biến các lựa chọn triển khai như 1 MiB, 4 worker, rarest-first, benchmark hay 262 assertion thành yêu cầu do giảng viên nói trong ghi âm.

Các đầu mục đã trích từ Excel tiếp tục được đối chiếu riêng trong [YEU_CAU_GIUA_KY.md](YEU_CAU_GIUA_KY.md); ghi âm bổ sung cách nhấn trọng tâm khi trình bày.

## Áp dụng vào project hiện tại — phần đề xuất của người rà soát

Bảng dưới dựa trên mã nguồn đang có, không phải danh sách yêu cầu mới trích nguyên văn từ giảng viên.

| Nội dung | Project đang dùng | Cần giải thích trong báo cáo |
|---|---|---|
| TCP | Truyền các yêu cầu/phản hồi HTTP của dịch vụ peer qua stack TCP của hệ điều hành/JDK | Thiết lập kết nối, luồng byte có thứ tự, độ tin cậy trong kết nối; vì sao phù hợp dữ liệu tệp. Nhóm dùng thư viện HTTP, không tự viết thuật toán TCP |
| HTTP | LanNode phục vụ danh mục/manifest/chunk; Wire dùng HttpURLConnection | Request/response, method, URL, header, status và body. Chỉ rõ một lượt hỏi khối diễn ra thế nào |
| UDP | PeerDiscovery dùng DatagramSocket và broadcast IPv4 để tìm node | Datagram gửi đến đâu, node trả lời ra sao, timeout và nhập IP thủ công khi discovery không hoạt động. UDP discovery không phải kênh truyền nội dung tệp |
| HTTPS/TLS | Có cấu hình HttpsServer, SSLContext, chứng thư/truststore và mTLS tùy chọn | HTTP được TLS bảo vệ; vai trò chứng thư/hostname/trust. Nêu rõ demo thực tế đang chạy HTTP hay đã bật HTTPS |
| Khôi phục ở tầng ứng dụng | DownloadJob lưu chunk, kiểm tra hash, chuyển nguồn, WAITING và khôi phục khi mở lại | Vì sao TCP tin cậy chưa tự giải quyết việc giữ tiến độ qua nhiều nguồn/lần chạy. Giải thích kiểm tra chunk, ghép và xác minh toàn tệp |
| Phân tán đa nguồn | Nhiều nguồn cùng ID; node nhận có thể cung cấp lại khối đã xác minh | Phân biệt các nguồn dữ liệu, khối nhận từ từng nguồn, việc chuyển nguồn và chia sẻ lại |
| Giao diện | Trang web localhost điều khiển node | Dùng ảnh/phác thảo và luồng thao tác để người nghe hiểu chức năng, giữ phần này gọn để có chỗ giải thích kỹ thuật mạng |

### Luồng dữ liệu nên trình bày

1. Người dùng tìm node qua UDP hoặc nhập URL nguồn.
2. Máy nhận hỏi danh mục và manifest qua HTTP/HTTPS, đối chiếu ID SHA-256.
3. Bộ tải chọn các khối thiếu và nguồn cung cấp; tối đa 4 khối trong một đợt theo cấu hình triển khai hiện tại.
4. Mỗi khối nhận qua HTTP/TCP hoặc HTTPS/TLS/TCP; kiểm tra độ dài/hash rồi lưu.
5. Nguồn lỗi thì thử nguồn khác; không còn nguồn thì giữ tiến độ và chờ. Khi mở lại ứng dụng, đọc/kiểm tra khối đã lưu rồi tiếp tục theo điều khiển của người dùng.
6. Đủ khối thì ghép, kiểm tra hash toàn tệp, công bố hoàn tất; có thể tiếp tục chia sẻ dữ liệu đã xác minh theo lựa chọn chia sẻ của node.

Khối ứng dụng 1 MiB không phải kích thước gói TCP. SHA-256 không phải mã hóa hay tự xác thực danh tính nguồn. HTTP/1.1 trên TCP trong project cũng không đồng nghĩa nhóm đã tự lập trình TCP handshake ở mức Socket thuần.

### Chỗ trong mã để mở khi được hỏi

- `src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java`: DatagramSocket, broadcast, nonce và phản hồi discovery.
- `LanNode.java`: tạo HttpServer/HttpsServer, các endpoint peer và điều khiển localhost.
- `Wire.java`: gửi yêu cầu HTTP, xử lý HTTPS, timeout kết nối/đọc, giới hạn phản hồi.
- `Manifest.java`: ID tệp, hash từng khối và metadata.
- `DownloadJob.java`: nhận/lưu khối, thử nguồn khác, WAITING, khôi phục và ghép/hash toàn tệp.
- `TlsSettings.java`: nạp keystore/truststore cho chế độ HTTPS/mTLS.

## Việc nên ưu tiên sửa trong hồ sơ giữa kỳ

1. **Cập nhật slide theo mã hiện tại.** PPTX/HTML V2 và nội dung Markdown V2 vẫn ghi TLS chưa triển khai, 90 kiểm tra và thiếu một số phần mới. Mã hiện đã có chế độ TLS/mTLS, tối ưu, quản lý chia sẻ và bộ kiểm thử 262 assertion. Khi báo cáo, chỉ nêu trạng thái đã thực sự kiểm chứng.
2. **Tăng phần giải thích giao thức.** Mỗi giao thức cần một sơ đồ/cơ chế và một ví dụ gắn với luồng tệp của nhóm; không chỉ đưa tên TCP, UDP, HTTP, HTTPS vào bảng công nghệ.
3. **Giới thiệu/phác giao diện gọn.** Chỉ rõ chức năng và luồng thao tác. Có thể ghi AI hỗ trợ phác thảo/phát triển; không coi AI là tính năng chạy bên trong hệ thống truyền tệp.
4. **Tách kiến thức và kết quả demo.** TCP/UDP/TLS là phần giải thích; trạng thái tệp, nguồn đóng góp, log chuyển nguồn và hash đầu/cuối là bằng chứng ứng dụng. Số assertion hỗ trợ kiểm chứng, không thay cho giải thích cơ chế.
5. **Giữ trung thực phần kế hoạch.** Phân công và timeline hiện là đề xuất đến khi nhóm xác nhận. Kết quả loopback không dùng làm kết quả nhiều máy LAN thật. Không tự chốt ngày báo cáo từ đoạn âm thanh chưa rõ.

Hiện phần cần ưu tiên là nội dung trình bày và hiểu code; không cần tiếp tục thêm tính năng chỉ để làm danh sách chức năng dài hơn.

## Khung trình bày đề xuất

Đây là cách sắp xếp đề xuất, không phải số slide/thời lượng do giảng viên quy định trong file:

1. Tên đề tài, bài toán và mục tiêu.
2. Lý do chọn, phạm vi và thành viên.
3. Chức năng/phác thảo giao diện và luồng người dùng.
4. Kiến trúc các node, công nghệ và bảng vai trò giao thức.
5. TCP/HTTP: cơ chế cần biết và một request lấy khối.
6. UDP: tìm node, gói yêu cầu/phản hồi và giới hạn discovery.
7. Luồng đa nguồn: chọn khối, nhận, kiểm tra, lưu và ghép.
8. Mất kết nối/khôi phục: cơ chế ứng dụng và liên hệ với giới hạn của một kết nối TCP.
9. HTTPS/TLS: cơ chế, chứng thư và chế độ thực tế của bản demo.
10. Phân công/timeline thật hoặc kế hoạch được ghi đúng trạng thái; minh chứng ngắn, giới hạn và hỏi đáp.

Các câu nên tự trả lời được: Vì sao dùng TCP cho tệp? Vì sao UDP cho discovery? TCP đã tin cậy vì sao còn hash/checkpoint? Phần nào ở tầng HTTP, phần nào do ứng dụng xử lý? Cơ chế nào nằm ở đoạn code nào? TLS và SHA-256 khác nhau ở đâu?

## Nguồn tham khảo cho phần kỹ thuật

Các nguồn sau hỗ trợ chuẩn hóa kiến thức, không phải bằng chứng giảng viên đã yêu cầu thêm tính năng:

- [RFC 9293 — TCP](https://www.rfc-editor.org/rfc/rfc9293.html), đặc biệt mục 3.5 về thiết lập kết nối.
- [RFC 768 — UDP](https://www.rfc-editor.org/rfc/rfc768.html).
- [RFC 9110 — HTTP](https://www.rfc-editor.org/rfc/rfc9110.html).
- [RFC 8446 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html), mục 2 về bắt tay.
