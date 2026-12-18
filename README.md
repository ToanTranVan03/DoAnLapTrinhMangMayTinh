# LAN Transfer · Nhóm 6

**Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.**

Hai nguồn A và B cùng chia sẻ một tệp. Máy nhận R tải song song từng khối, kiểm tra SHA-256 và lưu tiến độ. Nếu cả hai nguồn ngừng phản hồi, R giữ các khối hợp lệ. Sau khi khởi động lại, R đọc checkpoint và chỉ tải phần còn thiếu.

[Kịch bản 38 slide](docs/bao-ve/KICH_BAN_V13.md) · [92 câu phản biện](docs/bao-ve/PHAN_BIEN.md) · [Kết quả LAN và kiểm thử](docs/progress/PROMPT_41_5_GITHUB.md)

[Chạy nhanh](#chay-nhanh) · [Xem quá trình phục hồi](#phuc-hoi) · [Hướng dẫn F6](docs/HUONG_DAN_NETBEANS_F6.md) · [Kết quả kiểm tra](docs/progress/PROMPT_39_README_GITHUB.md)

![Dashboard máy nhận R với hai nguồn A và B, bản đồ khối và tỷ lệ đóng góp](docs/images/lan-transfer/dashboard.png)

<details>
<summary>Xem Dashboard nền tối</summary>

![Dashboard nền tối của máy nhận](docs/images/lan-transfer/dark.png)

</details>

## Giai đoạn cuối kỳ CK01–CK03

Nhánh phát triển hiện tại là `feature/final-project`. Mốc giữa kỳ nằm trên `main` và tag local `midterm-group6-v1`. Thư mục làm việc tại máy nhóm là `D:\DoAnLapTrinhMang`, một worktree duy nhất.

- CK01 thiết lập mốc nguồn, kế hoạch 8 tuần và baseline kiểm thử.
- CK02 bổ sung UUID bền theo kho dữ liệu, UUID phiên chạy, tên tiếng Việt, UDP v1/v2 và danh bạ ONLINE/STALE/EXPIRED. Dò thiết bị và lựa chọn nguồn tải là hai thao tác riêng.
- CK03 bổ sung yêu cầu ghép nối có mã 6 số, hạn 120 giây, tối đa 3 lần nhập sai, lưu pin khóa công khai và thu hồi quyền. Chế độ chỉ chia sẻ cho thiết bị tin cậy kiểm tra chứng thư trên từng request dữ liệu.

Ghép nối cần HTTPS/mTLS đã cấp phát chứng thư hai phía, SAN khớp địa chỉ và truststore phù hợp. Cấu hình F6 mặc định tiếp tục chạy HTTP ở chế độ chia sẻ thông thường. [Hướng dẫn mTLS và NetBeans](CUOI_KY/CK03/HUONG_DAN_DEMO.md) · [Kiến trúc và API](CUOI_KY/CK03/KIEN_TRUC_API.md) · [Giới hạn bảo mật](CUOI_KY/CK03/BAO_MAT_VA_GIOI_HAN.md) · [Kế hoạch 8 tuần](CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN.md).

### Cách đếm kiểm thử

`.\build.ps1 -Test` chạy 10 chương trình Java với **450 phép kiểm tra** gồm 411 giữa kỳ + 17 CK02 + 22 CK03. CK02 còn có 3 ca tích hợp trong `scripts/ck02_demo.py`. Con số 453 trước đây cộng 450 phép Java với 3 ca tích hợp; hai loại đơn vị được ghi riêng trong báo cáo hiện tại. Thực nghiệm CK03 bổ sung ba JVM mTLS, trình duyệt và recovery nằm trong `scripts/ck03_demo.py`.

Hai script minh chứng dùng Python với requests, websockets, Pillow; CK03 còn cần cryptography. Cần Chrome và JDK trên Windows. Script tạo khóa/chứng thư dùng riêng cho test dưới target. Các lệnh sinh ảnh/ZIP trong script chỉ dùng khi cần tái lập bộ minh chứng cục bộ.

Nhóm đã kiểm thử nhiều tiến trình trên một laptop. F6, thao tác chứng thư của trình duyệt và LAN vật lý CK03 cần được xác nhận trực tiếp. [Báo cáo rà soát trước lưu phiên bản](docs/progress/PROMPT_CK03_RASOAT_GITHUB.md).

<a id="chay-nhanh"></a>
## Chạy nhanh từ GitHub

Dùng Windows, PowerShell, Git và JDK đầy đủ từ 21 trở lên. Nhóm đã dùng JDK 22.0.2 và Apache NetBeans 22. Tài nguyên giao diện nằm trong dự án. Maven có thể cần Internet để tải plugin lần đầu.

~~~powershell
git clone https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh.git
cd DoAnLapTrinhMangMayTinh
git switch feature/final-project
~~~

### Kiểm tra tự động trước khi mở IDE

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Test
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo.ps1 -SmokeTest -FirstPort 18581 -SizeMiB 8
~~~

Lệnh đầu tạo `target/lan-transfer.jar` và chạy mười chương trình kiểm thử Java. Lệnh sau cần ba cổng trống liên tiếp. Script tự tạo mẫu, chạy ba JVM, tải từ hai nguồn, đối chiếu SHA-256, khởi động lại nguồn và máy nhận rồi dừng các JVM thử. Khi thành công, đầu ra có dòng `PASS: three JVMs`.

### Chạy bằng NetBeans F6

1. Trong thư mục vừa clone, **trước lần chạy F6 đầu tiên**, tạo hai bản giống nhau của tệp ngẫu nhiên 128 MiB bằng PowerShell.

   ~~~powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\prepare-netbeans-demo.ps1
   ~~~

   Nếu đã có kho dữ liệu, script sẽ dừng để giữ phiên cũ. Dùng thư mục clone mới khi cần mẫu khác.
2. Mở **File → Open Project**, chọn thư mục chứa `pom.xml`, đặt làm Main Project rồi **Clean and Build** khi chưa chạy node nào.
3. Chọn **Set Configuration** theo ba dòng đầu bên dưới, nhấn **F6** từng lần và giữ các tiến trình trước. Lớp chính là `vn.doan.laptrinhmang.Main`.

| Cấu hình | Giao diện | Kho dữ liệu |
|---|---|---|
| RunSourceA | [A · xanh dương](http://localhost:8081) | data-netbeans-A |
| RunSourceB | [B · tím](http://localhost:8082) | data-netbeans-B |
| RunReceiverR | [R · xanh ngọc](http://localhost:8083) | data-netbeans-R |
| RunDefault | [Node đơn](http://localhost:8080) | data |

**Trên giao diện Web**

1. Kiểm tra A và B cùng chia sẻ một mã tệp. Nếu chưa thấy, trên từng nguồn vào **Chia sẻ tệp → Chọn tệp**, kiểm tra tên và dung lượng rồi bấm **Công bố tệp**. Cũng có thể nhập đường dẫn tuyệt đối đến `shared/sample-128MiB.bin` trong kho tương ứng.
2. Mở R, chọn **Tìm node** rồi **Tìm tệp**. Nếu UDP bị chặn, lưu hai nguồn `http://127.0.0.1:8081` và `http://127.0.0.1:8082` thủ công. Chọn tệp có hai nguồn, giới hạn tốc độ để kịp quan sát, bắt đầu tải và mở **Trình diễn**.

Không chạy đồng thời cấu hình F6 và `demo-control.ps1` trên cùng cổng. [Xem cách xử lý lỗi F6](docs/HUONG_DAN_NETBEANS_F6.md).

<a id="phuc-hoi"></a>
## Từ mất nguồn đến hoàn tất

Ảnh chụp trên Chrome từ một lượt truyền thật 128 MiB trên **một laptop Windows**. Bản thử dùng A, B, R ở cổng 18081, 18082, 18083 để tránh xung đột với cổng mặc định. Các con số dưới đây thuộc riêng lượt này.

### 1. Tải song song và chuyển nguồn

![Chế độ trình diễn khi hai nguồn đang cấp khối](docs/images/lan-transfer/transfer.png)

Dừng riêng A khi tệp còn đang tải. R ghi nhận yêu cầu lỗi với A và tiếp tục nhận khối từ B. Trạng thái nguồn phản ánh các yêu cầu đã quan sát.

![Yêu cầu tới A thất bại trong khi B vẫn truyền](docs/images/lan-transfer/failover.png)

### 2. Dừng B và khởi động lại R

Khi cả hai nguồn ngừng phục vụ, R chuyển sang **WAITING** và giữ 24/128 khối. Khởi động lại R với đúng kho cũ rồi làm mới trang. **RECOVERY · PAUSED** cho biết R đã đọc lại 24 khối từ đĩa và còn thiếu 104 khối.

![WAITING khi cả hai nguồn không phản hồi](docs/images/lan-transfer/waiting.png)

![R phục hồi 24 khối từ đĩa sau khi khởi động lại](docs/images/lan-transfer/recovery.png)

### 3. Mở lại B và nhấn Tiếp tục

![Bắt đầu tải lại phần còn thiếu từ B](docs/images/lan-transfer/resume.png)

![Hoàn tất 128 khối, SHA-256 hợp lệ](docs/images/lan-transfer/completed.png)

**Đọc kết quả theo hai cách.** Trong toàn phiên, A cấp 10 khối và B cấp 118 khối. Sau khi R khởi động lại, 24 khối có sẵn trên đĩa và 104 khối nhận thêm qua mạng. Cả hai cách tính đều cho 128 khối. SHA-256 của A, B và R trùng nhau.

## Thành viên Nhóm 6

| Thành viên | Trách nhiệm chính | Phân công |
|---|---|---:|
| **Trần Văn Toàn · Trưởng nhóm** | Kiến trúc, HTTP, giao diện, tích hợp và điều phối demo | 25% |
| Dương Gia Huy | UDP Discovery, TCP, tìm nguồn, manifest và Wireshark | 25% |
| Nguyễn Chí Tú | Chia ghép khối, tải đa luồng, chọn nguồn, SHA-256 và hiệu năng | 25% |
| Nguyễn Dương Trường Vũ | Retry, failover, checkpoint, resume, TLS và mTLS | 25% |

Tỷ lệ thể hiện kế hoạch phân công. [Phân công chi tiết](docs/PHAN_CONG_NHOM.md) · [Kế hoạch sáu tuần](docs/TIMELINE_NHOM.md)

## Mục tiêu và phạm vi

- Tận dụng nhiều nguồn có cùng nội dung để truyền tệp trong LAN.
- Giữ các khối đã xác minh khi nguồn mất kết nối; tiếp tục sau khi nguồn hoạt động lại.
- Giải thích và minh chứng vai trò TCP, UDP, HTTP, HTTPS/TLS trong mã nguồn.
- Cung cấp giao diện quan sát tiến độ, đóng góp nguồn và nhật ký để báo cáo giữa kỳ.

Đã chạy kiểm thử tự động và demo ba tiến trình trên **cùng máy Windows (loopback)**. Đã thu [UDP, TCP và HTTP](docs/wireshark/BAO_CAO_THUC_NGHIEM.md) và [TLS, mTLS](docs/progress/PROMPT_15_CAPTURE_TLS.md) trên loopback. Portable V1 đã truyền và phục hồi trên hai laptop. Không dùng số đo loopback để kết luận hiệu năng LAN.

## Kiến trúc hệ thống

Mỗi node vừa là nguồn vừa là máy nhận. Không có tracker trung tâm. Các nguồn có cùng ID SHA-256 được gộp; máy nhận tải những khối còn thiếu và có thể chia sẻ khối hợp lệ cho node khác.

~~~mermaid
flowchart LR
    A["Node A — nguồn tệp"] -->|"HTTP hoặc HTTPS: manifest / availability / chunk"| R["Node R — nhận, xác minh, checkpoint"]
    B["Node B — cùng ID SHA-256"] -->|"HTTP hoặc HTTPS: khối dữ liệu"| R
    A -. "UDP discovery IPv4" .-> R
    B -. "UDP discovery IPv4" .-> R
    R -->|"Chia sẻ lại khối hoặc tệp hoàn tất"| P["Node nhận tiếp theo"]
    U["Trình duyệt tại máy chạy node"] -->|"API quản trị qua loopback"| R
~~~

Xem [13 sơ đồ hệ thống](docs/SO_DO_HE_THONG.md), [bản SVG](docs/diagrams/README.md) và [đối chiếu giao thức với code](docs/DOI_CHIEU_GIAO_THUC_VA_CODE.md).

## Công nghệ và giao thức mạng

| Thành phần | Vai trò |
|---|---|
| Java 21+, Maven | Mã nguồn, đóng gói và chạy kiểm thử |
| JDK HttpServer / HttpsServer | HTTP/HTTPS server của từng node |
| HttpURLConnection / HttpsURLConnection | Client lấy danh mục, manifest và khối |
| TCP | Luồng byte tin cậy cho HTTP/HTTPS; hệ điều hành xử lý handshake và truyền lại |
| UDP IPv4 / DatagramSocket | Tìm node qua broadcast và loopback, ghép phản hồi bằng nonce |
| TLS / mTLS, PKCS12 | Mã hóa, xác minh chứng thư máy chủ; tùy chọn chứng thư khách |
| SHA-256 | Định danh nội dung, xác minh từng khối và toàn tệp |
| HTML, CSS, JavaScript | Giao diện chạy trong trình duyệt, không cần npm |
| PowerShell | Build, demo, benchmark và cấu hình TLS trên Windows |

Ứng dụng **không tự lập trình TCP handshake**. Khối 1 MiB là đơn vị của ứng dụng, không phải một gói TCP.

## Chức năng đã triển khai

- Công bố tệp, gộp nhiều nguồn theo SHA-256, tìm node bằng **UDP Discovery** và truy vấn danh mục tệp qua HTTP/HTTPS.
- Tải đa nguồn, tối đa 4 worker mỗi phiên; khối 1 MiB, khối cuối có thể ngắn hơn.
- Lịch rarest-first và round-robin; giới hạn tổng băng thông tải của node.
- **Checkpoint, Resume, Failover**; trạng thái WAITING khi thiếu nguồn; kiểm tra lại khối trên đĩa sau restart.
- Tạm dừng, tiếp tục, hủy, xóa phiên; giữ tệp nguồn và tệp đầu ra theo quy tắc bảo vệ.
- Chia sẻ khối đang có, tự làm nguồn sau hoàn tất, dọn khối tạm sau khi kiểm tra tệp cuối.
- **Dashboard mạng**, thông tin cổng/bind/IP, HTTP/TLS và quan sát yêu cầu nguồn.
- **Chunk Visualization**, bảng byte/lỗi/đóng góp từng nguồn, lọc nhật ký.
- Lưu thống kê tích lũy qua restart; tách biệt số liệu tiến trình hiện tại và lịch sử.
- HTTPS và tùy chọn mTLS, kiểm tra trust/hostname, không tự hạ xuống HTTP.
- Quản trị giới hạn ở loopback, kiểm tra Host và token theo lần chạy.

## Cấu trúc thư mục

~~~text
.
├── src/main/java/vn/doan/laptrinhmang/  # Mã Java
├── src/main/resources/web/             # Giao diện trình duyệt
├── src/test/java/                      # 8 chương trình kiểm thử
├── .vscode/                            # Cấu hình VS Code
├── docs/                               # Báo cáo và hướng dẫn
│   ├── diagrams/                       # 13 sơ đồ SVG
│   ├── images/lan-transfer/                    # 8 ảnh giao diện hiện tại
│   └── slides/                         # PPTX/HTML V3 và bản cũ
├── pom.xml
├── nbactions.xml
├── build.ps1
├── run.ps1
├── demo-control.ps1
├── demo.ps1
├── benchmark-lan.ps1
└── setup-tls.ps1
~~~

Các thư mục runtime như target/, data/, data-*/, demo-data/, .build/, .tls/ và benchmark-results/ được Git bỏ qua. Không cần mang dữ liệu demo hay JAR từ máy cũ sang để build.

## Yêu cầu môi trường

- **JDK đầy đủ 21 trở lên**, có java, javac, jar; nhóm kiểm tra với JDK 22.
- Windows PowerShell để dùng các script .ps1; trình duyệt hiện đại.
- NetBeans hỗ trợ Maven hoặc VS Code với **Extension Pack for Java** nếu chạy bằng IDE.
- Maven khi dùng quy trình Maven; lần đầu có thể cần Internet để tải plugin.
- Không có phụ thuộc thư viện Java ngoài JDK. Quy trình build.ps1 không cần Maven hay npm.

## Chạy bằng VS Code

1. File → Open Folder → chọn repository.
2. Cài Extension Pack for Java, chờ Java import project.
3. Run and Debug → chọn **LAN Transfer :8080** → **F5**.
4. Nếu NetBeans đã giữ 8080, dùng **LAN Transfer :8084 (song song NetBeans)** với kho data-vscode riêng.

Cùng một thư mục mã nguồn có thể mở ở cả hai IDE. Mỗi tiến trình cần cổng và kho dữ liệu riêng. Lỗi Address already in use nghĩa là cổng đã có tiến trình khác, không phải lỗi biên dịch.

## Chạy bằng PowerShell

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
java -jar target/lan-transfer.jar --port 8080 --bind 127.0.0.1 --data data
~~~

Mở http://127.0.0.1:8080. Dừng bằng Ctrl+C. Bypass chỉ áp dụng cho tiến trình PowerShell được gọi, không thay đổi chính sách toàn hệ thống.

| Tham số | Ý nghĩa |
|---|---|
| --port | Cổng HTTP/HTTPS, mặc định 8080 |
| --data | Kho riêng của node, mặc định data |
| --bind | Địa chỉ lắng nghe; mặc định 0.0.0.0, dùng 127.0.0.1 khi demo cùng máy |

Dừng node trước khi clean build vì Windows có thể khóa JAR. Không để hai tiến trình dùng chung một kho dữ liệu.

## Demo ba node trên cùng máy

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Start
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Status
~~~

| Node | URL | Vai trò |
|---|---|---|
| A | http://127.0.0.1:8081 | Nguồn thứ nhất |
| B | http://127.0.0.1:8082 | Nguồn thứ hai |
| R | http://127.0.0.1:8083 | Máy nhận |

Lần đầu script tạo tệp ngẫu nhiên 128 MiB, hai bản sao cùng nội dung trong demo-data/product-live, công bố A/B, lưu hai nguồn cho R và đặt 1024 KiB/s, round-robin. R chưa tự tải: mở R → **Tìm tệp → Tải tệp**.

~~~powershell
# Thực hiện khi còn thiếu khối:
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action StopA
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action StopB
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action StartB
# Tạm dừng trên UI trước khi minh họa restart:
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action RestartR
# Dừng cả ba node:
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Stop
~~~

Start lại giữ nguyên dữ liệu. Xem [18 bước demo, lời thuyết trình và xử lý lỗi](docs/HUONG_DAN_DEMO_TUNG_BUOC.md). Script chỉ dừng tiến trình có PID, thời điểm tạo và đường dẫn khớp phiên đã quản lý.

## Chạy trên LAN nhiều máy

1. Chuẩn bị hai máy nguồn và một máy nhận, cùng mạng, JDK 21+.
2. Trên mỗi máy chạy node với --bind 0.0.0.0 và kho dữ liệu riêng.
3. Cho phép đúng cổng TCP/UDP trên mạng Private khi cần; không tắt toàn bộ firewall.
4. Hai nguồn công bố cùng nội dung tệp. Máy nhận dùng Tìm node hoặc nhập URL IP nguồn, mỗi URL một dòng.
5. Bảng quản trị mở bằng localhost trên chính từng máy; peer API mới phục vụ LAN.
6. Đo lại hash, failover và tốc độ theo [hướng dẫn ba máy Windows](docs/HUONG_DAN_LAN_BA_MAY_WINDOWS.md), ghi [phiếu kiểm thử](docs/PHIEU_KIEM_THU_LAN.md).

[Phiên LAN V1](docs/progress/PROMPT_41_5_GITHUB.md) đã hoàn tất trên hai laptop với hai nguồn cùng máy. V2 mới được kiểm tra trên một laptop.

## HTTPS và mTLS

~~~powershell
powershell -ExecutionPolicy Bypass -File .\setup-tls.ps1 -NodeName demo
powershell -ExecutionPolicy Bypass -File .\run.ps1 -Port 8443 -Data data-https -TlsKeyStore .tls/demo/node.p12 -TlsTrustStore .tls/demo/trusted.p12
~~~

Script hỏi mật khẩu ẩn hoặc đọc LAN_TLS_PASSWORD trong môi trường terminal. Không ghi mật khẩu vào code, command history hay repository. Chỉ trao đổi chứng thư công khai node.cer; không chia sẻ node.p12.

- Mở https://localhost:8443. Chứng chỉ tự ký cần được kiểm tra fingerprint và cấu hình tin cậy phù hợp.
- Nhiều máy cần SAN đúng IP/DNS, kho khóa riêng từng node và truststore chứa chứng thư peer đã xác minh.
- Thêm **-MutualTls** cho run.ps1 khi cần xác thực chứng thư khách. Trình duyệt cũng cần chứng thư khách phù hợp.
- Client Java giữ kiểm tra trust và hostname; node HTTPS không nhận danh sách nguồn HTTP.

Xem [cấu hình TLS/mTLS và vòng đời phiên](docs/TRIEN_KHAI_TIEP.md). Các ca trust sai, hostname sai và thiếu/sai chứng thư khách được kiểm thử tự động trên loopback; triển khai chứng thư trên các máy thật vẫn cần xác minh.

## Kiểm thử và benchmark

~~~powershell
# Clean build và kiểm thử Maven:
mvn clean package
# Hoặc build JDK trực tiếp và chạy đủ 8 chương trình:
powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test
~~~

| Bộ kiểm thử | Assertion |
|---|---:|
| IntegrationTest | 35 |
| NetworkExtensionTest | 55 |
| SecurityLifecycleTest | 47 |
| TransferOptimizationTest | 66 |
| DeploymentTest | 59 |
| ObservabilityTest | 20 |
| AcceptanceRegressionTest | 70 |
| FilePickerTest | 59 |
| **Tổng** | **411** |

Assertion không tương đương 411 ca kiểm thử độc lập. Một trial benchmark cố ý lỗi trong DeploymentTest được dùng để kiểm tra báo cáo thất bại; kết luận suite và exit code mới xác định lượt kiểm thử đạt.

Benchmark riêng, sau khi A/B công bố cùng tệp:

~~~powershell
powershell -ExecutionPolicy Bypass -File .\benchmark-lan.ps1 -SourceA http://127.0.0.1:8081 -SourceB http://127.0.0.1:8082 -FileId <SHA256_TEP> -Runs 3
~~~

Thay `<SHA256_TEP>` bằng ID thật từ giao diện. Công cụ chạy A/B/A+B, receiver riêng mỗi trial, kiểm tra hash độc lập và xuất JSON/CSV. [Kết quả nghiệm thu](docs/KET_QUA_BENCHMARK_NGHIEM_THU.json) có 9/9 lượt đạt trên loopback với mẫu 3 MiB + 17 byte. Đây không phải kết quả hiệu năng LAN và không chứng minh đa nguồn luôn nhanh hơn.

## Tài liệu và minh chứng

Bộ giữa kỳ Nhóm 6 dùng **Word V9 FINAL** và **PowerPoint V11 HUTECH** gồm 35 slide. Nhóm giữ riêng bộ FINAL_V2, ZIP nộp bài và dữ liệu demo. Các bản Office cũ trong lịch sử kho chỉ dùng để đối chiếu.

- [Trạng thái dự án](PROJECT_STATUS.md) · [Kiểm tra đóng gói](docs/progress/PROMPT_38_DONG_GOI_NHOM_6.md)
- [Hướng dẫn NetBeans](docs/HUONG_DAN_NETBEANS_F6.md) · [Demo trên nhiều máy](docs/HUONG_DAN_LAN_BA_MAY_WINDOWS.md)
- [Kiến thức mạng](docs/KIEN_THUC_LAP_TRINH_MANG.md) · [Đối chiếu giao thức với mã Java](docs/DOI_CHIEU_GIAO_THUC_VA_CODE.md) · [Sơ đồ](docs/diagrams/README.md)
- [Hướng dẫn Wireshark](docs/HUONG_DAN_WIRESHARK.md) · [Minh chứng Wireshark](docs/wireshark/README.md) · [Ảnh giao diện trước đây](docs/images/demo/README.md)

Để kiểm tra tệp đã tải, chạy lệnh sau khi R còn hoạt động. Đổi URL nếu bạn dùng cổng khác.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\collect-evidence.ps1 -Url http://127.0.0.1:8083 -VerifyFiles
~~~

Kết quả nằm trong `evidence/`. Giữ bản xuất tại máy vì có thể chứa tên máy, đường dẫn và thông tin phiên.

## Giới hạn hiện tại

- Chưa kiểm chứng ba máy vật lý độc lập, V2 qua LAN, firewall/broadcast thực, máy chiếu và reboot/mất điện.

- UDP discovery không xác thực; dùng TLS để xác minh kết nối dữ liệu khi cần.
- Số liệu nguồn phản ánh yêu cầu gần nhất, không phải heartbeat hay bảo đảm nguồn đang online.
- Chưa có phân quyền từng tệp, CA/thu hồi chứng thư, NAT traversal hay tracker Internet.

## Hướng phát triển

Kiểm thử LAN ba máy, thu lưu lượng trên mạng được phép rồi đo nhiều kích thước tệp, đánh giá lịch tải và nghẽn cổ chai. Các hướng tiếp theo gồm quản lý quota, giới hạn upload, heartbeat nguồn, lưu nguồn gốc khối bền vững và quản lý chứng thư. Không xem các hướng này là chức năng đã hoàn thành.
