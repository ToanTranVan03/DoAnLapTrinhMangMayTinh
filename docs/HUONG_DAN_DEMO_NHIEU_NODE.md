# Demo nhiều node trong một lệnh

Dùng khi cần chứng minh hai nguồn cùng cấp dữ liệu trên một máy Windows. Đây là thử nghiệm CLI, không thay thế minh chứng [F6 trên giao diện](THUC_NGHIEM_NETBEANS_F6.md).

## Chạy trước lớp

1. Mở Windows PowerShell. Chạy các lệnh sau trong cùng cửa sổ. Tùy chọn Bypass chỉ áp dụng cho tiến trình con này.

```powershell
Set-Location D:\DoAnLapTrinhMang
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\multi-node.ps1 quick
```

2. Đợi dòng T02 rồi dòng Peak JVM 3. Trình thử tự tạo A trên 21081, B trên 21082 và R1 trên 21101. Không cần bật node NetBeans. Lượt xác nhận trên JAR gốc cho A=4 B=4, 8 khối hợp lệ, True, thời gian truyền 1,503 giây. Thời gian khởi động riêng và số đo lần sau có thể thay đổi.
3. Lấy đường dẫn benchmark-results được in đầu tiên. Mở runs.csv bằng Excel hoặc chạy đoạn sau sau khi lượt thử kết thúc.

```powershell
$run = Get-ChildItem .\benchmark-results -Directory -Filter 'jvm32-*' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Import-Csv (Join-Path $run.FullName 'runs.csv') | Format-List case,node,bytes,valid,chunks,bySource,state,expected,actual,verdict
```

4. Chỉ vào 8.388.608 byte, valid = chunks = 8, trạng thái COMPLETED và hai mã băm giống nhau. Nói “Hai JVM nguồn cùng phục vụ một tệp. Máy nhận kiểm tra từng khối rồi băm lại tệp ghép. Các tiến trình ở cùng máy nên phép đo này không đại diện tốc độ Wi-Fi.”
5. Muốn trình bày năm nguồn và năm máy nhận, mở [ma trận](MA_TRAN_NHIEU_NODE.csv) dòng T08 và [biểu đồ](images/nhieu-node/02-dong-thoi.png). Tổng thời gian là của máy chậm nhất. Không cộng năm thông lượng riêng để thay kết quả tổng.

## Tái hiện có chọn lọc

Thay quick trong lệnh trên bằng một tên nhóm. Không chạy hai nhóm song song vì dùng lại cổng.

| Nhóm | Phạm vi | Quan sát |
|---|---|---|
| matrix | T01–T08 | 2–10 JVM. overlap bằng số máy nhận. tcpPeak là đỉnh lấy mẫu phía nguồn. |
| compare | 18 lượt chính | full, partial, drop. Chỉ dùng lượt có đủ sự kiện và đúng mốc cut=4 khi dừng A. |
| recovery | T09–T21 | steps.csv lưu trạng thái và số khối trước, sau. restart tính đến khi đọc phiên, resume tính đến khi có thêm khối. |
| edges | T22–T25 | Định danh bằng nội dung, sáu kích thước biên, bốn phiên. |
| protocol | UDP, HTTP, TLS | Cần cryptography của Python và keytool. Muốn có frames.csv cần Wireshark trong Program Files và Npcap loopback. |
| all | Tất cả nhóm trên | Chạy tuần tự, không gồm build.ps1 -Test. |

## Điều kiện và xử lý lỗi

- Dùng Windows, JDK 22 và Python 3.10 trở lên. Script ưu tiên Python của Codex trên máy này rồi mới tìm python.exe trong PATH. JAVA_HOME trỏ thư mục JDK hoặc dùng đường dẫn mặc định C:\Program Files\Java\jdk-22. Nếu thiếu JAR, chạy .\build.ps1 khi không có tác vụ build khác.
- Nếu cổng đã dùng, kiểm tra Get-NetTCPConnection -State Listen và Get-NetUDPEndpoint. Giữ nguyên tiến trình đang chạy. Nếu RAM còn dưới ngưỡng 1.100 MiB trước lúc mở node, script dừng ca đó. Không tắt Firewall hoặc Defender.
- Đợi script kết thúc để dọn kho tạm. Mỗi ca dùng thư mục mới trong .build và tiến trình Java trực tiếp. Script giữ đối tượng tiến trình, dừng đúng tiến trình đã tạo và ghi PID trong nodes.csv. Không dùng lệnh dừng mọi java.exe.
- Kiểm tra mã thoát, console và errors.csv nếu có. PASS ở runs.csv xác nhận đầu ra, còn điều kiện như mốc ngắt và số phiên được kiểm tra riêng. Nếu lệch mốc hoặc timeout, giữ lượt đó riêng. Nếu thiếu frames.csv, không kết luận về bắt tay từ gói.
- Lần chạy lại tạo CSV thô tại máy. Các bảng và biểu đồ đóng gói trong docs là ảnh chụp kết quả ngày 15/12/2026, không bị script ghi đè. Khi laptop đang bận, dùng [báo cáo](BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) và [kịch bản V9](KICH_BAN_DEMO_V9.md).
