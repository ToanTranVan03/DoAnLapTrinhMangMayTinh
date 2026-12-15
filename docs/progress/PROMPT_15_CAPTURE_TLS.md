# 15 · Thu và đối chiếu HTTP, HTTPS, mTLS trên loopback

15/12/2026 · [Trạng thái dự án](../../PROJECT_STATUS.md) · [Đối chiếu trước khi thu](PROMPT_14_THUC_NGHIEM_TLS.md)

## 1. Mục tiêu

Kiểm tra phiên bản và bộ mã máy chủ chọn, khả năng đọc HTTP ở từng chế độ, tác động của chứng thư client và tính toàn vẹn của tệp nhận.

## 2. Cách làm

Chạy ba cặp JVM JDK 21 từ cùng JAR LAN Transfer, mỗi tiến trình dùng kho riêng và bind 127.0.0.1. Cùng mẫu lab15.bin, cùng lịch round-robin, giới hạn R 2048 KiB/s. Mỗi lượt có một nguồn và một R. Hai danh tính thử riêng cho nguồn và R, chứng thư tự ký có SAN 127.0.0.1. Chỉ các client thử và JVM thử dùng kho tin cậy riêng. Không sửa trust hệ thống.

Dumpcap 5.0.0, Npcap, NPF_Loopback. Bắt trước thao tác Tìm tệp, giới hạn mỗi tệp 15 giây hoặc 20.000 kB, bộ đệm 64 MiB. Bộ lọc dưới đây dùng cho HTTPS, thay cổng bằng 19581 hoặc 19583 cho hai lượt còn lại.

~~~text
ip and src host 127.0.0.1 and dst host 127.0.0.1 and tcp port 19582
~~~

Chỉ ghi đường tới máy nguồn. Các cuộc gọi điều khiển ở 19584–19586 không nằm trong bộ lọc. TShark 5.0.0 phân tích ngoại tuyến, không nạp khóa giải mã.

## 3. Tệp cập nhật

PROJECT_STATUS.md, mục lục Wireshark, nhật ký này, [hướng dẫn chụp](../wireshark/HUONG_DAN_CAPTURE_TLS.md), [bảng tổng hợp](../wireshark/tls15_summary.csv) và [bảng bắt tay](../wireshark/tls15_handshakes.csv). Ba PCAPNG ở evidence/tls15 chỉ lưu tại máy. Đã dọn kho chứng thư và khóa tạm.

## 4. Đối chứng xác thực client

Cùng nguồn yêu cầu mTLS tại 19583. Hai client Python dùng cùng thiết lập xác minh máy chủ và địa chỉ, mỗi lần tạo ngữ cảnh TLS mới. GET /peer/index theo thứ tự trước khi JVM R bắt đầu tải.

| Client | Stream trong mtls.pcapng | ClientHello → ServerHello | Kết quả quan sát tại client |
|---|---:|---|---|
| Không gửi chứng thư | 0 | 4 → 6 | RemoteDisconnected, máy chủ đóng kết nối trước phản hồi HTTP |
| Có chứng thư R được nguồn tin cậy | 1 | 23 → 25 | HTTP 200, ID trả về khớp SHA-256 mẫu |
| JVM R có danh tính hợp lệ | 2–9 | 48 → 50 trên stream 2 | Tải thành công qua nguồn yêu cầu mTLS |

Nguồn mTLS yêu cầu xác thực client, server điều khiển của R chỉ dùng HTTPS. Phép thử thiếu chứng thư không trả về mã HTTP 403. Không suy ra nội dung cảnh báo TLS từ frame đã mã hóa.

## 5. Số liệu truyền

| Chế độ | Cổng nguồn / R | Frame TCP | Stream | GET / phản hồi đọc rõ | Cặp Hello | Frame có loại ngoài 23 | Job (ms) |
|---|---|---:|---:|---|---:|---:|---:|
| HTTP | 19581 / 19584 | 208 | 4 | 8 / 8 | 0 | 0 | 2222 |
| HTTPS | 19582 / 19585 | 1200 | 8 | 0 / 0 | 8 | 547 | 2191 |
| mTLS | 19583 / 19586 | 1250 | 10 | 0 / 0 | 10 | 562 | 2199 |

Tổng 2.658 frame, Dumpcap báo 0 gói rơi cả ba lượt. Cả ba job COMPLETED, 0 yêu cầu tải lỗi. Hai phép thử client bổ sung của mTLS nằm ngoài thống kê job nhưng nằm trong capture. Mỗi đầu ra có 4.194.323 byte, 5 khối, khớp SHA-256 nguồn khi đọc lại từ đĩa.

~~~text
5facd700618fb95a1646ba03b4ebfa3304ce4772eebe5e30caff02cbc6e089d7
~~~

## 6. Bằng chứng kỹ thuật

Trong https.pcapng stream 0, client 60008 gửi ClientHello ở frame 4. ServerHello frame 6 chọn supported_versions 0x0304 (TLS 1.3) và 0x1302 (TLS_AES_256_GCM_SHA384). Cả 18 ServerHello có cùng hai giá trị. Khoảng 84,3582 ms giữa hai Hello của stream này chưa bao gồm toàn bộ quá trình bắt tay.

HTTP cho thấy GET /peer/index ở frame 4, hai GET manifest và năm GET chunk. HTTPS và mTLS vẫn lộ cổng, thời điểm, độ dài và các Hello. Không đọc được URI, status hay hash tệp từ phần mã hóa. Hash và thời gian job lấy từ tệp và ứng dụng.

## 7. Vấn đề phát hiện

ServerHello vẫn có legacy_version 0x0303. Chỉ nhìn trường đó dễ kết luận sai TLS 1.2. TShark không đếm được bản ghi ngoài TLS 1.3 bằng riêng trường content_type thông thường.

## 8. Cách xử lý

Đọc supported_versions trong ServerHello và đếm frame có tls.record.opaque_type bằng 23. Không quy tất cả frame loại này thành dữ liệu tệp. Đã chạy thử sáu bộ lọc minh chứng trên đúng PCAPNG.

## 9. Hạn chế

Không giải mã CertificateRequest, Certificate hoặc alert. Xác định kết quả xác thực từ hai phép thử client và cấu hình nguồn. ServerHello một mình chưa chứng minh mTLS thành công. Chỉ một lượt mỗi chế độ, số kết nối khác nhau, không dùng chênh lệch thời gian hoặc kích thước PCAPNG để kết luận chi phí TLS trên LAN vật lý.

## 10. Phần thủ công

Mở ba bản thu cục bộ theo hướng dẫn, chụp sáu ảnh, đối chiếu với CSV và nhật ký. Chưa bổ sung ảnh vào Word hoặc slide.

## 11. Bước tiếp theo

Tập trình bày cặp đối chứng mTLS, sau đó lặp nhiều lần trên mạng LAN được phép nếu cần đánh giá hiệu năng. Các tiến trình thử đã đóng. Node gốc 8081–8083 vẫn HTTP 200, 8084 vẫn lắng nghe.

## 12. Mã nguồn

[Main](../../src/main/java/vn/doan/laptrinhmang/Main.java) đọc tham số TLS. [TlsSettings](../../src/main/java/vn/doan/laptrinhmang/TlsSettings.java) nạp danh tính và trust. [LanNode](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) phục vụ HTTPS. [Wire](../../src/main/java/vn/doan/laptrinhmang/Wire.java) gọi nguồn. [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) kiểm hash và ghép tệp.
