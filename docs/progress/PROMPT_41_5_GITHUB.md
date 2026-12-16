# 16/12/2026 · Chia sẻ tệp, phục hồi và tài liệu bảo vệ

## Chạy từ mã nguồn

Dùng [hướng dẫn F6](../HUONG_DAN_NETBEANS_F6.md) hoặc [lệnh build](../../README.md). Mở Chia sẻ tệp trên máy nguồn, chọn tệp, xem tên và dung lượng rồi nhấn Công bố tệp. Có thể chọn lại, hủy hoặc nhập đường dẫn nếu máy không có môi trường đồ họa. Tệp nằm tại vị trí gốc.

[LocalFilePicker](../../src/main/java/vn/doan/laptrinhmang/LocalFilePicker.java) mở hộp thoại cục bộ. [LanNode](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) kiểm tra quyền quản trị và nguồn yêu cầu. [Giao diện](../../src/main/resources/web/index.html) tách bước chọn khỏi xác nhận chia sẻ. Maven và build.ps1 đều có FilePickerTest.

## Các phiên độc lập

| Môi trường | Khối giữ lại | Nhận thêm | A / B | Kết quả |
|---|---:|---:|---:|---|
| NetBeans F6, một máy | 52 | 76 | 14 / 114 | 128 MiB, ba mã SHA-256 khớp |
| Portable V1, hai laptop Windows | 52 | 76 | 14 / 114 | 128 MiB, SHA-256 hợp lệ theo ứng dụng |
| Portable V2, một laptop | 5 | 8 | 2 / 11 | 13 khối, tệp MP4 |

Trong phiên V1, A và B cùng máy gửi. Khi cả hai tiến trình dừng, R chờ ở 52 khối. Mở lại R, xác minh phần đã lưu và bật B để tải tiếp. Thời gian hoạt động 382,7 giây, 186 lượt thử lại và 118 lượt thử nguồn kế. F6 dùng tệp khác và lịch ngắt khác. Không xếp hạng tốc độ mạng từ hai lượt. Ảnh chờ ở 28 khối trên README thuộc phiên tự động riêng.

## Kiểm tra bản nguồn trước khi công bố

Dựng bản sao riêng trên Windows bằng PowerShell với build.ps1 -Test. Tám bộ đạt 411/411 điều kiện, gồm 59 của [FilePickerTest](../../src/test/java/vn/doan/laptrinhmang/FilePickerTest.java). DeploymentTest cố ý tạo một lượt thất bại để kiểm tra báo cáo lỗi. Bộ kiểm thử kết thúc với mã 0. Đây là kiểm tra CLI, chưa chạy lại NetBeans hoặc LAN trong lần cập nhật này.

Bước tiếp theo là kiểm tra V2 trên hai laptop và tách hai nguồn sang hai máy độc lập. [Lời thuyết trình](../bao-ve/KICH_BAN_V13.md) và [câu hỏi phản biện](../bao-ve/PHAN_BIEN.md) sử dụng tên vai trò thay cho địa chỉ LAN nội bộ. Các gói chạy, tài liệu Office và dữ liệu thử được lưu riêng.
