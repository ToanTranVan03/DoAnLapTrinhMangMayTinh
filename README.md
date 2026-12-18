# LAN Transfer Pro – Nhóm 6 – HUTECH

**Hệ thống truyền tệp phân tán đa nguồn trong mạng LAN, có khả năng phục hồi khi mất kết nối.**

Nhánh phát triển: **feature/final-project**. Phiên bản giữa kỳ giữ nguyên trên main; tag midterm-group6-v1 tại máy phát triển được bảo toàn (chưa có trên origin, không push tag trong mốc này). CK03.2–CK05 đã triển khai; CK06–CK08 đang ở bước kế hoạch.

![Trang Hiệu năng](docs/images/lan-transfer-pro/performance-light.png)

<details>
<summary>Giao diện tối — ảnh thử nghiệm HTTP loopback CK05</summary>

![Hiệu năng nền tối](docs/images/lan-transfer-pro/performance-dark.png)

</details>

## Hệ thống làm gì?

- Tìm thiết bị qua UDP, lưu định danh bền vững và danh bạ theo thời hạn quan sát. Phát hiện thiết bị **không đồng nghĩa cấp quyền**.
- Ghép nối bằng mã 6 số qua J-PAKE Bouncy Castle; gắn tin cậy với khóa/chứng thư, có thời hạn, hạn mức và thu hồi hai chiều.
- Tải song song các khối từ nhiều nguồn, xác minh SHA-256; giữ checkpoint/journal để retry, failover và recovery.
- Hàng đợi 1–4 tệp đồng thời, mặc định 2; SQLite lưu metadata, lịch sử, ưu tiên và cấu hình. Dữ liệu chunk trên đĩa vẫn là căn cứ phục hồi.
- Chọn Round-robin, Rarest-first hoặc Adaptive; điều chỉnh giới hạn băng thông toàn node/từng phiên, xem metrics và lý do chọn nguồn.

## Kiến trúc

~~~mermaid
flowchart LR
    A[Source A] <-->|UDP Discovery| R[Receiver R]
    B[Source B] <-->|UDP Discovery| R
    A -->|Khối qua HTTPS / mTLS| R
    B -->|Khối qua HTTPS / mTLS| R
    U[Trình duyệt cục bộ] --> G[LocalAdminGateway]
    G -->|API qua TLS nội bộ| R
    R --> Q[Queue và SchedulingStrategy]
    Q --> P[SourcePool và BandwidthLimiter]
    R --> DB[(SQLite metadata / history)]
    R --> D[Chunk / checkpoint / journal / SHA-256]
~~~

Java 21, Maven, HttpServer/HttpsServer, đa luồng; Bouncy Castle **1.87**, SQLite JDBC **3.55.0.0**; HTML/CSS/JavaScript và SVG nội bộ, không cần CDN.

Giữ hai chế độ thực nghiệm:

| Chế độ | Mục đích |
|---|---|
| HTTP học tập, bind loopback | Quan sát TCP handshake, HTTP request/response, UDP, manifest/bitmap bằng Wireshark |
| Auto-secure | J-PAKE cấp tin cậy ban đầu, dữ liệu qua HTTPS/TLS 1.3/mTLS; không tự hạ xuống HTTP |

Kênh bootstrap J-PAKE trao đổi chứng minh và chứng thư công khai; không phục vụ tệp. Giao diện quản trị chỉ mở trên máy chạy node, kiểm tra Host/Origin/token. Không tự cài chứng thư vào Windows hoặc thay Firewall.

## Build từ GitHub

Cần **JDK đầy đủ 21+** (có javac, jar, keytool), Git và Maven 3.9+. Lần đầu cần Internet để Maven tải hai dependency và plugin công khai; không cần dữ liệu riêng trong .build. Windows là nền tảng đã thực nghiệm.

~~~powershell
git clone --branch feature/final-project https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh.git
cd DoAnLapTrinhMangMayTinh
mvn -B clean package
~~~

Kết quả: target/lan-transfer.jar và target/lib/. Giữ hai phần này cạnh nhau khi chạy. Maven package bao gồm test; có thể chạy riêng mvn test. Các chương trình kiểm thử Java được gọi qua exec-maven-plugin; **583 assertions** là tổng các chương trình đó, không phải số test JUnit của Surefire.

Không có Maven thì dùng JDK và PowerShell:

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Test
~~~

Script tải dependency từ Maven Central và kiểm SHA-256. .build/maven-repository tại máy phát triển chỉ là cache tùy chọn, không phải đầu vào riêng bắt buộc.

## Chạy A, B và R

Sau build, mở **ba PowerShell** tại thư mục project, chạy mỗi lệnh trong một cửa sổ:

~~~powershell
java -jar target/lan-transfer.jar --auto-secure true --port 8081 --bind 0.0.0.0 --data data-lan-A
java -jar target/lan-transfer.jar --auto-secure true --port 8082 --bind 0.0.0.0 --data data-lan-B
java -jar target/lan-transfer.jar --auto-secure true --port 8083 --bind 0.0.0.0 --data data-lan-R
~~~

| Vai trò | Admin trên chính máy đó | HTTPS + UDP peer | Bootstrap |
|---|---|---|---|
| A | http://localhost:8081 | 18081 | 28081 |
| B | http://localhost:8082 | 18082 | 28082 |
| R | http://localhost:8083 | 18083 | 28083 |

Mỗi kho tự tạo định danh và khóa riêng lần đầu; không sao chép kho security giữa máy.

1. Trên A/B, **Chia sẻ tệp → Chọn tệp → Công bố tệp**; cùng nội dung có cùng fileId/SHA-256.
2. Trên R, **Thiết bị trong LAN → Ghép nối**; đối chiếu mã và xác nhận ở máy còn lại. Nếu discovery bị cô lập, nhập endpoint HTTPS thủ công.
3. **Nguồn trong LAN**: dùng https://IP-LAN-A:18081 và https://IP-LAN-B:18082. Trên một laptop có thể dùng 127.0.0.1; trên nhiều máy không dùng localhost của máy khác.
4. Tìm tệp, thêm hàng đợi; mở **Hiệu năng** hoặc **Lịch sử truyền**. Tạm dừng/tiếp tục, mô phỏng mất nguồn bằng việc dừng đúng cửa sổ node của mình.
5. Restart R với đúng --data cũ, mở lại trang để nhận token admin mới, kiểm tra recovery và nhấn Tiếp tục; đối chiếu Get-FileHash -Algorithm SHA256 nguồn/đích.
6. Hủy tin cậy ở danh bạ; backend từ chối request mới sau thu hồi. Request đã được chấp nhận có thể kết thúc.

Chỉ dùng LAN riêng tin cậy; mở cổng Firewall ở phạm vi Private/IP tối thiểu khi cần. Không dừng JVM khác hoặc tắt Firewall/Defender để demo.

## Apache NetBeans

File → Open Project → chọn thư mục chứa pom.xml; chọn Java Platform 21+, encoding UTF-8. RunSourceA/RunSourceB/RunReceiverR là Maven profile không có khoảng trắng, main class vn.doan.laptrinhmang.Main.

Các profile F6 mặc định giữ **HTTP loopback học tập**, kho data-netbeans-A/B/R và cổng 8081–8083. Chúng không tự bật auto-secure. Muốn chạy bảo mật, sao lưu cấu hình Actions và dùng exec.appArgs tương ứng các lệnh trên, hoặc chạy ba terminal. Không sửa cấu hình cá nhân ngoài project. **CK05.1 chưa nghiệm thu thao tác F6 GUI.**

## Lập lịch và số liệu

- **Round-robin:** giữ thứ tự khối và xoay nguồn như chế độ cũ.
- **Rarest-first:** ưu tiên khối có ít bản sao theo availability bitmap; khác với bài toán chọn nguồn nhanh.
- **Adaptive:** thứ tự khối cố định, xếp nguồn hợp lệ bằng EWMA tốc độ/độ trễ ứng dụng, độ tin cậy, tải và phạt lỗi. Có thăm dò và backoff; không bỏ qua mTLS.
- Token bucket đọc streaming tối đa 16 KiB/lượt, phân lượt theo tệp; source cap 2 request khối/node/endpoint. Snapshot active lấy dưới khóa SourcePool.
- Throughput đo body HTTP thực; goodput đo byte khối mới đã xác minh. Byte phục hồi từ đĩa không được tính thành tốc độ mạng. Độ trễ ứng dụng không phải TCP RTT.

[Kiến trúc/công thức](CUOI_KY/CK05/KIEN_TRUC_VA_THUAT_TOAN.md) · [API và migration SQLite v4](CUOI_KY/CK05/API_VA_MIGRATION.md).

## Kiểm thử và benchmark

| Mốc | Kết quả | Phạm vi |
|---|---:|---|
| Clean build CK05.1 | 583 assertions Java PASS | SQLite/queue/history, pairing, recovery, Adaptive và hồi quy giữa kỳ |
| Smoke CK05.1 | 15 PASS | 3 JVM độc lập, mTLS/J-PAKE, restart, SHA-256, thu hồi |
| Benchmark CK05 | 150/150 lượt; 195 hash khớp | 10 kịch bản × 3 thuật toán × 5 lượt, có warmup riêng |

**Benchmark dùng HTTP loopback, nguồn mô phỏng Python và Java receiver; không đại diện LAN vật lý hoặc throughput mTLS.** Adaptive không luôn nhanh nhất: median tốt hơn RR ở B02/B03/B07, chậm hơn ở B01/B04. Rarest-first phù hợp phân bố khối không đồng đều.

![Benchmark CK05](CUOI_KY/CK05/ket-qua/01_completion.png)

[Số liệu tổng hợp CSV](CUOI_KY/CK05/ket-qua/summary.csv) · [Scope/hash benchmark](CUOI_KY/CK05/ket-qua/benchmark-build.json) · [Kết quả CK05](CUOI_KY/CK05/KET_QUA_BENCHMARK.md) · [Rà soát artifact CK05.1](CUOI_KY/CK05_1/BAO_CAO_CK05_1.md).

Mốc 150 lượt gắn với JAR e14e8c70…; JAR clean build CK05.1 có fingerprint class khác dù HTML trùng byte. Không coi hai artifact trùng nhau hoặc áp số liệu cũ thành phép đo mới; không chạy lại 150 lượt trong CK05.1. Xem báo cáo đối chiếu để biết giới hạn.

Tái tạo benchmark (Python3.12+, đã thử3.13, và thư viện phát triển là tùy chọn, không cần để chạy ứng dụng):

~~~powershell
python -m pip install -r scripts/requirements-dev.txt
python scripts/ck05_benchmark.py --repeats 5
python scripts/ck05_analyze.py
~~~

[Hướng dẫn khôi phục/test probe từ source](CUOI_KY/CK05_1/KHOI_PHUC_TU_SOURCE.md). Không có runtime, khóa sẵn hoặc ZIP riêng bắt buộc trong Git.

## Giới hạn và hướng tiếp

Chưa nghiệm thu CK03.2–CK05 trên LAN nhiều máy vật lý hoặc F6 GUI. HTTP benchmark không mô phỏng đầy đủ NIC/CPU/đĩa chung của nguồn; chỉ 5 lượt/cấu hình. Adaptive là heuristic, không phải AI hay tối ưu tuyệt đối. Trace hữu hạn; các counter cũ thiếu chứng cứ không được tự dựng lại. Cap mới không thu hồi request đang chạy, nên phiên thêm muộn có thể phải đợi khối của phiên rất chậm. Chứng thư gắn SAN/IP; đổi mạng có thể cần xử lý lại chứng thư/tin cậy sau xác minh.

CK06 dự kiến dashboard theo sự kiện/SSE có snapshot và fallback polling; CK07 thực nghiệm LAN/bảo mật; CK08 đóng gói và bảo vệ. **Chưa triển khai CK06.** Tiếp tục giữ UDP/TCP/HTTP/HTTPS/TLS/mTLS/J-PAKE/SHA-256, manifest/bitmap, đa luồng và checkpoint/retry/failover/recovery.

[Trạng thái dự án](PROJECT_STATUS.md) · [Kế hoạch 8 tuần](CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN_V2.md) · [Kiến trúc](CUOI_KY/02_KIEN_TRUC/KIEN_TRUC_DE_XUAT.md).

Dữ liệu chạy, khóa/chứng thư, SQLite, Office/PDF riêng, ghi âm, capture thô, runtime/Portable và backup giữ cục bộ; không đưa vào commit mốc này. Các liên kết evidence/ trong báo cáo cũ chỉ tới minh chứng cục bộ, không phải tệp phân phối trên GitHub.
