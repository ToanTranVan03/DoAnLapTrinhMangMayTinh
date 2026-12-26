# LAN Transfer Pro – Nhóm 6 – HUTECH

Hệ thống truyền tệp phân tán đa nguồn trong mạng LAN, tiếp tục tải khi nguồn hoặc máy nhận mất kết nối. Nhánh hiện hành: **main**; tag `midterm-group6-v1` lưu mốc giữa kỳ.

[Bối cảnh dự án cho phiên ChatGPT mới](docs/BOI_CANH_CHATGPT.md)

## Clone và build

```powershell
git clone --branch main --single-branch https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh.git
cd DoAnLapTrinhMangMayTinh
mvn clean package
```

Cần **JDK 21+ đầy đủ** (đã kiểm thử với JDK21; NetBeans22/JDK22 có kiểm thử CLI), Maven và Windows để chạy Launcher. Đặt `JAVA_HOME` trỏ tới JDK. Maven tải Bouncy Castle và SQLite từ dependency trong [pom.xml](pom.xml); không cần sao chép `.build`, target, runtime, database hoặc khóa từ máy khác. Frontend sử dụng tài nguyên nội bộ, không cần npm/CDN. Build đầu cần truy cập kho Maven; sau khi dependency đã có có thể dùng `mvn -o package`.

Suite dùng lớp Java có assertions tự đếm, không lấy `Surefire Tests run: 0` làm tổng. Bản CK10-SAFE-BUILD ngày 23/12/2026 đạt **1.090 assertions Java và 17 ca DeviceRegistry** qua 22 lớp thực thi Maven; Disk 10 và Engine 8 được kiểm tra riêng. Bài NTFS ACL tùy chọn chỉ chạy trên sandbox Windows, không thay đổi quyền project. Có thể dùng `powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test`; danh sách lớp Java đã đồng bộ với Maven.

## Mở NetBeans và chạy F6

1. File → Open Project → chọn thư mục clone chứa `pom.xml`.
2. Chọn JDK đầy đủ trong Project Properties → Build → Compile; dùng UTF-8.
3. Dừng các node/Launcher trước khi Clean. Chọn **Clean and Build**, chọn cấu hình **RunDefault**, nhấn F6.
4. F6 mở Launcher Swing qua [DesktopMain.java](src/main/java/vn/doan/laptrinhmang/DesktopMain.java) và bootstrap [RUN.ps1](tools/portable-final/RUN.ps1). Launcher được biên dịch từ [Launcher.java](tools/portable-final/Launcher.java), không cần Portable/JAR cũ.
5. Chọn Loopback khi thử một laptop → **Chạy A / B / R trên máy này** → **Mở tất cả trang quản trị**. Nút mới chỉ mở các node A/B/R thuộc Launcher đang sẵn sàng, theo thứ tự A, B, R; vẫn có thể bấm **Mở quản trị** từng máy. F6 không tự khởi động node.

Xem [hướng dẫn F6 sau Safe Build](docs/HUONG_DAN_BUILD_VA_DEMO.md). Hướng dẫn F6 cũ được giữ để đối chiếu lịch sử. RunSourceA/RunSourceB/RunReceiverR là cấu hình tương thích cũ, không dùng tên có khoảng trắng. Người dùng đã báo mở F6 và A/B/R thành công; không coi báo cáo đó là quan sát GUI tự động của bộ kiểm thử.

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

FINAL-VERIFY ngày 22/12/2026: Web **352/352**, layout/zoom mô phỏng **2.112/2.112**, Disk **10/10**, Engine **8/8**, 12 Protocol Lab/67 bước, Guided Demo 20 chương, Replay 20 phiên và fixture 32 MiB/20.000 sự kiện. Launcher: 45 admin + 94 lifecycle checks, 30 chu kỳ CLI, Unicode 7/7 với classpath hiện hành; ACL/khóa Windows thật 27 kiểm tra. Soak mới **1.801,340 giây/576 mẫu**, 0 lỗi JavaScript/Console, SSE đồng thời tối đa 1; truyền 16/128/256 MiB, SHA-256 độc lập A/B/R khớp. Đây là các JVM trên một laptop; **F6 GUI, FileDialog, Explorer và DPI Windows native còn BLOCKED-NATIVE**, không thay bằng PASS CLI.

Kiểm tra source tree mới bằng `python scripts/verify_source_tree.py --mode full --base 30220` sau Maven build. Cần Python3.12+, Node.js và Chrome; dependency QA trong [requirements-ck07.txt](scripts/requirements-ck07.txt). Script tạo dữ liệu/cổng riêng dưới target, không dùng dữ liệu demo. `--mode smoke` dùng cho clone sau push. Bộ kiểm tra component Swing không phải native GUI acceptance. Những script CK cũ giữ nguồn tái tạo lịch sử; các bước làm báo cáo hoặc phân tích evidence cũ có thể cần dữ liệu local đã ghi rõ trong script, không phải dependency của ứng dụng.

Benchmark CK05 là HTTP loopback với nguồn Python; benchmark RECOVERY-FINAL dùng Java A/B/R HTTPS/mTLS loopback,64MiB,20cặp/nhóm+warm-up. Recording median chênh theo cặp khoảng+7,4%, biến thiên lớn; mở Replay trong lúc tải có chi phí. Không đại diện LAN vật lý, không khẳng định Adaptive luôn nhanh nhất hoặc zero overhead.

Benchmark FINAL-VERIFY có **360 lượt hợp lệ**: 315 non-E giữ lại theo audit bytecode và 45 E mới (3 thuật toán × 16/128/256 MiB × 5). E dùng HTTP loopback, forwarder tới nguồn Java thật và giới hạn receiver 1/8/16 MiB/s để quan sát phục hồi; không dùng kết quả này để xếp hạng tốc độ LAN hay mTLS. Mỗi lượt có chứng cứ nguồn trở lại và đóng góp sau trở lại. Hai JAR đo được ghi riêng; P95 không ước lượng ở nhóm n=5/10. Chi tiết, số liệu và giới hạn: [kết quả FINAL-VERIFY](docs/progress/PROMPT_CK07_3_6_FINAL_VERIFY.md).

GitHub lưu source/cấu hình/test, không lưu khóa riêng, dữ liệu nhận/chia sẻ, SQLite thực, backup, runtime, Portable, raw capture hoặc tài liệu cá nhân. Clone mới tự tạo trạng thái runtime; GitHub không phải backup dữ liệu cá nhân. Chưa đóng gói Portable cuối kỳ hoặc chuyển CK07.3.7 trong checkpoint Git này.

Giới hạn QA: ép `ActiveProcessorCount=2` cho fixture nhiều TLS node cùng một JVM có thể làm carrier bị giữ trong handshake trên JDK21 Windows. Suite Maven được xác minh với CPU thực, heap giới hạn; ba JVM kiểm thử ứng dụng vẫn có thể giới hạn riêng từng JVM. Không tăng timeout hoặc coi profile ép hai CPU là đã đạt. Dữ liệu FAIL lịch sử và điều kiện tái hiện được giữ trong checkpoint kỹ thuật.

Đã clone trực tiếp GitHub tại `8bedb87`, clean build và chạy Launcher/A/B/R mTLS, UI, tệp mẫu 4 MiB với hash độc lập A/B/R khớp; 74 backend class giống bản đã nghiệm thu. Build kiểm chứng dùng cache dependency Maven khai báo trong pom, không dùng target/classes/JAR hoặc dữ liệu ứng dụng gốc. Native GUI vẫn cần nghiệm thu theo hướng dẫn F6.


## Dữ liệu bền vững và Clean/Build

Launcher phát triển lưu dữ liệu tại `app-state/desktop/data/A`, `B`, `R`; SQLite, checkpoint, Replay, danh tính và quyền tin cậy nằm trong từng thư mục node. `state`, `logs` và hướng dẫn offline ở cùng `app-state/desktop`. `target` chỉ chứa đầu ra tái tạo. Không xóa thủ công `app-state`, `local-state`, `.build` hoặc các thư mục dữ liệu cũ.

NetBeans có action tường minh: Clean → `clean`, Build → `package`, Clean and Build → `clean package`. Maven Clean hoạt động bình thường và không đi theo symbolic link. Dừng node và đóng Launcher trước khi Clean để giải phóng classpath; dữ liệu tải dở vẫn được bảo toàn. Khi dependency đã có, dùng `mvn -o clean package`; `build.ps1 -Offline` dùng cache Maven đã kiểm SHA-256 và không tải mạng. Có thể kiểm tra cấu hình bằng `python scripts/safe_build_audit.py` (không bắt buộc Python để build Maven).

Runtime Temurin đầy đủ được giữ tại `local-state/legacy-target/CK0736 Launcher/runtime`, kèm `legal` và `release`. Bộ Launcher thử cũ và ba phiên lịch sử của nó được giữ riêng ở cùng thư mục; không gộp vào dữ liệu F6 hiện tại. F6 dùng JDK đầy đủ do NetBeans chọn, không dùng runtime cũ trong `target`. Các thư mục `data-netbeans-*`, `data-vscode`, `demo-data`, `demo-practice`, `.tls` được giữ nguyên khi có.

Chạy `Main` trực tiếp vẫn hỗ trợ `--data`; phải chọn đường dẫn bền vững ngoài vùng build. Khi không truyền `--data`, ứng dụng từ chối tạo dữ liệu mặc định trong `target`/`.build`. Launcher cũng từ chối data root thuộc hai vùng này, kể cả junction, và không tự tạo DB trống thay cho bộ dữ liệu cũ chưa chuyển.

[Hồ sơ Safe Build](docs/HUONG_DAN_BUILD_VA_DEMO.md): ba chu kỳ sandbox có dữ liệu và một lượt Clean/Build thật tại gốc đã kiểm chứng bằng CLI. Native F6 GUI chưa nghiệm thu mới vì Computer Use không kết nối được native pipe; cần kiểm tra trực tiếp theo hướng dẫn. Không dùng kết quả loopback để tuyên bố LAN vật lý.


## Nghiệm thu source sau Safe Build

Ngày 23/12/2026, Clean/Build offline trong sandbox đạt **1.102 assertions Java + 17 ca DeviceRegistry**. Dashboard đã bổ sung regression tại 8, 9 và 20 phiên cho WAITING/RECOVERY, giữ cap 8 chi tiết và tổng node. Tài liệu [build và demo từ source](docs/HUONG_DAN_BUILD_VA_DEMO.md) dùng đường dẫn tương đối; bộ Word/PDF riêng được lưu local. Native GUI và LAN vật lý chưa được quy đổi thành PASS bằng CLI. Kết quả clone mốc hiện tại được ghi ở mục tiếp theo; các SHA clone trước ở trên là lịch sử.


### Xác minh khôi phục từ GitHub — 23/12/2026
Kiểm thử lịch sử: clone nhánh feature/final-project tại `8c767f5f70b89628380a881d3fcc1fca8c5a0611`, không chép source từ project gốc. Dùng JDK 21 và Maven cache có sẵn: `mvn -o clean package` BUILD SUCCESS, 1.102 assertions Java + 17 kiểm tra danh bạ. Audit Safe Build 11/11; Launcher CLI, ba backend mới, ghép nối mTLS và truyền 8 MiB đều PASS (A=4/B=4 khối). SHA-256 độc lập: `56d5e8ce84ba7413942a15af38c12abb88170694604b734c219997a68725cc94`. Trình duyệt headless xác nhận SSE và 12 Lab. Đây là kiểm thử loopback/CLI, chưa thay thế nghiệm thu NetBeans F6 GUI hay LAN vật lý. Không tạo Portable; dữ liệu sandbox được dọn sau khi giữ receipt.
