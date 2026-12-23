# CK10-FINAL-VERIFY-GIT — 23/12/2026

## Mục tiêu và phạm vi
Nghiệm thu source hiện tại, bảo vệ dữ liệu khỏi Maven Clean, giữ phiên WAITING/RECOVERY trên Dashboard và xác minh khả năng build từ GitHub. Không tạo Portable, không thay đổi main/tag, không sửa hồ sơ giữa kỳ.

## Thay đổi
- DesktopMain dùng app-state/desktop, kiểm tra đường dẫn vật lý và cảnh báo dữ liệu legacy chưa di chuyển; Main giữ tương thích --data.
- Maven Clean hoạt động bình thường; NetBeans mapping clean/build/rebuild rõ ràng. build.ps1 dùng dependency cache đã kiểm tra SHA-256 và hỗ trợ -Offline.
- Dashboard ưu tiên phiên đang chạy, sau đó phiên chưa kết thúc và lịch sử mới nhất trong giới hạn tám phiên chi tiết. Tổng hợp số phiên không thay đổi.
- Regression bổ sung cho dữ liệu bền vững và thứ tự phiên ở 8/9/20 phiên; thêm script audit chỉ đọc.
- Hướng dẫn công khai không phụ thuộc Word/PDF hoặc sandbox riêng.

## Kiểm thử thực tế
Clean package sandbox: 1.102 assertions Java + 17 DeviceRegistry PASS. Ba JVM loopback mTLS truyền 16/128/256 MiB, nguồn A/B đều đóng góp, SHA-256 độc lập khớp. Hai lượt 128 MiB checkpoint phục hồi 58 khối, hoàn thành 128/128.
12 Lab/67 bước; 20 chương Guided Demo, chương 19 archive thật 568 frame; Replay controls và 660 bố cục trình duyệt PASS.
Một lỗi harness lịch sử được giữ: backend retry chuyển trạng thái giữa hai mẫu UI/API, gây assertion không đồng thời. Sửa phép lấy mẫu rồi chạy lại PASS, không tăng timeout, không sửa số liệu.

## Giới hạn
Native F6/FileDialog/Explorer/DPI/Wireshark GUI BLOCKED vì desktop connector không khả dụng. LAN vật lý NOT RUN. Không suy diễn từ component/CLI/headless thành nghiệm thu native.
Tài liệu Office V3 và minh chứng chi tiết giữ riêng cục bộ, không phải dependency để build. Kết quả clone sạch sẽ cập nhật sau khi push thực tế.

## Liên kết và bước tiếp
[Hướng dẫn build](../HUONG_DAN_BUILD_VA_DEMO.md), [DesktopMain](../../src/main/java/vn/doan/laptrinhmang/DesktopMain.java), [DashboardState](../../src/main/java/vn/doan/laptrinhmang/DashboardState.java), [audit](../../scripts/safe_build_audit.py).
Bước tiếp: clone trực tiếp từ remote, clean build, kiểm tra Launcher/backend và truyền tệp nhỏ; sau đó hoàn tất checklist native thủ công trước đóng gói.
