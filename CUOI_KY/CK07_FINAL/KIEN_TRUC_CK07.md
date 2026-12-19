# Kiến trúc CK07

CK07 kế thừa Java 21, UDP Discovery, TCP, HTTP học tập, HTTPS/TLS 1.3/mTLS, J-PAKE, Manifest/Availability Bitmap, SHA-256, ba scheduler, đa luồng và khả năng phân tích Wireshark. Checkpoint, Retry, Failover và Recovery tiếp tục dùng cơ chế hiện có.

## Backend và giao diện

LocalAdminGateway chỉ phục vụ quản trị trên loopback, có kiểm tra token/Origin/Host. Kênh peer mTLS và bootstrap ghép nối dùng cổng riêng. Discovery cung cấp thông tin thiết bị đã quan sát; quyền truy cập gắn với danh tính mật mã đã ghép nối.

Queue/History và Recording/Replay lưu SQLite. SSE hỗ trợ snapshot/resync. Live lấy counter từ backend; Protocol Lab có nhãn mô phỏng kiến thức. Terminal event có thể đến trước snapshot kế tiếp, vì vậy network.js giữ trạng thái theo job/epoch để auto-follow phiên mới. Thao tác ghim phiên của người dùng vẫn được tôn trọng.

TransferApi kiểm tra canonical parent của tệp hoàn tất với thư mục downloads trước khi yêu cầu hệ điều hành mở thư mục. Kiểm tra containment, regular file và điều kiện chặn symlink được giữ. Thay đổi này khắc phục root junction của Portable.

## Portable

```mermaid
flowchart TD
 B[START.bat] --> P[RUN.ps1: Unicode alias khi cần]
 P --> L[Swing Launcher Java 21]
 L --> S[Supervisor giữ Process do mình tạo]
 S --> N[Main --auto-secure true]
 N --> A[Local admin HTTP loopback]
 N --> T[Peer HTTPS/mTLS và UDP]
 N --> J[J-PAKE bootstrap]
 X[STOP.bat] -->|Yêu cầu theo role/generation| S
 S -->|API stop có token và Origin| N
 N --> D[Data riêng từng role, giữ qua restart]
```

Launcher kiểm tra hash thành phần, quyền ghi, cổng và readiness trước khi mở trình duyệt. File lock giới hạn instance của launcher và từng role. STOP gửi yêu cầu tới supervisor sở hữu Process; timeout được báo để người dùng kiểm tra log, không dùng taskkill theo tên Java và không xóa data.

Runtime Java 21 có Desktop/keytool/JNI và giữ giấy phép phân phối. Alias ASCII trỏ cùng thư mục giúp runtime Windows nạp DLL từ đường dẫn có dấu. Mỗi data root tạo deviceId, khóa/chứng thư, trust và database riêng; instanceId thay theo vòng đời tiến trình.

Công cụ đóng gói nhận archive runtime vendor đã kiểm checksum, không phụ thuộc ZIP cũ. Các batch được sinh theo allowlist. App JAR, dependency, tài nguyên web và giấy phép được đưa vào gói; database, identity, log, media và capture riêng ở ngoài gói.

Metadata SQLite chưa được mã hóa ở tầng ứng dụng. Cần bảo vệ thư mục data/khóa bằng quyền hệ điều hành. [Triển khai](TRIEN_KHAI.md) · [Tái tạo](TAI_TAO.md) · [Checklist CK07.4](CK07_4_CHECKLIST.md).
