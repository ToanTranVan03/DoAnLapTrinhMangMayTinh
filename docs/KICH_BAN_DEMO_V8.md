# LAN Transfer · Demo ở slide 26

**Toàn thao tác, Vũ giải thích.** Phần nói của Vũ trên slide này dự kiến 28 giây trong tổng 12 phút. Dành riêng 4–5 phút cho thao tác và chờ truyền. Nếu còn dưới hai phút, dùng ảnh đã lưu và nói rõ nguồn ảnh.

## Chuẩn bị trước giờ báo cáo

Mở hai cửa sổ PowerShell tại gốc dự án. Cửa sổ thứ nhất chạy [demo.ps1](../demo.ps1), cửa sổ thứ hai so hash. Dùng JDK 21 trở lên, ưu tiên chuẩn bị sẵn `target/lan-transfer.jar`. Nếu thiếu JAR, script sẽ gọi [build.ps1](../build.ps1). Chuẩn bị ít nhất 1 GiB trống cho mỗi phiên mới. Không chạy Clean khi đang dùng JAR.

```powershell
Set-Location -LiteralPath 'D:\DoAnLapTrinhMang'
java -version
Test-Path -LiteralPath .\target\lan-transfer.jar
Get-NetTCPConnection -State Listen -LocalPort 19881,19882,19883 -ErrorAction SilentlyContinue
Get-NetUDPEndpoint -LocalPort 19881,19882,19883 -ErrorAction SilentlyContinue
```

Nếu có tiến trình đang giữ cổng, chọn ba cổng liên tiếp khác còn trống và đổi cả tham số lẫn URL. Khi chuẩn bị V8, 8081–8083 đang bận. Các ảnh Web trong slide dùng cổng của phiên cũ. Cổng 19481–19482 chỉ thuộc lượt đo 12 MiB.

**Chạy thử trước buổi báo cáo** bằng lệnh đã kiểm tra dưới đây. Lệnh tự tạo phiên, tìm hai nguồn bằng UDP, tải tệp, đối chiếu SHA-256, dọn khối tạm của phiên thử và kiểm tra khởi động lại A, R sau khi hoàn tất. Đợi PASS và các tiến trình thoát.

```powershell
.\demo.ps1 -SizeMiB 128 -FirstPort 19881 -SmokeTest
```

**Mở phiên trình diễn riêng** bằng lệnh đã chạy trong đợt kiểm tra V8. Giữ cửa sổ này mở. Script tạo dữ liệu mới theo phiên, chạy A rồi B rồi R, xác minh hai nguồn có cùng tệp và dừng ở lời nhắc A / B / R / Q.

```powershell
.\demo.ps1 -SizeMiB 128 -FirstPort 19881
```

Mở A tại [19881](http://127.0.0.1:19881), B tại [19882](http://127.0.0.1:19882) và R tại [19883](http://127.0.0.1:19883). Ghi lại đường dẫn sau dòng **Session data** của phiên đang chạy. Dùng đúng thư mục này khi đối chiếu. Phiên CLI dùng `sample-demo.bin`, ảnh NetBeans dùng `sample-128MiB.bin`. Không ghép số liệu hai phiên.

## Các bước trên lớp

Mỗi lần chuyển trạng thái, nhập đúng một chữ trong cửa sổ thứ nhất rồi nhấn Enter. Cùng một chữ vừa dùng để dừng vừa dùng để bật lại. Chờ thông báo trước khi thao tác tiếp.

| Dự kiến | Toàn thực hiện | Vũ chỉ và giải thích |
|---|---|---|
| 20 giây | Mở R. Nếu cần, chọn Tìm node, dải 19881–19882, lưu hai địa chỉ rồi Tìm tệp. | Cùng một ID có hai nguồn. UDP chỉ giúp tìm địa chỉ. |
| 20 giây | Chọn round-robin, nhập 1024 KiB/s, lưu thiết lập rồi nhấn Tải tệp. | Tệp 128 MiB có 128 khối. Nhìn cột khối đã lưu của cả A và B. |
| 15 giây | Khi mỗi nguồn đã cấp ít nhất một khối, nhập `A`. | Chờ số khối B tăng. Một lỗi kết nối riêng lẻ chưa chứng minh chuyển nguồn thành công. |
| 15–25 giây | Khi còn nhiều khối thiếu, nhập `B`. Ghi số khối khi R vào WAITING. | Khi cả hai nguồn ngắt, tiến độ đứng lại và retry tăng. Có thể còn yêu cầu đang hoàn tất. |
| 15 giây | Nhập `B` để bật lại. Chờ số khối tăng. | R tự thử lại khi vẫn đang chạy. |
| 20–30 giây | Nhập `R` để dừng, đợi xác nhận, nhập `R` lần nữa. Làm mới trang bằng F5. | R kiểm tra khối trong cùng kho, mở phiên dở ở PAUSED. Đọc số khối thật, không áp mốc 7/12 của lượt F. |
| 90–130 giây | Nhập `A` để bật lại. Tại R nhấn Tiếp tục. Chờ COMPLETED. | Khối thiếu được tải tiếp. Thời gian phụ thuộc số khối đã lưu. Có thể mở slide 21 trong lúc chờ. |
| 25 giây | So hash trong cửa sổ thứ hai. Sau khi xác minh, nhập `Q` ở cửa sổ thứ nhất. | Đọc kết quả so sánh. Quay lại slide 27 và tiếp tục bấm giờ phần nói. |

## Kiểm tra SHA-256

Trong PowerShell thứ hai, chạy phần dưới và dán đường dẫn thư mục phiên khi được hỏi. Đoạn so sánh đã được kiểm tra trên tệp của phiên ngắt nguồn. Chỉ kết luận khi có COMPLETED và kết quả cuối là `True`.

```powershell
$session = Read-Host 'Dán đường dẫn Session data của phiên demo'
$sample = Join-Path $session 'sample-demo.bin'
$folder = Join-Path $session 'receiver\downloads'
$files = @(Get-ChildItem -LiteralPath $folder -File -Filter '*-sample-demo.bin')
if ($files.Count -ne 1) { throw 'Cần đúng một tệp nhận trong phiên này.' }
$sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $sample).Hash
$receivedHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $files[0].FullName).Hash
$sourceHash
$receivedHash
$sourceHash -eq $receivedHash
```

## Khi demo gặp lỗi

- **Không tìm thấy máy.** Kiểm tra cổng thực tế. Nếu script đã sẵn sàng nhưng UI thiếu nguồn, nhập hai URL A và B, mỗi dòng một URL rồi lưu. Nếu script dừng ở bước tìm UDP, kiểm tra cổng và cấu hình mạng trước khi chạy lại.
- **Đã tải xong trước lúc ngắt.** Không xóa dữ liệu. Dùng Q để kết thúc đúng phiên, tạo phiên mới và đặt giới hạn trước khi tải.
- **R không vào PAUSED.** Kiểm tra R có dùng đúng phiên và còn khối thiếu trước khi dừng hay không. Tránh mở một phiên script mới để mô phỏng resume.
- **Bộ đếm không cộng đủ.** Nếu `historyCoverage` là `checkpoint-gap`, lịch sử đóng góp thiếu một phần. Đọc số khối xác minh và so hash. Không tự gán khối thiếu thống kê cho nguồn nào.
- **Hash lệch hoặc lỗi truyền.** Giữ hiện trạng, nêu rõ chưa xác minh thành công. Chuyển sang [ảnh đang tải](images/demo/07-dang-tai-hai-nguon.png), [ảnh chờ](images/demo/12-mat-hai-nguon-waiting.png), [ảnh mở lại R](images/demo/14-restart-may-nhan-phuc-hoi.png) và [ảnh hoàn tất](images/demo/15-hoan-thanh-sha256.png).
- **Thiếu thời gian.** Vũ nói “Đây là ảnh đã lưu trên một laptop. Em dùng ảnh để giải thích quá trình, còn phiên đang chạy chưa có kết quả cuối.” Dùng [timeline lượt F](wireshark/timeline.csv) khi giải thích bảy khối giữ lại và năm khối tải tiếp.

[Checklist](CHECKLIST_TRUOC_BAO_CAO_V8.md) · [Thử nghiệm V8](progress/PROMPT_26_HUTECH_V8.md) · [Phương án NetBeans](DEMO_NETBEANS_V4.md)
