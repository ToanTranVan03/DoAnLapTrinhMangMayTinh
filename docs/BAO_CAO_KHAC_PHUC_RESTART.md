# Khôi phục thống kê nguồn sau khi khởi động lại máy nhận

Ngày 15/12/2026 · [Nhật ký thử nghiệm](progress/PROMPT_27_KHAC_PHUC_RESTART.md) · [Mốc trước sửa](progress/PROMPT_26_HUTECH_V8.md)

**Kết luận.** Máy nhận R có thể lưu khối hợp lệ trước khi lưu bộ đếm nguồn tương ứng. Dừng cưỡng bức R trong khoảng này làm thiếu lịch sử đóng góp. Phiên cũ có đủ 128 khối, nhưng trên đĩa chỉ có 127 lượt đóng góp. Lượt chạy mới sau sửa ghi đủ 128. Hai tệp đầu ra có cùng SHA-256.

## Đối chiếu phiên gốc

Đọc phiên cục bộ `20261215-131823-d72315`. Dùng hashlib kiểm tra độc lập từng tệp với manifest và băm toàn tệp sau ghép. Cả 128 khối đều hợp lệ. Tệp mẫu, manifest và đầu ra đều khớp. Trong `statistics.properties`, A có 61 khối (63 963 136 byte), B có 66 (69 206 016 byte). Tổng 133 169 152 byte thiếu đúng 1 MiB so với 134 217 728 byte thực tế. API lấy số hoàn thành từ các khối đã xác minh và số theo nguồn từ bộ đếm. Sai lệch đã có trong dữ liệu thống kê lưu trên đĩa, trước bước hiển thị.

| Quan sát Prompt 26 | Khối hợp lệ | A | B | Chưa rõ nguồn |
|---|---:|---:|---:|---:|
| Chờ nguồn | 9 | 2 | 7 | 0 |
| B trở lại, trước khi dừng R | 10 | 2 | 8 | 0 |
| R khởi động lại, PAUSED | 10 | 2 | 7 | 1 |
| COMPLETED, checkpoint-gap | 128 | 61 | 66 | 1 |

Theo thời gian sửa tệp tại máy (UTC+7), chín khối đầu theo thứ tự 0, 2, 3, 1, 6, 5, 7, 4, 10 đã có lúc 13:18:39.348. Sau mốc nhật ký lần hai của B (13:18:42.325), chỉ có `11.chunk` (13:18:46.648) trước mốc nhật ký lần hai của R (13:18:48.408). Mốc của A là 13:18:49.874, khối 8 xuất hiện lúc 13:18:54.396.

**Khả năng cao là khối chỉ số 11** (đếm từ 0, ghi thứ mười). Bộ đếm B giảm một. Thời gian sửa tệp và chênh lệch bộ đếm là bằng chứng gián tiếp. Manifest chỉ xác nhận nội dung, `chunkOrigins` ở RAM, 25 sự kiện cuối không còn bản ghi đầu phiên. Journal Wireshark của lượt 12 MiB thuộc phiên khác. Không có bản ghi bền vững ghép chỉ số 11 với B để truy ghi. Giữ nguyên phiên gốc.

## Nguyên nhân và cách sửa

Ở bản baebfcb, sau xác minh, mỗi luồng ghi tệp khối rồi cập nhật bộ đếm trong bộ nhớ có khóa. Vòng tải đợi `invokeAll` kết thúc cả đợt (tối đa bốn khối) mới checkpoint. [Demo](../demo.ps1) dùng Kill nên không bảo đảm chạy finally. Sau khi mở lại, `validateSaved` nhận khối đúng băm còn `restoreStatistics` đọc ảnh chụp cũ. Tái hiện trên bản cũ 16 MiB khi dừng giữa đợt đầu, các tệp 0, 1, 2 còn nguyên, A/B từ 2/1 thành 0/0, PAUSED có 3 khối và checkpoint-gap.

Trong [DownloadJob.java](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), tải mạng và kiểm tra băm vẫn song song. `commitChunk` dùng cùng khóa với checkpoint cho từng phiên tải để luồng khác không ghi đè dấu chờ.

1. Ghi bộ đếm trước khối kèm `pendingFile`, `pendingIndex`, `pendingPeer` vào cùng tệp thống kê.
2. Công bố khối qua `Wire.atomicWrite`, cộng đúng kích thước thực nhận rồi lưu checkpoint bỏ dấu chờ.
3. Khi mở lại, `restorePending` kiểm tra manifest, chỉ số, địa chỉ nguồn và kết quả xác minh tệp. Nếu đã có khối hợp lệ, cộng một lần từ bộ đếm gốc. Nếu khối thiếu hoặc hỏng, không cộng. Đọc lại cùng ảnh chụp cho cùng kết quả. Byte phục hồi không tính vào lưu lượng tiến trình mới.

Giữ định dạng 1 với trường tùy chọn và giao thức cũ. Khi thiếu bằng chứng, giữ khoảng trống. [Kiểm thử hồi quy](../src/test/java/vn/doan/laptrinhmang/AcceptanceRegressionTest.java) dựng các trạng thái trước và sau khi ghi khối cuối dài 7 byte, kể cả sai manifest, tệp hỏng, đọc lặp và checkpoint cũ.

## Demo mới 128 MiB trên loopback

Chạy [demo.ps1](../demo.ps1) với `-SizeMiB 128 -FirstPort 20781`, round-robin, 1 024 KiB/s. Điều khiển riêng ba JVM thử nghiệm. Mỗi khối dài 1 MiB.

| Mốc | Đủ trên R | A | B | Chưa rõ | Retry quan sát |
|---|---:|---:|---:|---:|---:|
| Hai nguồn | 4 | 2 | 2 | 0 | — |
| Ngắt A, B tiếp tục | 10 | 2 | 8 | 0 | — |
| Ngắt cả hai, WAITING | 10 | 2 | 8 | 0 | 10 → 18 |
| B trở lại, trước khi dừng R | 14 | 2 | 12 | 0 | 25 |
| Mở lại R, PAUSED | 14 | 2 | 12 | 0 | 23 |
| Bật A và tiếp tục, COMPLETED | 128 | 59 | 69 | 0 | 23 |

A cung cấp 61 865 984 byte, B cung cấp 72 351 744 byte. Tổng 134 217 728 byte, 128/128 tệp khối khớp manifest, `historyCoverage=complete`, không còn dấu chờ, `failedRequests=23`. SHA-256 toàn tệp 128 MiB trước và sau sửa đều là

`896fe857be65caf0fa91109505179b630debff44308fd9062ba55b380f8b6df9`

Lượt bình thường với `-FirstPort 20831 -SmokeTest` đạt kiểm tra UDP và SHA-256, A/B mỗi bên 64 khối (67 108 864 byte), 0 lỗi. Smoke test dọn khối tạm, đối chiếu độc lập từng khối ở lượt có ngắt nguồn.

## Giới hạn

Retry có thể phát sinh sau checkpoint cuối và mất khi dừng cưỡng bức (25 xuống 23, phiên cũ 27 xuống 21). Bản sửa chỉ bảo vệ đóng góp khối đã nhận. Hai lần ghi thống kê mỗi khối làm tăng I/O, chưa đo chi phí. Chưa thử mất điện. Các tổng theo nguồn là lịch sử nhận, không dùng phép trừ để suy số khối chưa rõ nếu tệp từng bị sửa ngoài ứng dụng rồi tải lại. Các lượt trong bảng không có tải lại do hỏng tệp.
