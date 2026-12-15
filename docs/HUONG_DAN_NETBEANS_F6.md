# Mở và chạy LAN Transfer bằng NetBeans 22

**Nhóm 6 · 15/12/2026.** Trong ZIP giảng viên mở SOURCE, trong ZIP source mở thư mục gốc. Dùng JDK 22. Muốn tạo mẫu mới, chạy `powershell -NoProfile -ExecutionPolicy Bypass -File .\prepare-netbeans-demo.ps1` trong bản giải nén trống trước F6. Không chạy trên kho báo cáo. Chọn RunSourceA, RunSourceB và RunReceiverR lần lượt, mỗi lần F6. Kiểm tra A xanh dương, B tím, R xanh ngọc trên 8081, 8082, 8083. RunDefault dùng 8080. Kết quả bấm F6 trước đây trên máy phát triển và kiểm tra CLI từ ZIP được phân biệt trong [nhật ký](progress/PROMPT_38_DONG_GOI_NHOM_6.md).

## Phiên phục hồi trước

Người dùng đã xác nhận F6 của ba profile A/B/R và phục hồi thành công. [Lần chạy thực tế](THUC_NGHIEM_NETBEANS_F6.md) dừng R khi cả hai nguồn còn tắt. Bật riêng B sau khi R vào PAUSED.

**Đích kiểm tra tại máy** là ba tab Output còn chạy đồng thời, đúng địa chỉ và đúng thư mục. [Nhật ký](progress/PROMPT_28_NETBEANS_DEMO.md) phân biệt kiểm thử Maven với phím F6. Dành 10 phút tập trước giờ chiếu.

## Sau khi cập nhật profile

1. Nếu dự án đang mở, lưu phần đang soạn, nhấp phải **DoAnLapTrinhMang → Close**. Chọn **File → Open Project** rồi mở lại thư mục chứa pom.xml. Chọn lại dự án làm Main Project nếu cần.
2. Chọn **Set Configuration → RunSourceA**. Nếu còn tên có khoảng trắng, kiểm tra đúng thư mục dự án, đóng và mở lại IDE. Không cần xóa kho demo hoặc cấu hình người dùng.
3. Nhấn **F6**. Trong Output, tham số profile phải liền tên, ví dụ `-PRunSourceA` hoặc `-P RunSourceA`. Đợi 8081 rồi chọn **RunSourceB → F6**, đợi 8082 và chọn **RunReceiverR → F6**. Giữ các lượt trước chạy.
4. Nếu gặp `Unknown lifecycle phase`, xem dòng lệnh đầu Output. Kiểm tra Properties → Actions → Run project có đối số profile cũ nhập tay hay không. Sao lưu tùy chỉnh trước khi bỏ đối số cũ. Dùng profile trên thanh công cụ, không thêm -P vào ô Arguments của ứng dụng.

[Nhật ký sửa lỗi](progress/PROMPT_30_NETBEANS_F6.md) ghi riêng kết quả CLI trước khi người dùng xác nhận F6.

## 1. Kiểm tra trước khi mở IDE

Mở PowerShell trong thư mục chứa [pom.xml](../pom.xml). Nhấp thanh địa chỉ File Explorer, sao chép đường dẫn rồi dùng Set-Location nếu đặt dự án ở ổ khác.

~~~powershell
Set-Location -LiteralPath 'D:\DoAnLapTrinhMang'
java -version
javac -version
Get-NetTCPConnection -State Listen -LocalPort 8080,8081,8082,8083 -ErrorAction SilentlyContinue
Get-NetUDPEndpoint -LocalPort 8080,8081,8082,8083 -ErrorAction SilentlyContinue
~~~

Không có dòng cổng nghĩa là chưa thấy tiến trình giữ cổng đó. Nếu bận, xem [xử lý sự cố](XU_LY_SU_CO_KHI_BAO_CAO.md). Khi chưa có tiến trình dùng target, chạy `.\build.ps1 -Test` để cập nhật JAR. Đợi đủ bảy bộ PASS. F6 dùng classes qua Maven. Script demo dùng JAR nên phải build lại nếu đã sửa nguồn.

**Phiên gốc trên máy này đã hoàn tất.** Muốn tập lại, chọn mẫu có ID mới theo [hướng dẫn V9](KICH_BAN_DEMO_V9.md). Kiểm tra A và B trả cùng Hash. R cần có hai URL 8081, 8082 và chưa hoàn tất tệp sắp trình diễn.

~~~powershell
Get-FileHash .\data-netbeans-A\shared\sample-128MiB.bin, .\data-netbeans-B\shared\sample-128MiB.bin
Get-Content .\data-netbeans-R\peers.txt
Get-Content .\data-netbeans-R\settings.properties
Get-ChildItem .\data-netbeans-R\transfers -ErrorAction SilentlyContinue
~~~

Trên bản sao mới **chưa có cả ba kho**, chạy `.\prepare-netbeans-demo.ps1` một lần trước F6. Script tạo cùng mẫu 128 MiB ở A và B, R giới hạn 1024 KiB/s. Nếu báo Existing data preserved, kiểm tra kho hiện có. Muốn lượt sạch, dùng [demo theo phiên](HUONG_DAN_DEMO_1_LAPTOP.md) hoặc chuẩn bị bản sao dự án mới.

## 2. Mở đúng dự án

1. Mở Apache NetBeans 22 → File → Open Project (Ctrl+Shift+O). Chọn thư mục D:\DoAnLapTrinhMang chứa pom.xml → Open Project. Đợi quét xong. Trong Window → Projects, chọn DoAnLapTrinhMang. Nếu IDE đang đặt dự án khác làm Main Project, dùng chuột phải trên đúng dự án → Run để kiểm tra trước khi đổi Main Project cho F6.
2. Tools → Java Platforms, kiểm tra JDK đầy đủ 21 hoặc 22. Tools → Options → Java → Maven, xem Maven Home. Máy này có Maven 3.9.6 đi kèm IDE. Không cần thêm mvn vào PATH. Trong Project Properties → Libraries kiểm tra Java Platform nếu mục này hiện. Lần đầu trên máy mới cần Internet để Maven lấy plugin. Khi có cờ lỗi, đọc dòng ERROR đầu tiên trong Output.
3. Mở Project Files → pom.xml và [nbactions.xml](../nbactions.xml). Maven biên dịch release 21, UTF-8, không có thư viện ứng dụng ngoài JDK. Kiểm tra Properties → Run hoặc Actions → Run project. Main class là `vn.doan.laptrinhmang.Main`, thư mục làm việc là gốc dự án. Run gọi `process-classes` rồi `org.codehaus.mojo:exec-maven-plugin:3.1.0:exec`. Để profile cấp đối số. Không nhập cứng 8081 cho tất cả. Sao lưu cấu hình cá nhân nếu cần sửa.
4. Window → Output. Chọn cấu hình trên thanh công cụ hoặc chuột phải dự án → Set Configuration. Với laptop có phím đa phương tiện, dùng Fn+F6.

| Cấu hình | Đối số ứng dụng sau khi Maven thay biến |
|---|---|
| RunDefault | `--port 8080 --bind 127.0.0.1 --data data` |
| RunSourceA | `--port 8081 --bind 127.0.0.1 --data data-netbeans-A` |
| RunSourceB | `--port 8082 --bind 127.0.0.1 --data data-netbeans-B` |
| RunReceiverR | `--port 8083 --bind 127.0.0.1 --data data-netbeans-R` |

## 3. Tự xác nhận F6

- [ ] Chọn RunSourceA, chọn dự án và nhấn F6. Output phải có `LAN Transfer | http://localhost:8081` và dòng Data kết thúc bằng data-netbeans-A. Mở [A](http://127.0.0.1:8081). Server đang phục vụ nên lệnh vẫn chạy.
- [ ] Giữ A chạy. Chọn RunSourceB → F6. Đối chiếu 8082 và data-netbeans-B, mở [B](http://127.0.0.1:8082). Làm mới A để chắc chắn A vẫn hoạt động.
- [ ] Chọn RunReceiverR → F6. Mở [R](http://127.0.0.1:8083), kiểm tra data-netbeans-R và cả ba tab. Nếu IDE hỏi dừng lượt trước, hủy yêu cầu đó và dùng cách bên dưới.
- [ ] Thực hiện [các bước trên Web](HUONG_DAN_DEMO_1_LAPTOP.md#web). Dừng bằng nút Stop ở đúng Output đã đối chiếu cổng. Mở lại bằng đúng profile và F6. Kiểm tra lại cổng sau Stop. Cuối buổi dừng từng lượt.

**Nếu IDE chỉ giữ một lượt**, dùng F6 cho R. Khi A và B đã dừng, mở hai PowerShell ở gốc, mỗi cửa sổ chạy một lệnh dưới đây. Ctrl+C chỉ tại cửa sổ nguồn cần dừng. Mũi tên lên rồi Enter để chạy lại.

~~~powershell
java -jar target/lan-transfer.jar --bind 127.0.0.1 --port 8081 --data data-netbeans-A
java -jar target/lan-transfer.jar --bind 127.0.0.1 --port 8082 --data data-netbeans-B
~~~

Ghi lại profile, cổng, dòng Data, kết quả tải và phiên bản IDE ở Help → About. Chỉ đánh dấu đạt F6 sau khi chạy từ IDE.
