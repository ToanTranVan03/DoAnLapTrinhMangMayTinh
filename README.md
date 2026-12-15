# DoAnLapTrinhMang — LAN Transfer

**Trạng thái 13/12/2026:** đã có tải đa nguồn/phục hồi, HTTPS/mTLS, ưu tiên khối hiếm, giới hạn download tổng, lịch sử, bật/ngừng chia sẻ và benchmark nhiều lượt A/B/A+B. Bộ kiểm thử hiện gồm **262 assertion**. Xem [đo LAN và quản lý chia sẻ](docs/DO_LAN_VA_QUAN_LY_CHIA_SE.md), [điều chỉnh tải/xuất minh chứng](docs/TOI_UU_VA_MINH_CHUNG.md) và [cấu hình HTTPS](docs/TRIEN_KHAI_TIEP.md). Slide V2 là bản trước các phần mới này.

**Nhóm 1: Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.**

**Bản cập nhật 13/12:** tìm node qua UDP IPv4, chia sẻ khối khi đang tải, tự làm nguồn khi hoàn tất, dọn khối tạm có kiểm tra hash và giới hạn 4 phiên cả khi tiếp tục. Xem [chi tiết phần mã bổ sung](docs/BO_SUNG_MANG_PHAN_TAN.md).

Thành viên theo Excel: Trần Văn Toàn, Dương Gia Huy, Nguyễn Chí Tú, Nguyễn Dương Trường Vũ.

## Mở bằng NetBeans và VS Code

**Cùng một thư mục, cùng một project Maven.** NetBeans: File → Open Project → chọn `D:\DoAnLapTrinhMang`, rồi F6. VS Code: Open Folder cùng thư mục, rồi F5. Cả hai chạy `vn.doan.laptrinhmang.Main`, dùng Java 21+ và chung thư mục `data/`. Dừng phiên ở IDE này trước khi chạy IDE kia để không trùng cổng 8080.

Xem [hướng dẫn mở project ở cả hai IDE](docs/MO_BANG_NETBEANS_VSCODE.md). `nbactions.xml` cấu hình Run/Debug cho NetBeans; `.vscode/launch.json` cấu hình chạy cho VS Code. Các chức năng và slide vẫn giữ nguyên.

## Chạy nhanh trong VS Code

Cần **JDK 21 trở lên**. Script tìm JDK qua `JAVA_HOME`, đường dẫn `javac` hoặc thư mục `C:\Program Files\Java`; lệnh chạy JAR cần `java` trong PATH. Không cần thư viện Java ngoài, Maven, cơ sở dữ liệu hay Internet để build và chạy.

Mở Terminal PowerShell tại thư mục project:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
java -jar target/lan-transfer.jar
```

Mở **http://localhost:8080** trên chính máy vừa chạy. `ExecutionPolicy Bypass` ở lệnh trên chỉ áp dụng cho tiến trình build, không thay đổi cấu hình hệ thống. Có thể dùng **Terminal → Run Build Task** trong VS Code. F5 chạy cấu hình Java khi đã cài Java Extension Pack.

Trước khi build lại, dừng các node đang chạy bằng Ctrl+C. Windows có thể khóa JAR khi Java đang sử dụng. Chỉ chạy một lượt build trong cùng project tại một thời điểm.

Các tham số:

```powershell
java -jar target/lan-transfer.jar --port 8081 --data demo-data/source-a --bind 0.0.0.0
```

- `--port`: cổng HTTP, mặc định 8080.
- `--data`: thư mục dữ liệu riêng cho mỗi node, mặc định `data`.
- `--bind`: địa chỉ lắng nghe, mặc định `0.0.0.0` cho LAN. Dùng `127.0.0.1` khi chỉ demo một máy.
- Dừng node bằng Ctrl+C. Mỗi node chỉ chạy một tiến trình trên cùng thư mục dữ liệu.

## Demo ba node trên một máy

Cách chuẩn bị nhanh, gồm tệp mẫu và cấu hình nguồn:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo.ps1
```

Mở URL node R được in ra; trong terminal bấm A/B để tắt hoặc mở lại nguồn, R để tắt/mở lại máy nhận, Q để dừng demo. Xem [báo cáo tổng hợp giữa kỳ](docs/BAO_CAO_GIUA_KY.md) để trình bày cơ chế và đối chiếu yêu cầu. Nếu muốn tự mở từng terminal, làm theo các bước dưới đây.

Mở ba terminal, chạy lần lượt:

```powershell
java -jar target/lan-transfer.jar --port 8081 --data demo-data/source-a
java -jar target/lan-transfer.jar --port 8082 --data demo-data/source-b
java -jar target/lan-transfer.jar --port 8083 --data demo-data/receiver
```

1. Mở `http://localhost:8081` và `http://localhost:8082`. Công bố cùng một tệp bằng đường dẫn tuyệt đối. Có thể dùng hai bản sao ở hai vị trí khác nhau, miễn nội dung giống nhau.
2. Mở `http://localhost:8083`, nhập hai nguồn, mỗi nguồn một dòng:

   ```text
   http://127.0.0.1:8081
   http://127.0.0.1:8082
   ```

3. Nhấn **Lưu nguồn → Tìm tệp → Tải tệp**. Xem số khối do từng nguồn cung cấp và nhật ký.
4. Tệp đã xác minh nằm trong `demo-data/receiver/downloads/`. Tên có tiền tố 12 ký tự SHA-256 để phân biệt tệp trùng tên.

Loopback rất nhanh. Để quan sát việc ngắt nguồn bằng tay, dùng tệp lớn vừa dung lượng đĩa. Bộ kiểm thử tự động có nguồn chậm giả lập để kiểm tra gián đoạn ổn định.

## Chạy trên các máy trong LAN

Copy project hoặc JAR sang từng máy có JDK 21+. Hai máy nguồn công bố **cùng nội dung tệp**. Máy nhận nhập địa chỉ thật, ví dụ `http://192.168.1.10:8080` và `http://192.168.1.11:8080`. Dùng `ipconfig` để xem IPv4 của máy nguồn. Nếu Windows hỏi quyền Firewall, cho phép Java trên mạng Private đang dùng; không cần tắt Firewall. Các máy cần liên lạc được cùng mạng, không bật client isolation.

Giao diện điều khiển chỉ mở tại `localhost` của từng máy. Các endpoint `/peer/*` phục vụ dữ liệu cho LAN. Nhấn **Tìm tệp** để cập nhật danh sách; có thể nhấn **Tìm node** để khám phá qua UDP IPv4 trên các cổng đã chọn, hoặc nhập IP thủ công.

## Chức năng đã triển khai

- Một node vừa cung cấp tệp vừa tải tệp, không cần tracker trung tâm.
- Khối đã xác minh tự được chia sẻ, kể cả khi chưa đủ tệp hoặc đang tạm dừng tải. Tệp hoàn tất tự làm nguồn.
- Tìm node qua UDP IPv4 theo các cổng đã chọn, hoặc nhập URL thủ công.
- Nút Dọn khối tạm kiểm tra lại hash tệp hoàn tất trước khi xóa chunk; node vẫn chia sẻ từ tệp hoàn tất.
- Danh mục, manifest định danh bằng SHA-256 toàn tệp, tên Unicode, kích thước, SHA-256 từng khối 1 MiB.
- Gộp các nguồn có cùng ID, tải tối đa 4 khối song song mỗi phiên. Mặc định ưu tiên khối ít bản sao, luân phiên giữa các nguồn đang có khối; có chế độ theo thứ tự để so sánh.
- Timeout kết nối 2 giây, timeout đọc 6 giây. Nguồn lỗi hoặc khối sai sẽ chuyển sang nguồn kế tiếp.
- Khi tất cả nguồn lỗi, giữ các khối đúng và thử lại sau 2 giây. Khi nguồn trở lại, tự tải tiếp.
- Tạm dừng, tiếp tục. Sau khi tắt/mở lại node, khôi phục phiên ở trạng thái tạm dừng và kiểm tra lại các khối trên đĩa.
- Ghép và kiểm tra SHA-256 toàn tệp trước khi công bố hoàn tất. Hỗ trợ cả tệp rỗng và khối cuối ngắn.
- Nhật ký, đóng góp nguồn, tổng byte và thời gian hoạt động được lưu qua lần khởi động; UI hiển thị cả tốc độ lần chạy hiện tại và tốc độ trung bình đã lưu.
- API quản trị chỉ loopback, kiểm tra Host và token theo lần chạy. Peer không nhận đường dẫn tệp tùy ý.

## Kiểm thử

Để chạy kiểm thử và sinh minh chứng đo một nguồn/hai nguồn:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\midterm-check.ps1
```

Bảng đo nằm ở `docs/MINH_CHUNG_THUC_NGHIEM.md` và CSV cùng tên. Số liệu là loopback cùng máy, không phải benchmark LAN thật. Dừng các node dùng JAR trước khi lệnh này build lại.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Test
```

Kiểm thử chạy các HTTP server thật trên cổng loopback tạm: tải hai nguồn, hỏng dữ liệu, mất toàn bộ nguồn, phục hồi, khởi động lại, sửa khối lưu bị hỏng, tệp rỗng, tên Unicode, giới hạn chỉ số khối và bảo vệ API. Dữ liệu kiểm thử nằm trong `target/integration-*`, không đụng đến tệp của người dùng. Đây là kiểm thử cùng máy; cần chạy thêm trên LAN thật trước buổi báo cáo.

## Tài liệu giữa kỳ

- `docs/BAO_CAO_GIUA_KY.md`: báo cáo tổng hợp, các mục D1 và phần còn cần xác nhận.
- `docs/BO_SUNG_MANG_PHAN_TAN.md`: giao thức discovery và chức năng chia sẻ phần tệp, auto-seed, dọn chunk.
- `docs/MINH_CHUNG_THUC_NGHIEM.md`: kết quả đo thực tế khi chạy `midterm-check.ps1`.
- `docs/PHIEU_KIEM_THU_LAN.md`: mẫu ghi kết quả khi chạy trên các máy LAN thật.

- `docs/YEU_CAU_GIUA_KY.md`: đối chiếu từng ý trong Excel và phạm vi.
- `docs/THIET_KE.md`: kiến trúc, giao thức, thuật toán, HTTPS và giới hạn.
- `docs/KICH_BAN_DEMO.md`: các bước báo cáo, câu hỏi và trả lời gợi ý.
- `docs/KE_HOACH_NHOM.md`: phân công, timeline đề xuất để nhóm điều chỉnh.
- `docs/KET_QUA_KIEM_THU.md`: kết quả kiểm thử và phạm vi đã/chưa xác nhận.
- `docs/slides/`: bộ slide trình bày giữa kỳ.

## Cấu trúc mã

```text
src/main/java/vn/doan/laptrinhmang/
  Main.java          Điểm vào, tham số dòng lệnh
  LanNode.java       HTTP server, công bố tệp, khám phá qua IP, API
  Manifest.java      Metadata và SHA-256
  DownloadJob.java   Tải đa nguồn, lưu khối, phục hồi và ghép tệp
  Wire.java          HTTP client, JSON, ghi nguyên tử
  PeerDiscovery.java UDP IPv4 tìm node theo cổng
src/main/resources/web/index.html   Giao diện không phụ thuộc CDN
src/test/java/.../IntegrationTest.java
```

`pom.xml` giữ cấu trúc Maven cho VS Code. Máy hiện tại có JDK; script `build.ps1` là cách build được dùng để kiểm chứng, không cần tải Maven/plugin.

## Giới hạn hiện tại

HTTP mặc định truyền rõ. Có thể bật HTTPS/TLS và mTLS tùy chọn bằng cấu hình chứng thư/truststore, xem `docs/TRIEN_KHAI_TIEP.md`. SHA-256 giúp phát hiện dữ liệu không khớp manifest, không xác minh danh tính người gửi. Chỉ chia sẻ tệp phù hợp trên LAN tin cậy. Khối và bản ghép chiếm thêm dung lượng: nên còn ít nhất 2 lần kích thước tệp ở máy nhận, cộng các tệp hoàn tất cũ. Tệp nguồn phải ổn định khi chia sẻ. Giới hạn 100 GiB/tệp, 16 nguồn cấu hình, danh mục khám phá tối đa 500 ID/nguồn. Đã chia sẻ khối tải dở và có nút dọn khối tạm sau khi kiểm tra tệp hoàn tất. Đã có hủy/xóa phiên, giữ tệp hoàn tất; chưa đo tốc độ trên LAN thực. Tránh sửa trực tiếp dữ liệu `transfers/` khi ứng dụng đang chạy.
