# LAN Transfer · Phòng thực hành loopback

Ngày 15/12/2026 · Windows 10 Pro 22H2 x64 · JDK 21.0.9 · TShark và Dumpcap 5.0.0 · Npcap 1.89. Mục tiêu là nối từng bằng chứng trên mạng với quyết định chọn nguồn, kiểm tra toàn vẹn và phục hồi của ứng dụng.

1. [Báo cáo và bảng số liệu](BAO_CAO_THUC_NGHIEM.md)
2. [Phân tích UDP, TCP, HTTP và mã Java](PHAN_TICH_TCP_UDP_HTTP.md)
3. [Chọn đúng frame để chụp](HUONG_DAN_CHUP_MINH_CHUNG.md)
4. [Kịch bản nói khi mở từng minh chứng](KICH_BAN_THUYET_TRINH.md)
5. [Câu hỏi phản biện](CAU_HOI_PHAN_BIEN.md)

## Giai đoạn 15 · HTTP, HTTPS và mTLS

[Đọc kết quả](../progress/PROMPT_15_CAPTURE_TLS.md) · [Mở bản thu và chụp ảnh](HUONG_DAN_CAPTURE_TLS.md) · [So sánh](tls15_summary.csv) · [Stream và bộ mã](tls15_handshakes.csv)

## Giai đoạn 13 · Mở dữ liệu trên laptop

Từ thư mục project, mở các tệp cục bộ dưới đây bằng File → Open trong Wireshark. Tệp thô ở evidence/ đã được Git bỏ qua. Không tải chúng lên kho công khai.

| Ký hiệu | Tệp chính | Dùng cho |
|---|---|---|
| U | evidence/ws-midterm-01/01-udp-discovery.pcapng | Tìm node |
| M | evidence/ws-midterm-02/04-multisource.pcapng | Bắt tay, HTTP, manifest và tải hai nguồn |
| F | evidence/ws-midterm-02/05-failover.pcapng | Mất nguồn, WAITING, khôi phục và khởi động lại |

Các giai đoạn dùng chung kết nối được giữ liền mạch để giữ nguyên frame và stream. Hai tệp 04 và 05 trong ws-midterm-01 là lượt ban đầu, không dùng số frame của chúng cho M hoặc F. Riêng bản 04 đầu bị rơi 74 gói khi thu.

## Bảng có thể chia sẻ

[Danh sách và SHA-256 các capture](captures.csv) · [UDP](udp.csv) · [TCP](tcp.csv) · [HTTP](http.csv) · [12 chunk](chunks.csv) · [Mốc ứng dụng](timeline.csv) · [Nhật ký chọn lọc](journal.csv)

Cột file 04 và 05 trong bảng TCP/HTTP chỉ lần lượt M và F. Frame đánh số lại ở mỗi tệp. Thời gian UTC+7. Mốc ứng dụng do công cụ quan sát trạng thái, có độ trễ thăm dò. Riêng journal.csv giữ timestamp UTC của Java có hậu tố Z. Cộng 7 giờ khi đối chiếu với timeline.csv. Không đưa nội dung nhị phân hay thông tin quản trị vào bảng.

## Thiết kế và cách lặp lại

~~~mermaid
flowchart LR
 R["R · 19483"] -->|"HTTP GET qua TCP"| A["A · 19481"]
 R -->|"HTTP GET qua TCP"| B["B · 19482"]
 A -->|"Khối đã yêu cầu"| R
 B -->|"Khối đã yêu cầu"| R
~~~

1. Kiểm tra cổng rảnh cả TCP và UDP, dùng thư mục mới cho từng JVM. Ở đây dùng Main của target/lan-transfer.jar với --bind 127.0.0.1, --port riêng và --data riêng. Mỗi nguồn có shared/lab12.bin giống nhau, 12 MiB dữ liệu giả ngẫu nhiên không chứa tệp cá nhân. Kiểm tra Get-FileHash ở cả hai trước khi chạy. R1 và R2 là hai thư mục nhận riêng.
2. Dùng dumpcap -D xác định tên thiết bị **&#92;Device&#92;NPF_Loopback**. Chỉ chọn thiết bị này. Bắt đầu trước khi tạo kết nối. Không dùng giao diện Wi-Fi/Ethernet. Đặt tự dừng theo thời gian và 48000 kB mỗi tệp. Bộ đệm M/F là 64 MiB. Các dòng dưới là **capture filter**, không dán vào ô Display Filter.

~~~text
ip and src host 127.0.0.1 and dst host 127.0.0.1 and udp and (port 19381 or port 19382) and udp[8:4] = 0x4c414e46
ip and src host 127.0.0.1 and dst host 127.0.0.1 and tcp and (port 19481 or port 19482)
~~~

3. U dùng bộ cổng 19381–19383 trong 5 giây. Thực hiện Tìm node trên R với phạm vi 19381-19382. Chức năng cũng gửi broadcast tới địa chỉ quảng bá có sẵn. Bộ lọc chỉ nhận bản tin loopback bắt đầu bằng LANF. Không suy luận kết quả broadcast từ U.
4. M dùng cổng 19481–19483 trong 17 giây. Cấu hình hai URL nguồn trên R1, chọn rarest-first và 1536 KiB/s, Tìm tệp → Tải tệp. F dùng R2 mới, round-robin và 384 KiB/s, cửa sổ thu 78 giây. Dừng A khi cả hai đã đóng góp, dừng B khi B đã tải thêm, chờ hai lần WAITING, bật B, tạm dừng sau khi tiến độ tăng, khởi động lại R2 cùng kho rồi Tiếp tục.
5. Thao tác thực tế gọi API của các nút trên R bằng bộ điều khiển thử nghiệm. Cổng điều khiển R bị loại khỏi capture. Không mở trình duyệt tới A/B trong lúc thu. Dùng bộ đếm /api/status của dashboard, nhật ký và hash tệp trên đĩa để kiểm tra. Dừng đúng các JVM thử. Không thay đổi cấu hình hệ thống.

Các tệp lab.py trong evidence là bản ghi công cụ dùng riêng cho lượt đã chạy, không chạy lại tại chỗ vì dữ liệu đã tồn tại.
