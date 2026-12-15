# Hệ thống truyền tệp phân tán đa nguồn trong mạng LAN

**Nhóm 6 · 15/12/2026.** Trưởng nhóm Trần Văn Toàn điều phối demo. Bộ nộp tại máy dùng Word V9 và PowerPoint V11 HUTECH, 35 slide. Giao diện LAN Transfer có logo và biểu tượng A xanh dương, B tím, R xanh ngọc. [Chạy NetBeans](docs/HUONG_DAN_NETBEANS_F6.md) · [Kiểm tra đóng gói](docs/progress/PROMPT_38_DONG_GOI_NHOM_6.md).

Hai bản mã nguồn giải nén đạt 352/352 kiểm tra mỗi bản. Truyền thử 8 MiB qua hai nguồn trên một laptop, SHA-256 khớp. Phiên F6 128 MiB mới phục hồi 52 khối, kết thúc A 14 và B 114. Chưa đánh giá LAN nhiều máy vật lý.

## Chạy nhanh trên NetBeans 22

Dùng JDK 22. Chọn **File → Open Project** và mở thư mục chứa `pom.xml`. Chọn **Set Configuration** rồi nhấn **F6** lần lượt với `RunSourceA` (8081), `RunSourceB` (8082) và `RunReceiverR` (8083). Giữ cả ba tiến trình. Mở [máy nhận R](http://localhost:8083) để tìm nguồn và tải tệp. Xem [hướng dẫn F6](docs/HUONG_DAN_NETBEANS_F6.md) để chuẩn bị dữ liệu trước lần chạy đầu.

## Các phiên bản và lần thử trước

> [Bộ báo cáo trước](docs/FINAL_BAO_CAO_GIUA_KY/README.md) gồm Word V8 và PowerPoint V10 tại máy. Các liên kết phiên bản cũ bên dưới dùng để đối chiếu lịch sử.

## Phiên F6 trước và phục hồi 128 MiB · 15/12/2026

Người dùng đã trực tiếp xác nhận F6 trên NetBeans 22 với JDK 22. A, B và R chạy đồng thời trên một laptop Windows qua 127.0.0.1. R giữ 116 khối sau restart (A 30, B 86). Chỉ bật B và nhấn Tiếp tục, B cấp thêm 12 khối. Kết quả cuối A 30, B 98, đủ 128/128. Codex đối chiếu sáu ảnh, checkpoint, JSON, 128 khối trên đĩa và Get-FileHash. JSON ghi lần mở lại thứ hai sau khi hoàn thành với 128 khối và 0 byte tải mới. Ba tệp trùng SHA-256. Chưa xác định phương thức lấy địa chỉ ban đầu trong lần này.

[Thực nghiệm](docs/THUC_NGHIEM_NETBEANS_F6.md) · [CSV](docs/SHA256_NETBEANS_F6.csv) · [Demo V9](docs/KICH_BAN_DEMO_V9.md) · [80 câu phản biện](docs/PHAN_BIEN_V4.md) · [Nhật ký](docs/progress/PROMPT_31_NETBEANS_F6_V9.md)

Bản báo cáo dùng tại máy là Word V7 (34 trang), PowerPoint V9 HUTECH (32 slide) và kịch bản V9 (17 trang). Mỗi người dự kiến nói 180 giây. Chưa thử LAN vật lý và máy chiếu. Các mốc chưa xác nhận F6 bên dưới ghi trạng thái của những lần kiểm tra trước.

## Bản lưu V5 • 15/12/2026

[Word V5](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V5.docx) · [PDF 28 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V5.pdf) · [PowerPoint V5](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V5.pptx) · [PDF 25 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V5.pdf)

[Kịch bản V5](docs/KICH_BAN_THUYET_TRINH_V5.md) · [Đọc 17 ảnh](docs/GIAI_THICH_17_ANH_WIRESHARK.md) · [Phản biện Wireshark](docs/CAU_HOI_PHAN_BIEN_WIRESHARK.md)

Đã tích hợp 17 ảnh Wireshark và ảnh UDP bổ sung trên loopback. Phân công và lịch làm việc vẫn là đề xuất.

### Bản V4 lưu để đối chiếu

[Đánh giá độc lập](CHATGPT_REVIEW.md) · [Kiểm tra trước báo cáo](CHECKLIST_BAO_CAO.md) · [Việc thủ công](DANH_SACH_VIEC_CAN_LAM_THU_CONG.md)

[Word](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V4.docx) · [PDF 16 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V4.pdf) · [PowerPoint](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V4.pptx) · [PDF 21 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V4.pdf) · [Tra mã và lời thoại](docs/ON_TAP_V4.md) · [60 câu](docs/PHAN_BIEN_V4.md) · [Demo](docs/DEMO_NETBEANS_V4.md)

Maven CLI đạt 342 assertion, JDI kết nối và 4 JVM phản hồi HTTP 200 trên cổng riêng. Đây là mốc trước khi kiểm tra F6 tại máy. V3 được giữ làm bản tham khảo.

## Trạng thái triển khai mới nhất

**[Xem PROJECT_STATUS.md](PROJECT_STATUS.md)** · [Nhật ký từng giai đoạn](docs/progress/) · [Số liệu Wireshark](docs/wireshark/README.md)

## Giới thiệu

Đồ án Lập trình mạng máy tính — **Nhóm 6**. Ứng dụng Java cho phép nhiều máy cùng cung cấp một tệp, tải theo khối, kiểm tra SHA-256 và phục hồi khi mất kết nối.

**Bản tham khảo trước V4** • báo cáo Word V3, PowerPoint V3 **22 slide**, **13 sơ đồ SVG**, **45 câu phản biện** và **15 câu trọng tâm**. Kết quả kiểm thử được ghi trong [biên bản nghiệm thu](docs/NGHIEM_THU_DO_AN_GIUA_KY.md) và [kiểm tra sản phẩm](docs/KET_QUA_KIEM_TRA_SAN_PHAM_VA_DEMO.md).

## Thành viên

| Thành viên | Nhóm |
|---|---|
| Trần Văn Toàn | 1 |
| Dương Gia Huy | 1 |
| Nguyễn Chí Tú | 1 |
| Nguyễn Dương Trường Vũ | 1 |

Phân công và timeline trong [kế hoạch nhóm](docs/KE_HOACH_NHOM.md) là đề xuất cần nhóm xác nhận, không phải bằng chứng đóng góp cá nhân.

## Mục tiêu và phạm vi

- Tận dụng nhiều nguồn có cùng nội dung để truyền tệp trong LAN.
- Giữ các khối đã xác minh khi nguồn mất kết nối; tiếp tục sau khi nguồn hoạt động lại.
- Giải thích và minh chứng vai trò TCP, UDP, HTTP, HTTPS/TLS trong mã nguồn.
- Cung cấp giao diện quan sát tiến độ, đóng góp nguồn và nhật ký để báo cáo giữa kỳ.

Đã chạy kiểm thử tự động và demo ba tiến trình trên **cùng máy Windows (loopback)**. Đã thu [UDP, TCP và HTTP](docs/wireshark/BAO_CAO_THUC_NGHIEM.md) và [TLS, mTLS](docs/progress/PROMPT_15_CAPTURE_TLS.md) trên loopback. **Chưa nghiệm thu LAN nhiều máy**. Không dùng số đo loopback để kết luận hiệu năng LAN.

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

- Công bố tệp, gộp nhiều nguồn theo SHA-256, tìm tệp và tìm node bằng **UDP Discovery**.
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

## Giao diện thực tế

Các ảnh dưới đây chụp từ ứng dụng Java đang chạy, không phải mockup. Phiên demo dùng tệp 128 MiB, ba tiến trình trên cùng máy. [23 tệp ảnh, 22 nội dung khác nhau và phạm vi chụp](docs/images/demo/README.md).

**Tổng quan node R**

![Giao diện tổng quan node R](docs/images/demo/01-tong-quan-node-r-1366.png)

**Dashboard thông tin mạng**

![Dashboard mạng](docs/images/demo/02-dashboard-mang.png)

**Tệp tìm được từ hai nguồn**

![Danh mục tệp](docs/images/demo/06-danh-sach-tep.png)

**Lưới khối đang truyền**

![Trực quan hóa chunk](docs/images/demo/08-truc-quan-chunk.png)

**Đóng góp thực tế của từng nguồn**

![Đóng góp hai nguồn](docs/images/demo/09-dong-gop-tung-nguon.png)

**Cấu hình của bộ ảnh:** lúc tải/mất nguồn/phục hồi dùng 128 MiB, **2048 KiB/s, round-robin**; cuối lượt tăng 16384 KiB/s để hoàn tất. demo-control.ps1 hiện mặc định **1024 KiB/s**. Ảnh WAITING hiển thị trung bình phiên, không phải tốc độ tức thời. [Giải thích và đo kiểm thật](docs/KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md).

**Mất cả hai nguồn và chờ phục hồi**

![WAITING khi mất nguồn](docs/images/demo/12-mat-hai-nguon-waiting.png)

**Khôi phục sau restart máy nhận**

![Checkpoint sau restart](docs/images/demo/14-restart-may-nhan-phuc-hoi.png)

Ảnh HTTPS nằm trong thư viện demo. Chứng chỉ demo tự ký; trình duyệt chụp dùng hồ sơ tạm với ngoại lệ đúng SPKI của chứng chỉ, đồng thời một client độc lập đã xác minh trust và hostname. Ảnh không chứng minh Windows đã tin cậy chứng chỉ hoặc mTLS đã được bật.

## Cấu trúc thư mục

~~~text
.
├── src/main/java/vn/doan/laptrinhmang/  # 13 lớp Java
├── src/main/resources/web/             # Giao diện trình duyệt
├── src/test/java/                      # 7 chương trình kiểm thử
├── .vscode/                            # Cấu hình VS Code
├── docs/                               # Báo cáo và hướng dẫn
│   ├── diagrams/                       # 13 sơ đồ SVG
│   ├── images/demo/                    # 23 tệp PNG ứng dụng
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

- **JDK đầy đủ 21 trở lên**, có java, javac, jar; dùng JDK 21 để tái lập phiên kiểm tra.
- Windows PowerShell để dùng các script .ps1; trình duyệt hiện đại.
- NetBeans hỗ trợ Maven hoặc VS Code với **Extension Pack for Java** nếu chạy bằng IDE.
- Maven khi dùng quy trình Maven; lần đầu có thể cần Internet để tải plugin.
- Không có phụ thuộc thư viện Java ngoài JDK. Quy trình build.ps1 không cần Maven hay npm.

Clone repository rồi mở terminal tại thư mục chứa pom.xml:

~~~powershell
git clone https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh.git
cd DoAnLapTrinhMangMayTinh
~~~

## Chạy bằng NetBeans

1. File → Open Project → chọn thư mục chứa pom.xml.
2. Cấu hình JDK 21+ nếu IDE yêu cầu.
3. Run Project / **F6**, lớp chạy **vn.doan.laptrinhmang.Main**.
4. Mở http://localhost:8080 trên chính máy chạy node.

[Hướng dẫn NetBeans](docs/HUONG_DAN_NETBEANS_CHI_TIET.md) mô tả RunDefault (8080), RunSourceA (8081), RunSourceB (8082) và RunReceiverR (8083). Maven mặc định bind 127.0.0.1. Chỉ dùng một bộ node trên cùng các cổng. Người dùng đã chạy F6 thành công với A, B và R.

nbactions.xml có cấu hình Run/Debug. Không chạy Benchmark.java như ứng dụng chính: chương trình benchmark cần tham số nguồn và ID tệp.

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

Đây là hướng dẫn triển khai; **chưa có kết quả nghiệm thu LAN vật lý** trong repository.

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
# Hoặc build JDK trực tiếp và chạy đủ 7 chương trình:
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
| **Tổng** | **352** |

Assertion không tương đương 352 ca kiểm thử độc lập. Một trial benchmark cố ý lỗi trong DeploymentTest được dùng để kiểm tra báo cáo thất bại; kết luận suite và exit code mới xác định lượt kiểm thử đạt.

Benchmark riêng, sau khi A/B công bố cùng tệp:

~~~powershell
powershell -ExecutionPolicy Bypass -File .\benchmark-lan.ps1 -SourceA http://127.0.0.1:8081 -SourceB http://127.0.0.1:8082 -FileId <SHA256_TEP> -Runs 3
~~~

Thay <SHA256_TEP> bằng ID thật từ giao diện. Công cụ chạy A/B/A+B, receiver riêng mỗi trial, kiểm tra hash độc lập và xuất JSON/CSV. [Kết quả nghiệm thu](docs/KET_QUA_BENCHMARK_NGHIEM_THU.json) có 9/9 lượt đạt trên loopback với mẫu 3 MiB + 17 byte. Đây không phải kết quả hiệu năng LAN và không chứng minh đa nguồn luôn nhanh hơn.

Demo UI 128 MiB kiểm chứng mất nguồn, phục hồi và chia sẻ lại: [minh chứng](docs/MINH_CHUNG_DEMO_SAN_PHAM.json).

## Tài liệu báo cáo hiện hành

| Nội dung | Tài liệu |
|---|---|
| Mục lục đầy đủ và phiên bản | [docs/README.md](docs/README.md) |
| Báo cáo giữa kỳ | [Word V3](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V3.docx), [Markdown](docs/BAO_CAO_GIUA_KY.md) |
| Bộ trình bày 22 slide | [PowerPoint V3](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V3.pptx), [HTML offline](docs/slides/BAO_CAO_GIUA_KY_V3.html) |
| Thuyết trình | [Kịch bản V3](docs/slides/KICH_BAN_THUYET_TRINH_V3.md) |
| Demo | [Hướng dẫn từng bước](docs/HUONG_DAN_DEMO_TUNG_BUOC.md) |
| LAN ba máy | [Windows LAN](docs/HUONG_DAN_LAN_BA_MAY_WINDOWS.md) |
| Capture gói tin | [Wireshark](docs/HUONG_DAN_WIRESHARK.md) |
| Kiến thức mạng | [TCP, UDP, HTTP, TLS và phục hồi](docs/KIEN_THUC_LAP_TRINH_MANG.md) |
| Giải thích mã | [Source code](docs/GIAI_THICH_SOURCE_CODE.md), [giao thức và vị trí code](docs/DOI_CHIEU_GIAO_THUC_VA_CODE.md) |
| Phản biện | [45 câu](docs/CAU_HOI_PHAN_BIEN.md), [15 câu trọng tâm](docs/15_CAU_HOI_QUAN_TRONG_NHAT.md) |
| Nghiệm thu | [Biên bản](docs/NGHIEM_THU_DO_AN_GIUA_KY.md), [kiểm tra trực tiếp](docs/KET_QUA_KIEM_TRA_SAN_PHAM_VA_DEMO.md) |
| Minh họa | [Ảnh thật](docs/images/demo/README.md), [13 sơ đồ SVG](docs/diagrams/README.md) |

Giữ các bản V1/V2 và V3 trước nghiệm thu làm lịch sử; dùng V3 ở đường dẫn hiện hành phía trên. Tệp HTML cần tải cùng thư mục ảnh và giữ cấu trúc tương đối để xem offline.

## Giới hạn hiện tại

- Chưa nghiệm thu LAN nhiều máy, firewall/broadcast thực, máy chiếu và reboot/mất điện.
- Word V3 đã kiểm tra cấu trúc và ảnh nhúng; chưa kiểm tra từng trang bằng Word/LibreOffice. PowerPoint V3 đã render và kiểm tra bố cục, chưa chạy trình chiếu desktop Office.
- UDP discovery không xác thực; dùng TLS để xác minh kết nối dữ liệu khi cần.
- Số liệu nguồn phản ánh yêu cầu gần nhất, không phải heartbeat hay bảo đảm nguồn đang online.
- Tốc độ UI là trung bình phiên; thống kê/chunk chưa có transaction/fsync chung nên crash có thể mất phần đuôi lịch sử. historyCoverage đánh dấu giới hạn dữ liệu cũ.
- Chưa có phân quyền từng tệp, CA/thu hồi chứng thư, NAT traversal hay tracker Internet.

## Hướng phát triển

Kiểm thử LAN ba máy, thu lưu lượng trên mạng được phép rồi đo nhiều kích thước tệp, đánh giá lịch tải và nghẽn cổ chai. Các hướng tiếp theo gồm quản lý quota, giới hạn upload, heartbeat nguồn, lưu nguồn gốc khối bền vững và quản lý chứng thư. Không xem các hướng này là chức năng đã hoàn thành.

## Chuẩn bị bảo vệ giữa kỳ

Đọc [15 bài học mã nguồn](docs/HOC_SOURCE_CODE_TU_DAU.md), [mô phỏng truyền tệp 10 MiB](docs/MO_PHONG_TRUYEN_TEP_10_MIB.md) và [kiểm chứng tốc độ, thuật toán](docs/KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md) kèm [số liệu đo trên một máy](docs/MINH_CHUNG_THUAT_TOAN_VA_TOC_DO.json).

Khi tập nhóm, dùng [lời thoại 22 slide](docs/LOI_THUYET_TRINH_CHI_TIET_22_SLIDE.md), [phân vai bốn người](docs/PHAN_CHIA_THUYET_TRINH_4_THANH_VIEN.md) và [checklist tập demo](docs/CHECKLIST_THUC_HANH_TRUOC_BAO_CAO.md). Đây là tài liệu tập nói, không xác nhận lịch chính thức hoặc lịch sử đóng góp.
