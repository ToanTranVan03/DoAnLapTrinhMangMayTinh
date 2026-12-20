# LAN Transfer Pro – Nhóm 6 – HUTECH

Hệ thống truyền tệp phân tán đa nguồn trong mạng LAN, tiếp tục tải khi nguồn hoặc máy nhận mất kết nối. Nhánh phát triển: **feature/final-project**. `main` và tag `midterm-group6-v1` giữ phiên bản giữa kỳ.

## Clone và build

```powershell
git clone --branch feature/final-project --single-branch https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh.git
cd DoAnLapTrinhMangMayTinh
mvn clean package
```

Cần **JDK 21+ đầy đủ** (đã kiểm thử với JDK21; NetBeans22/JDK22 có kiểm thử CLI), Maven và Windows để chạy Launcher. Đặt `JAVA_HOME` trỏ tới JDK. Maven tải Bouncy Castle và SQLite từ dependency trong [pom.xml](pom.xml); không cần sao chép `.build`, target, runtime, database hoặc khóa từ máy khác. Frontend sử dụng tài nguyên nội bộ, không cần npm/CDN. Build đầu cần truy cập kho Maven; sau khi dependency đã có có thể dùng `mvn -o package`.

Suite dùng lớp Java có assertions tự đếm, không lấy `Surefire Tests run: 0` làm tổng. Mốc RECOVERY-FINAL đạt **681 assertions Java**; bản Launcher Final bổ sung 12 assertions TLS, tổng **693 assertions Java**, cộng kiểm tra ổ đĩa/Engine riêng. Có thể dùng `powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test`; danh sách lớp Java đã đồng bộ với Maven.

## Mở NetBeans và chạy F6

1. File → Open Project → chọn thư mục clone chứa `pom.xml`.
2. Chọn JDK đầy đủ trong Project Properties → Build → Compile; dùng UTF-8.
3. Clean and Build, chọn cấu hình **RunDefault**, nhấn F6.
4. F6 mở Launcher Swing qua [DesktopMain.java](src/main/java/vn/doan/laptrinhmang/DesktopMain.java) và bootstrap [RUN.ps1](tools/portable-final/RUN.ps1). Launcher được biên dịch từ [Launcher.java](tools/portable-final/Launcher.java), không cần Portable/JAR cũ.
5. Chọn Loopback khi thử một laptop → **Chạy A / B / R trên máy này** → **Mở tất cả trang quản trị**. Nút mới chỉ mở các node A/B/R thuộc Launcher đang sẵn sàng, theo thứ tự A, B, R; vẫn có thể bấm **Mở quản trị** từng máy. F6 không tự khởi động node.

Xem [hướng dẫn F6 và tái tạo project](docs/HUONG_DAN_NETBEANS_HIEN_HANH.md). RunSourceA/RunSourceB/RunReceiverR là cấu hình tương thích cũ, không dùng tên có khoảng trắng. Người dùng đã báo mở F6 và A/B/R thành công; không coi báo cáo đó là quan sát GUI tự động của bộ kiểm thử.

Nút mở trang chạy ngoài EDT, chống nhấp trùng trong cùng đợt; không mở HTTP học tập hoặc cổng peer/ghép nối. Trình duyệt mặc định quyết định mở cửa sổ/tab mới hay dùng lại. Nên giữ một tab mỗi node: nhiều tab Receiver cùng giữ SSE có thể làm yêu cầu khác chờ kết nối HTTP. Đóng tab trùng trước khi demo; Launcher không đọc hoặc đóng tab trình duyệt cá nhân.

## Chạy backend bằng terminal

Mỗi dòng chạy trong một terminal riêng, từ thư mục project đã build:

```powershell
java -jar target/lan-transfer.jar --auto-secure true --bind 0.0.0.0 --port 8081 --data data-A
java -jar target/lan-transfer.jar --auto-secure true --bind 0.0.0.0 --port 8082 --data data-B
java -jar target/lan-transfer.jar --auto-secure true --bind 0.0.0.0 --port 8083 --data data-R
```

| Vai trò | Web quản trị cục bộ | Peer HTTPS/mTLS, UDP | Ghép nối |
|---|---|---|---|
| A | http://localhost:8081 |18081|28081|
| B | http://localhost:8082 |18082|28082|
| R | http://localhost:8083 |18083|28083|

`localhost` luôn là máy đang thao tác. Nguồn trên laptop khác có dạng `https://<IPv4-LAN>:18081`. Quản trị vẫn giới hạn trên máy cục bộ; không mở quản trị ra Internet hoặc tắt Firewall. Mỗi thư mục dữ liệu tự sinh danh tính và khóa riêng; không dùng chung khóa giữa các máy. HTTP học tập được bật chủ động trong Launcher để dùng dữ liệu mẫu cô lập; chế độ bảo mật không tự hạ cấp HTTP.

## Kiến trúc và chức năng

```mermaid
flowchart LR
 A[Node A] -->|HTTPS / mTLS: manifest, bitmap, chunk| R[Node R]
 B[Node B] -->|Chunk đa nguồn| R
 A <-.->|UDP Discovery| R
 B <-.->|UDP Discovery| R
 UI[Web quản trị cục bộ] <-->|API token / SSE| G[LocalAdminGateway]
 G <--> R
 R --> DB[(SQLite queue / history / replay)]
 R --> C[Checkpoint và tệp nhận]
```

- Backend: TCP, UDP Discovery, HTTP Request/Response, HTTPS/TLS1.3/mTLS; ghép nối J-PAKE bằng Bouncy Castle, danh tính bền vững, danh bạ LAN, thiết bị tin cậy và thu hồi quyền tại backend.
- Truyền tệp: chia khối, đa luồng/đa nguồn, Manifest/Availability Bitmap, Round-robin, Rarest-first, Adaptive, retry/failover, WAITING, checkpoint/recovery và SHA-256 từng khối/toàn tệp.
- 11 trang Web: Tổng quan, Truyền tệp, Hàng đợi, Lịch sử, Chia sẻ, Thiết bị LAN, Nguồn LAN, Hiệu năng, Nhật ký, Mô phỏng mạng, Cài đặt.
- Live Network từ dữ liệu thật; 12 Protocol Lab/67 bước; Recording opt-in, SQLite Session Replay, Guided Demo20 chương, fullscreen và sáng/tối. Mô phỏng kiến thức có nhãn riêng; chunk ứng dụng khác packet TCP. Wireshark được dùng riêng để phân tích gói tin thật.
- Launcher Swing: A/B/R, chọn card mạng/loopback, quản lý tiến trình và xung đột cổng, thư mục nhận, hướng dẫn offline, bootstrap đường dẫn Unicode/khoảng trắng.

## Kiểm thử và giới hạn

RECOVERY-FINAL có Web352/352, Launcher74 checks, Unicode7/7, Replay32MiB/20.000frame, truyền16/128/256MiB với hash A/B/R, soak1.802,728s/576mẫu không lỗi JavaScript. Đây là nhiều JVM trên một laptop; không thay thế nghiệm thu LAN vật lý hoặc thao tác NetBeans GUI. Bản sửa sau cứu hộ gồm Replay nguyên khối TLS bị timeout và nhật ký mất vị trí cuộn.

Kiểm tra source tree mới bằng `python scripts/verify_source_tree.py --mode full --base 30220` sau Maven build. Cần Python3.12+, Node.js và Chrome; dependency QA trong [requirements-ck07.txt](scripts/requirements-ck07.txt). Script tạo dữ liệu/cổng riêng dưới target, không dùng dữ liệu demo. `--mode smoke` dùng cho clone sau push. Bộ kiểm tra component Swing không phải native GUI acceptance. Những script CK cũ giữ nguồn tái tạo lịch sử; các bước làm báo cáo hoặc phân tích evidence cũ có thể cần dữ liệu local đã ghi rõ trong script, không phải dependency của ứng dụng.

Benchmark CK05 là HTTP loopback với nguồn Python; benchmark RECOVERY-FINAL dùng Java A/B/R HTTPS/mTLS loopback,64MiB,20cặp/nhóm+warm-up. Recording median chênh theo cặp khoảng+7,4%, biến thiên lớn; mở Replay trong lúc tải có chi phí. Không đại diện LAN vật lý, không khẳng định Adaptive luôn nhanh nhất hoặc zero overhead.

GitHub lưu source/cấu hình/test, không lưu khóa riêng, dữ liệu nhận/chia sẻ, SQLite thực, backup, runtime, Portable, raw capture hoặc tài liệu cá nhân. Clone mới tự tạo trạng thái runtime; GitHub không phải backup dữ liệu cá nhân. Chưa đóng gói Portable cuối kỳ hoặc chuyển CK07.3.7 trong checkpoint Git này.

Giới hạn QA: ép `ActiveProcessorCount=2` cho fixture nhiều TLS node cùng một JVM có thể làm carrier bị giữ trong handshake trên JDK21 Windows. Suite Maven được xác minh với CPU thực, heap giới hạn; ba JVM kiểm thử ứng dụng vẫn có thể giới hạn riêng từng JVM. Không tăng timeout hoặc coi profile ép hai CPU là đã đạt. Dữ liệu FAIL lịch sử và điều kiện tái hiện được giữ trong checkpoint kỹ thuật.
