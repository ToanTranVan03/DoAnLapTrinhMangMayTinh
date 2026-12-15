# Phiếu kiểm thử trên LAN thật

**Trạng thái ban đầu: chưa thực hiện.** Phiếu này dành cho nhóm ghi kết quả khi có các máy trong cùng LAN. Kết quả loopback trong project không tự điền thành kết quả LAN.

## Thông tin buổi chạy

- Ngày/giờ, người thực hiện và người kiểm tra: [chưa ghi].
- Kết nối Ethernet hay Wi-Fi, thiết bị mạng và điều kiện đáng chú ý: [chưa ghi].
- Tệp mẫu: [tên], byte: [kích thước], SHA-256: [hash bản gốc].

| Máy | Vai trò | OS / JDK | IPv4 / cổng | Kết quả mở node |
|---|---|---|---|---|
| A | Nguồn thứ nhất | [chưa ghi] | [IP_A]:8080 | Chưa kiểm tra |
| B | Nguồn thứ hai | [chưa ghi] | [IP_B]:8080 | Chưa kiểm tra |
| R | Máy nhận | [chưa ghi] | [IP_R]:8080 | Chưa kiểm tra |

Mỗi máy chạy `java -jar target/lan-transfer.jar --port 8080 --data data --bind 0.0.0.0`. Mở UI bằng localhost tại chính máy đó. A và B công bố bản sao cùng nội dung. Trên R, cấu hình `http://IP_A:8080` và `http://IP_B:8080`, thay IP bằng địa chỉ thật xem từ `ipconfig`. Các máy phải liên lạc được; xử lý quyền Java trên mạng Private khi cần theo cấu hình mạng của nhóm.

## Tiêu chí và kết quả

| Ca | Thao tác | Điều kiện đạt | Kết quả, minh chứng |
|---|---|---|---|
| LAN-00 | Nhấn Tìm node với đúng cổng của A/B | Tìm được A/B, không thêm chính R; nếu UDP bị chặn ghi rõ và dùng URL thủ công | Chưa kiểm tra |
| LAN-01 | R tìm tệp của A và B | Một ID gộp đúng 2 nguồn | Chưa kiểm tra |
| LAN-02 | R tải khi A và B hoạt động | Log cho thấy cả hai cung cấp khối; hash đầu/cuối khớp | Chưa kiểm tra |
| LAN-03 | Tắt A khi R đang tải | R chuyển sang B và hoàn tất, không về 0 | Chưa kiểm tra |
| LAN-04 | Tắt cả A và B khi còn khối thiếu | WAITING, số khối đã xác minh được giữ | Chưa kiểm tra |
| LAN-05 | Mở lại một nguồn | Phiên R đang chạy tự tải tiếp | Chưa kiểm tra |
| LAN-06 | Tắt/mở lại R với cùng thư mục data | Tải lại trang để lấy token mới, Tiếp tục chỉ tải khối thiếu | Chưa kiểm tra |
| LAN-07 | Đối chiếu tệp hoàn tất | Kích thước và SHA-256 giống tệp nguồn | Chưa kiểm tra |

Dùng tệp mẫu đủ lớn để kịp thao tác trước khi hoàn tất; mọi lần đo phải ghi rõ tệp và điều kiện. Chụp UI có tiến độ/log nguồn, thời điểm WAITING và thông báo hoàn tất. Không cần lộ token điều khiển trong ảnh.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DUONG_DAN_TEP_GOC'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DUONG_DAN_TEP_NHAN'
```

Thay placeholder bằng đường dẫn thật. Ghi cả kích thước byte, không chỉ nhìn tên/đuôi tệp.

## Đo hiệu năng nếu có thời gian

So sánh cùng một tệp trên cùng mạng: A duy nhất và A+B. Mỗi trường hợp dùng phiên tải mới, không lấy kết quả từ tệp đã hoàn tất. Lặp nhiều lượt, ghi thứ tự để nhận biết ảnh hưởng cache; giữ các điều kiện khác tương đương. Thời gian cần thống nhất tính cả hay loại trừ chuẩn bị/ghép/hash; công cụ đo loopback hiện tính từ bắt đầu tải đến COMPLETED.

| Lượt | Nguồn | Byte | Thời gian giây | MiB/s | Khối từ A/B | Hash |
|---|---|---:|---:|---:|---|---|
| [lượt] | [A hoặc A+B] | [chưa đo] | [chưa đo] | [chưa tính] | [chưa ghi] | Chưa kiểm tra |

`MiB/s = byte / 1048576 / giây`. Không dùng số loopback để điền bảng này. Nếu hai nguồn không nhanh hơn, ghi kết quả thật và xem giới hạn NIC/Wi-Fi, ổ đĩa, CPU hash hoặc đường truyền chung.
