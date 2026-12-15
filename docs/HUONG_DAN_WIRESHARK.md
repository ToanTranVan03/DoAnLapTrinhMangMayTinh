# Quan sát lưu lượng các node thử nghiệm
Đã thu gói bằng Dumpcap và phân tích bằng TShark 5.0.0. Xem [số liệu loopback và bộ lọc theo frame](wireshark/README.md). Các cổng dưới đây là ví dụ cho demo thông thường. Hướng dẫn áp dụng cho lưu lượng do nhóm tạo trong môi trường được phép.

## Chuẩn bị
Cùng máy chọn adapter loopback Npcap nếu đã cài. Với LAN chọn card Ethernet/Wi-Fi có IP sử dụng, đối chiếu dashboard. Bắt gói trước khi mở kết nối mới. Ví dụ A 8081, B 8082, R 8083, TLS 8443. Thay cổng theo thực tế.
| Mục tiêu | Display filter |
|---|---|
| Ba node | tcp.port in {8081 8082 8083} |
| SYN | tcp.flags.syn == 1 && tcp.port == 8081 |
| Một luồng | tcp.stream eq 0 |
| HTTP | http && tcp.port in {8081 8082 8083} |
| Chunk | http.request.uri contains "/peer/chunk" |
| Manifest | http.request.uri contains "/peer/manifest" |
| UDP | udp.port in {8081 8082 8083} |
| Discovery request | udp contains "LANFILE-DISCOVER/1" |
| Discovery reply | udp contains "LANFILE-NODE/1" |
| TLS | tls && tcp.port == 8443 |
| TLS handshake | tls.handshake && tcp.port == 8443 |
| Đóng kết nối | tcp.flags.fin == 1 || tcp.flags.reset == 1 |
| Dấu hiệu truyền lại | tcp.analysis.retransmission |
tcp.stream phải thay bằng chỉ số luồng thực tế. Nếu cổng tùy chọn chưa nhận HTTP/TLS, dùng Analyze, Decode As cho giao thức tương ứng. Display filter khác capture filter.

## Thực hành và giải thích
Chạy capture, tìm UDP, công bố cùng tệp tại A/B rồi tải ở R. Đối chiếu nonce request/reply, GET manifest và chunk. Tắt A, ghi thời điểm và xem request chuyển đến B. Tắt cả hai, quan sát WAITING, mở lại B và đối chiếu yêu cầu mới. Chạy HTTPS trong lượt riêng đã cấu hình SAN/trust, so sánh HTTP đọc được với TLS Application Data.

Giải thích địa chỉ Source/Destination, cổng client tạm và cổng server. Seq/Ack tính theo byte, window thuộc flow control, SYN/ACK/FIN/RST thuộc điều khiển TCP. URI/method/status thuộc HTTP. UDP payload chứa nonce/port, TLS thương lượng bảo vệ phiên. Wire.get tạo request, PeerDiscovery xử lý UDP, TlsSettings/LanNode cấu hình TLS. TCP handshake/retransmission thuộc hệ điều hành.

Không khẳng định mọi lần tắt nguồn đều tạo RST hoặc retransmission. TLS 1.3 mã hóa phần handshake sau ServerHello nên chứng thư có thể không nhìn thấy khi thiếu khóa. Không cần xuất khóa phiên để hoàn thành demo.

| Ảnh cần chụp | Bằng chứng |
|---|---|
| 1 | SYN/SYN-ACK/ACK cùng stream |
| 2 | GET manifest và 200 |
| 3 | Discovery nonce trùng nhau |
| 4 | Chunk từ hai IP/cổng |
| 5 | Sau tắt A vẫn có request B và log tương ứng |
| 6 | WAITING rồi tải tiếp khi B trở lại |
| 7 | TLS handshake và Application Data, dashboard HTTPS |
| 8 | SHA-256 đầu/cuối khớp |
Ghi interface, IP/cổng, giờ capture, chế độ TLS và thao tác gây lỗi. Để tệp trong evidence/, rà soát nội dung trước khi chia sẻ vì HTTP có thể chứa byte tệp.
Nguồn tra trường [Wireshark TCP](https://www.wireshark.org/docs/dfref/t/tcp.html).

## Thao tác từng bước trên giao diện Wireshark
1. Mở Capture Options, nhìn đồ thị lưu lượng và IP ở card. Với LAN chọn Ethernet/Wi-Fi đang dùng theo ipconfig/Get-NetIPAddress. Với cùng máy chọn loopback Npcap, không chọn Wi-Fi để tìm lưu lượng localhost.
2. Bắt đầu capture trước lần kết nối mới. Nhấn Tìm node rồi lọc UDP, chọn request và reply có cùng nonce trong Packet Bytes. Trình bày đây là giao thức discovery riêng chạy trên UDP.
3. Xóa filter, nhập TCP port của nguồn, chọn một SYN. Dùng Follow TCP Stream để lấy chỉ số stream, sau đó lọc đúng stream và đối chiếu SYN/SYN-ACK/ACK. Seq/Ack có thể hiển thị tương đối từ 0/1 theo cấu hình Wireshark.
4. Lọc http.request, chọn GET manifest/chunk rồi xem method, URI, Host. Chọn response xem status, Content-Length và X-Chunk-SHA256. Có thể cần Decode As HTTP cho cổng tùy chọn.
5. Bắt đầu lượt HTTPS riêng, lọc tls.handshake. Chỉ ra ClientHello/ServerHello và Application Data. Nếu không nhìn thấy Certificate trong TLS 1.3, giải thích phần handshake đã mã hóa, không kết luận server thiếu chứng thư.
6. Khi đang tải, ghi thời điểm dừng nguồn A, lọc hai IP nguồn và so request mới đến B với log ứng dụng. RST/FIN/retransmission có thể có hoặc không tùy cách dừng, kết nối cũ và timeout.
7. File, Save As lưu pcapng trong evidence/. Có thể Export Specified Packets cho các gói đã chọn. Ghi filter, card, IP/cổng và thời gian cạnh ảnh, không sửa nội dung packet để tạo minh chứng.

## Cách giải thích ảnh trước giảng viên
Ảnh handshake chỉ ra hai IP/cổng và ba cờ theo thứ tự, sau đó liên hệ Wire/HttpServer và trách nhiệm hệ điều hành. Ảnh UDP chỉ ra nonce giống nhau, cổng tạm phía hỏi và port dịch vụ trong phản hồi, liên hệ PeerDiscovery. Ảnh HTTP chỉ ra ID/index và byte phản hồi, liên hệ manifest/hash. Ảnh TLS giải thích lớp bảo vệ HTTP và trạng thái HTTPS thực tế. Ảnh failover phải có mốc dừng A và request đến B, cùng snapshot khối giữ nguyên. Ảnh SHA-256 chứng minh nội dung nhận khớp tệp đã chọn, không tự chứng minh danh tính nguồn.

Display filter tham khảo bổ sung cho LAN cùng cổng 8080 là tcp.port == 8080, udp.port == 8080 và ip.addr == IP_THUC. Thay IP_THUC bằng IP thật trong thanh filter. Capture filter tương ứng cổng là tcp port 8080 or udp port 8080, không nhập nguyên cú pháp display filter vào ô capture.
