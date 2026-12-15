# Phiếu demo · Toàn thao tác, Vũ giải thích

**Slide 26 · 4–5 phút · Một laptop · PowerShell tại D:\DoAnLapTrinhMang**

Chuẩn bị JAR mới, cổng 8081–8083 trống, hai cửa sổ PowerShell. Nếu đang dùng F6, dùng Stop và Run đúng profile thay cho phím của script.

~~~powershell
.\demo.ps1 -SizeMiB 128 -FirstPort 8081
~~~

Ghi **Session data**. Mở **http://127.0.0.1:8083**. Mỗi chữ dưới đây nhập tại script rồi Enter.

| Thao tác | Chỉ cho giảng viên |
|---|---|
| 8081-8082 → Tìm node → Lưu nguồn → Tìm tệp | UDP tìm địa chỉ. Một tệp có hai nguồn. |
| Theo thứ tự, luân phiên nguồn → 1024 → Lưu điều chỉnh → Tải tệp | A và B đều cấp khối. |
| A tắt | B tăng thêm khối. |
| B tắt | Chờ nguồn, số lần thử lại tăng. |
| B bật | Tự tải tiếp. Ghi A ___ B ___ Tổng ___. |
| R tắt → đợi → R bật → F5 | Tạm dừng. Ghi A ___ B ___ Tổng ___. |
| A bật → Tiếp tục | Hoàn tất, 128 khối, 128 MiB. |
| So SHA-256 ở cửa sổ 2 | Hai hash giống nhau, tổng A + B = 128. |
| Q | Dừng phiên script. Quay lại slide 27. |

~~~powershell
$d = Read-Host 'Session data'
Get-FileHash "$d\sample-demo.bin","$d\receiver\downloads\*-sample-demo.bin"
~~~

Nếu UDP thiếu, nhập riêng từng dòng http://127.0.0.1:8081 và http://127.0.0.1:8082. Nếu dùng F6, xem [đường dẫn so hash](HUONG_DAN_DEMO_1_LAPTOP.md). Giữ phiên nếu có sai lệch.
