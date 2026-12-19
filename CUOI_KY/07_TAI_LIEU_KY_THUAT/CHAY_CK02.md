# Chạy và tự kiểm tra danh bạ

1. Mở NetBeans → File → Open Project, chọn `D:\DoAnLapTrinhMang` (thư mục có pom.xml). Dùng JDK 21 trở lên. Trong VS Code chọn File → Open Folder và chọn cùng thư mục.
2. Nếu các cổng giữa kỳ còn có tiến trình giữ, dùng cổng riêng từ CLI bên dưới. Khi 8081–8083 trống, chọn lần lượt cấu hình Maven RunSourceA, RunSourceB, RunReceiverR và nhấn F6 cho từng cấu hình. Giữ cả ba phiên đang chạy. Các kho mặc định lần lượt là data-netbeans-A/B/R dưới worktree hiện tại.
3. Mở trình duyệt tại localhost:8083 → Thiết bị trong LAN. Chọn 8081-8083 và Làm mới. Trong cùng một laptop, hai dòng có thể cùng IP nhưng khác cổng. Mở trang 8081 để đổi tên A, sau đó làm mới ở R.
4. Bật tự tìm. Ghi ID và phiên của A trong Xem chi tiết, dừng riêng A, quan sát STALE sau 20 giây và EXPIRED sau 30 giây kể từ phản hồi cuối. Khởi động lại A trên cùng kho. Đối chiếu ID thiết bị, phiên mới và số dòng trong bảng.
5. Ở màn hình danh bạ R bấm Thêm làm nguồn cho từng nguồn. Công bố cùng tệp ở A và B, dùng màn hình Truyền tệp để tìm tệp và tải. Đối chiếu SHA-256 đầu ra qua Get-FileHash. Khi UDP bị chặn, dùng trang Nguồn trong LAN để nhập địa chỉ HTTP(S) và cổng đã biết.
6. Trên LAN vật lý, mỗi máy mở giao diện quản trị bằng localhost của chính máy đó. Nhập IP LAN của máy khác khi thêm nguồn thủ công. Ghi lại mạng Wi-Fi, chiều tìm kiếm và kết quả riêng cho từng máy.

## Chạy độc lập bằng CLI

Từ worktree cuối kỳ chạy `.\build.ps1 -Test`. Mở ba PowerShell tại cùng thư mục. Mỗi cửa sổ chạy một trong các lệnh sau và đặt phạm vi dò ở R là 18081-18083.

```powershell
java -jar target/lan-transfer.jar --port 18081 --bind 127.0.0.1 --data target/manual-A
java -jar target/lan-transfer.jar --port 18082 --bind 127.0.0.1 --data target/manual-B
java -jar target/lan-transfer.jar --port 18083 --bind 127.0.0.1 --data target/manual-R
```

Để chạy lại bộ ảnh thử nghiệm trên máy Windows có Chrome, JDK và Python với requests, websockets, Pillow, dùng `python scripts/ck02_demo.py` sau khi build. Script tạo kho riêng dưới target và xuất lại minh chứng CK02 trong worktree.
