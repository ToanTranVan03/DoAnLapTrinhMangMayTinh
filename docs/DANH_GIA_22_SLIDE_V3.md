# Đánh giá 22 slide V3

Rà soát dưới góc phản biện, giữ bản trước nghiệm thu tại archive/V3_truoc_nghiem_thu/. PowerPoint được nhập và sửa đối tượng hiện có. Nội dung HTML/Markdown/ghi chú được đồng bộ theo cùng bộ dữ liệu.

| Slide | Nội dung | Vấn đề và nhận xét | Chỉnh sửa hoặc điểm cần giải thích | Câu hỏi có thể gặp |
|---|---|---|---|---|
| 1 | Truyền tệp đa nguồn trong LAN | Tên đầy đủ và khả năng phục hồi đúng đề tài | Giữ tên/không thêm thông tin trường/GV chưa cung cấp | Bài toán khác truyền một nguồn ở đâu? |
| 2 | Đề tài và thành viên | Tên thành viên khớp Excel | Phân công chưa phải bằng chứng đóng góp | Ai làm phần nào và chứng minh bằng gì? |
| 3 | Lý do chọn đề tài | Lý do hợp lý, tránh khẳng định mọi downloader một nguồn đều thiếu resume | Giữ phạm vi ngữ cảnh LAN | Vì sao không dùng công cụ có sẵn? |
| 4 | Bài toán và phạm vi | Phạm vi LAN/localhost/Java21 rõ | Không suy rộng ra Internet | Nếu khác subnet thì sao? |
| 5 | Chức năng và giao diện | Ghi chú thống kê theo tiến trình đã lỗi thời | Sửa thành tích lũy checkpoint và counters theo process riêng | RESPONDED có nghĩa còn online không? |
| 6 | Kiến trúc node ngang hàng | Hai nguồn tới R đúng kiến trúc | Giữ sơ đồ, phân biệt vai trò với máy vật lý | Có tracker hoặc điểm lỗi trung tâm không? |
| 7 | Công nghệ và mô hình TCP IP | Phân tầng TCP/UDP/HTTP đúng | Giải thích TLS là lớp giữa HTTP và TCP | Project dùng socket ở chỗ nào? |
| 8 | TCP và bắt tay kết nối | Ba nhãn cũ chưa chỉ rõ bên gửi | Thêm client/server và seq/ack vào đối tượng hiện có | Ai gửi SYN-ACK và ack bằng bao nhiêu? |
| 9 | HTTP trên TCP | Timeout đúng Wire.get | Read timeout không phải deadline toàn phiên | Một GET luôn mở kết nối TCP mới không? |
| 10 | UDP discovery | Nonce và broadcast đúng code | Nonce không xác thực nguồn, có nhập URL dự phòng | Có đảm bảo discovery nhận đủ node không? |
| 11 | HTTP API và dữ liệu | Endpoint peer đúng, chưa liệt kê mọi admin route trên slide | Để bảng đủ route trong tài liệu, giữ slide gọn | Vì sao API admin chỉ loopback? |
| 12 | HTTPS TLS và mTLS | TLS/mTLS đã triển khai, không ghi chưa có | Nêu HTTP mặc định và handshake giản lược | TLS 1.3 dùng khóa đối xứng và bất đối xứng thế nào? |
| 13 | Manifest chunk và SHA-256 | Chunk/hash đúng Manifest | Phân biệt hash, mã hóa và danh tính | Manifest giả thì hash còn tác dụng gì? |
| 14 | Thuật toán tải đa nguồn | Rarest-first theo snapshot cục bộ đúng | Không tuyên bố biết toàn bộ mạng | Nguồn legacy hoặc snapshot cũ xử lý ra sao? |
| 15 | Luồng dữ liệu | Luồng nhận/hash/ghi/ghép đúng | Nêu giới hạn fsync và transaction thống kê | Khi máy tắt giữa ghi chunk và checkpoint thì sao? |
| 16 | Mất kết nối và phục hồi | WAITING/resume đúng, timeout phụ thuộc nguồn | Giữ điều kiện chỉ tải phần còn thiếu | Hai giây có là thời gian phục hồi chắc chắn? |
| 17 | Demo và quan sát mạng | Kịch bản có thể demo quá nhanh nếu cap/file không phù hợp | Dùng tệp24–64MiB và cap, tách lượt nếu cần | Làm sao chứng minh thật sự dùng hai nguồn? |
| 18 | Kiểm thử hiện tại | 282 assertion đã cũ sau sửa | Cập nhật 342, bảy suite và 51 hồi quy | Assertion khác test case ra sao? |
| 19 | Thực nghiệm loopback và giới hạn | Slide cũ chỉ nêu công cụ đo | Thêm median đo mới và giới hạn loopback/file nhỏ | Có thể kết luận A+B nhanh hơn trên LAN không? |
| 20 | Phân công và timeline đề xuất | Phân công và timeline là đề xuất | Giữ nhãn đề xuất, cần nhóm xác nhận | Bằng chứng review và đóng góp cá nhân? |
| 21 | Hạn chế và hướng cuối kỳ | Lưu lịch sử tích lũy không còn hoàn toàn là tương lai | Sửa giới hạn thành nguồn gốc từng khối/heartbeat/quota | Lịch sử checkpoint có đầy đủ sau mất điện không? |
| 22 | Thảo luận | Câu hỏi phù hợp trọng tâm | Liên kết 45 câu và 15 câu trọng tâm | TCP đã tin cậy vì sao vẫn hash/checkpoint? |

Không khẳng định đã mở PowerPoint desktop. Kiểm tra gồm cấu trúc PPTX, render slide, bố cục và HTML bằng trình duyệt. Khả năng trình bày của thành viên chưa được quan sát trực tiếp.
