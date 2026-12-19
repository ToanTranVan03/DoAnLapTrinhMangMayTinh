# LAN Transfer Pro – Nhóm 6 – HUTECH

Hệ thống truyền tệp phân tán đa nguồn trong mạng LAN, có khả năng tiếp tục khi nguồn hoặc máy nhận mất kết nối. Dự án môn Lập trình mạng máy tính. Nhánh phát triển: **feature/final-project**; bản giữa kỳ được giữ trên main và tag `midterm-group6-v1`.

CK01–CK06 đã hoàn thành. CK07.1–CK07.2 hoàn thành trong phạm vi một laptop; CK07.3 đã có Portable được kiểm thử từ ZIP. **CK07.4 còn chờ LAN vật lý, NetBeans F6 GUI, Wireshark và quan sát trực tiếp launcher/FileDialog. CK08 chưa triển khai.**

## Kiến trúc

```mermaid
flowchart LR
 A[Node A] -->|HTTPS / mTLS: manifest, bitmap, chunk| R[Node R]
 B[Node B] -->|HTTPS / mTLS: chunk đa nguồn| R
 A <-.->|UDP Discovery| R
 B <-.->|UDP Discovery| R
 R --> C[Checkpoint và tệp nhận]
 R --> DB[(SQLite: queue, history, replay)]
 UI[Web quản trị cục bộ] <-->|API có token và SSE| G[LocalAdminGateway]
 G <--> R
 R --> V[Live Network / Protocol Lab / Guided Demo]
```

Mỗi node có thể gửi và nhận. A/B/R là vai trò demo; mỗi kho dữ liệu có định danh và khóa riêng. Phát hiện thiết bị không đồng nghĩa cấp quyền truy cập.

## Chức năng và giao thức

- UDP Discovery và danh bạ thiết bị; deviceId bền, instanceId thay mỗi lần chạy.
- TCP và bắt tay ba bước; HTTP Request/Response cho học tập cô lập. Chế độ bảo mật dùng HTTPS/TLS 1.3, mTLS, ghép nối J-PAKE qua Bouncy Castle, ghim danh tính khóa và thu hồi tin cậy. Không tự hạ xuống HTTP.
- Manifest, Availability Bitmap, chia khối, đa luồng/đa nguồn, SHA-256 từng khối và toàn tệp. Round-robin, Rarest-first, Adaptive/EWMA, giới hạn băng thông, retry/failover, WAITING, checkpoint và recovery.
- SQLite queue/history, hàng đợi nhiều tệp, mở thư mục tệp hoàn tất; chọn tệp Windows hoặc nhập đường dẫn, giữ nguồn tại vị trí gốc.
- Dashboard/SSE có xác thực, Live Network Animation, 12 Protocol Lab, Recording opt-in, Session Replay chỉ đọc, Guided Demo 20 chương và Presentation Mode sáng/tối.

Live và Replay chỉ dùng dữ liệu thực; kiến thức mô phỏng có nhãn riêng. Chunk ứng dụng khác packet TCP. Mọi giao thức giữa kỳ và khả năng thực nghiệm Wireshark được kế thừa.

## Build bằng Java 21 và Maven

Cài **JDK 21** đầy đủ, đặt `JAVA_HOME`, đưa Maven lên PATH. Maven tải BC/SQLite từ dependency trong pom.xml ở lần build đầu. Frontend không cần npm hoặc CDN.

```powershell
mvn clean package
```

Maven chạy các lớp kiểm thử main với assertions tùy chỉnh; không dùng dòng Surefire `Tests run: 0` làm tổng. Mốc CK07.3 đạt **653 assertions**. Java build không phụ thuộc Python, .build, runtime Portable hoặc dữ liệu riêng. NetBeans mở Maven project tại thư mục clone, chọn JDK21, UTF-8; xem [hướng dẫn NetBeans](CUOI_KY/CK06_FINAL/HUONG_DAN_NETBEANS.md).

Chọn RunSourceA / RunSourceB / RunReceiverR rồi F6 theo cấu hình có sẵn. Các profile F6 hiện hành phục vụ chế độ HTTP học tập; không gọi đó là thử mTLS. Muốn chạy bảo mật từ terminal, mở một terminal riêng cho từng dòng:

```powershell
java -jar target/lan-transfer.jar --auto-secure true --bind 0.0.0.0 --port 8081 --data data-A
java -jar target/lan-transfer.jar --auto-secure true --bind 0.0.0.0 --port 8082 --data data-B
java -jar target/lan-transfer.jar --auto-secure true --bind 0.0.0.0 --port 8083 --data data-R
```

| Vai trò | Quản trị tại máy đó | Peer HTTPS/mTLS và UDP | Ghép nối |
|---|---|---:|---:|
| A | http://localhost:8081 |18081|28081|
| B | http://localhost:8082 |18082|28082|
| R | http://localhost:8083 |18083|28083|

Chỉ dùng LAN riêng tin cậy. Trên R, nguồn từ máy khác có dạng `https://<IPv4-máy-nguồn>:18081`. Không công khai cổng quản trị hoặc tắt Firewall. [Hướng dẫn một, hai, ba laptop](CUOI_KY/CK07_FINAL/TRIEN_KHAI.md).

## Tái tạo Portable Windows x64

Repository cung cấp source launcher và công cụ đóng gói, **không chứa ZIP/runtime/dữ liệu người dùng**. Cần JDK21, Python3 và một archive Temurin21 Windows x64 sạch đã đối chiếu checksum nhà cung cấp. Không cần ZIP Portable cũ. Thực hiện trên Windows:

```powershell
mvn clean package
python scripts/ck073_package.py --runtime-archive "C:\thu-muc-runtime\Temurin21-Windows-x64-JRE.zip"
```

Thay đường dẫn mẫu bằng archive của bạn. Script từ chối ghi đè ZIP hiện có. `--stage-only` chỉ chuẩn bị/kiểm tra bộ chạy, không tạo ZIP. Thành phẩm mới mặc định ở CUOI_KY/RELEASE; runtime/legal và giấy phép dependency được giữ. Không yêu cầu Maven/NetBeans/Java riêng trên máy nhận Portable. [Chi tiết tái tạo](CUOI_KY/CK07_FINAL/TAI_TAO.md).

## Kiểm thử và kết quả

| Nhóm | Kết quả đã ghi nhận | Phạm vi |
|---|---|---|
| CK07.1 | 20/20 chọn phiên UI; soak 1.801,815s, 88 phiên hash đúng; 25 tình huống sự cố | Một laptop, có log FAIL/INTERRUPTED lịch sử |
| CK07.2 | 105 benchmark thuật toán; 23 lượt tải JVM; 12 kiểm tra bảo mật; 282 assertions chọn lọc | HTTP loopback, nguồn Python trong benchmark; tải JVM thật riêng |
| CK07.3 | 653 assertions; ZIP cuối 29 kiểm tra tích hợp +18 runtime/entrypoint; 168 assertions lặp trên JRE phân phối | Ba JVM và các bản giải nén sạch trên một laptop |
| Portable 128MiB | 128/128 khối, phục hồi14 khối, nguồn A6/B122, SHA-256 A/B/R khớp | HTTPS/mTLS loopback, chưa LAN vật lý |

Không cộng assertions, test case, cặp benchmark và số phiên thành một chỉ số. CK05/CK07.2 không chứng minh Adaptive luôn nhanh nhất. Recording CK06-FINAL có dữ liệu lịch sử riêng; không trộn với phép đo thời gian CK07.2. [Kết quả và giới hạn](CUOI_KY/CK07_FINAL/KIEM_THU.md).

Harness mở rộng dùng Python và Chrome; Node cần cho regression chọn phiên bằng mock. Cài tùy chọn bằng `python -m pip install -r scripts/requirements-ck07.txt`; trong PowerShell đặt `$env:PYTHONUTF8="1"` trước khi chạy harness. Xem [tái tạo kiểm thử](CUOI_KY/CK07_FINAL/TAI_TAO.md) trước khi chạy soak/benchmark vì có chi phí thời gian và dung lượng. Không có lệnh tự quay video trong luồng kiểm thử CK07.

## Cấu trúc và giới hạn

- src/main/java, src/main/resources/web: backend và frontend offline.
- src/test/java: hồi quy chức năng, bảo mật, SQLite và đường dẫn Portable.
- scripts: harness và công cụ đóng gói; tools/portable-final: launcher/HTML/README/bootstrap.
- CUOI_KY/CK07_FINAL: tài liệu kỹ thuật công khai. Báo cáo đầy đủ, Office, raw evidence, media và bộ chạy ở máy cá nhân được giữ ngoài Git.

Metadata SQLite chưa mã hóa ở tầng ứng dụng. Cần bảo vệ thư mục data/khóa bằng quyền hệ điều hành. Chưa nghiệm thu GUI launcher/FileDialog bằng công cụ native, F6 GUI, Wireshark và LAN nhiều laptop cho mốc cuối kỳ. Không tuyên bố production-ready hoặc zero overhead từ mẫu loopback nhỏ. [PROJECT_STATUS](PROJECT_STATUS.md).
