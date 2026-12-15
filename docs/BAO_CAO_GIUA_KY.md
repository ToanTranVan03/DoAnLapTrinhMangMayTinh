# Báo cáo giữa kỳ — Nhóm 1

**Đối chiếu ghi âm 15/12/2026:** phần đầu cho phép dùng AI hỗ trợ phần giao diện và nhấn mạnh giải thích giao thức/cơ chế/vị trí ứng dụng trong đề tài. Xem [bảng đối chiếu có mốc thời gian](DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md). Các ghi chú cũ về ý nghĩa “phát thảo AI” cần đọc cùng cập nhật này.

**Bổ sung minh chứng thực nghiệm:** đã có benchmark A/B/A+B nhiều lượt, hash độc lập và ngừng/bật chia sẻ. Dùng [DO_LAN_VA_QUAN_LY_CHIA_SE.md](DO_LAN_VA_QUAN_LY_CHIA_SE.md) để chuẩn bị thử LAN thật; kết quả kiểm thử mã hiện gồm 262 assertion. Slide V2 chưa phản ánh các phần mới này.

**Cập nhật tối ưu:** đã có chọn khối hiếm, giới hạn băng thông tổng, lưu thống kê và xuất minh chứng. Tổng 203 assertion đạt; xem [TOI_UU_VA_MINH_CHUNG.md](TOI_UU_VA_MINH_CHUNG.md) để demo và chuẩn bị phần trình bày mới.

**Triển khai tiếp trên máy hiện tại:** đã có HTTPS/TLS, mTLS tùy chọn và hủy/xóa phiên; 137 assertion đạt. Hướng dẫn và phạm vi xác nhận trong [TRIEN_KHAI_TIEP.md](TRIEN_KHAI_TIEP.md). PPTX/HTML V2 chưa cập nhật phần mới này.

**Cập nhật 13/12/2026:** đã bổ sung UDP discovery, chia sẻ khối đang tải, tự trở thành nguồn khi hoàn tất, dọn chunk có kiểm tra và sửa giới hạn phiên khi resume. Xem [chi tiết mã bổ sung](BO_SUNG_MANG_PHAN_TAN.md). Slide V2 trong `docs/slides/` phản ánh các chức năng này; bộ slide ban đầu được giữ làm phiên bản trước.

## 1. Đề tài, thành viên và mục tiêu

**Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.**

Đề tài và thành viên được đọc từ `C:\Users\ADMIN\Downloads\detaidoanlaptrinhmang.xlsx`, `Trang tính1!B2:C5`. Nhóm gồm **Trần Văn Toàn, Dương Gia Huy, Nguyễn Chí Tú, Nguyễn Dương Trường Vũ**. Cột D1 yêu cầu chuẩn bị slide giữa kỳ; các đầu mục được đối chiếu tại cuối báo cáo.

Hệ thống cho phép máy nhận lấy các khối của cùng một tệp từ nhiều máy trong LAN. Khi nguồn ngắt kết nối, máy nhận giữ các khối hợp lệ và tìm nguồn khác. Khi toàn bộ nguồn mất, phiên tải chờ nguồn trở lại. Khi mở lại ứng dụng, máy nhận kiểm tra dữ liệu đã lưu rồi tải tiếp phần thiếu.

## 2. Lý do chọn đề tài

Truyền một nguồn phụ thuộc vào kết nối của máy gửi. Một ứng dụng chỉ truyền một luồng liên tục có thể phải gửi lại từ đầu sau khi bị ngắt. Trong LAN, cùng một tệp có thể có nhiều bản sao trên các máy khác nhau. Nhóm khai thác các bản sao này để chia việc cung cấp dữ liệu và giảm phụ thuộc vào một nguồn.

Đề tài áp dụng kiến thức giao thức mạng, HTTP/TCP, xử lý đồng thời, định danh nội dung và lưu trạng thái. Mục tiêu giữa kỳ là giải thích được thiết kế và có bản demo kiểm chứng cơ chế. Tốc độ tăng bao nhiêu là vấn đề cần đo, không phải kết quả mặc định của việc thêm nguồn.

## 3. Chức năng và công nghệ đã có

| Thành phần | Triển khai hiện tại |
|---|---|
| Node nguồn | Công bố tệp, sinh manifest, trả danh mục và chunk qua HTTP |
| Node nhận | Hỏi các nguồn đã cấu hình, gộp tệp theo SHA-256 và tải các khối còn thiếu |
| Đa nguồn | Tối đa 4 khối song song mỗi phiên, chọn nguồn theo vòng tròn |
| Xác minh | Độ dài + SHA-256 mỗi khối, sau cùng SHA-256 toàn tệp |
| Phục hồi | Lưu chunk đúng trên đĩa, thử nguồn khác, chờ nguồn trở lại, phục hồi qua lần chạy |
| Điều khiển | UI web localhost, tiến độ, nguồn đã dùng, log, tạm dừng và tiếp tục |
| Nền tảng | Java 21+, HttpServer, HTTP client JDK, virtual threads, HTML/CSS/JavaScript |
| Lưu trữ | Tệp manifest, danh sách nguồn và các chunk; không cần database |
| IDE | Một project Maven dùng chung trong NetBeans và VS Code |

Mỗi node vừa có server vừa có bộ nhận. Không có tracker trung tâm. Nguồn có thể giữ toàn tệp hoặc chỉ các khối đã xác minh. Máy nhận tự chia sẻ các phần hợp lệ cho node khác. Có UDP IPv4 discovery và nhập URL thủ công.

## 4. Kiến trúc, phác thảo giao diện và AI

```mermaid
flowchart LR
    A[Nguồn A: cùng tệp X] -->|HTTP: khối 0, 2, 4| R[Node nhận]
    B[Nguồn B: cùng tệp X] -->|HTTP: khối 1, 3, 5| R
    U[UI tại localhost] -->|Token điều khiển| R
    R --> C[Hash từng khối và lưu trên đĩa]
    C --> M[Ghép theo chỉ số]
    M --> H[Hash toàn tệp]
    H --> F[Tệp hoàn tất]
```

UI đã triển khai gồm vùng cấu hình nguồn/công bố tệp bên trái, danh mục/tải/tiến độ và nhật ký bên phải. Slide 7 có phác thảo UI; slide 6 có kiến trúc. Xem thiết kế chi tiết và sơ đồ trạng thái trong `THIET_KE.md`.

Excel ghi nguyên văn **“phát thảo AI”**. Ý định cụ thể của cụm này chưa được xác nhận. Nhóm đã chuẩn bị cả phác thảo giao diện/kiến trúc và phần AI hỗ trợ phát triển. AI hỗ trợ bản nháp thiết kế, mã, slide và ca kiểm thử. Khi chạy, ứng dụng truyền tệp trong LAN không gọi mô hình AI hoặc gửi tệp ra dịch vụ AI. Nhóm cần đọc hiểu và xác nhận mã, kết quả đo, phân công trước khi báo cáo.

## 5. Giao thức, kỹ thuật và luồng dữ liệu

### Chia khối

Khối có kích thước 1 MiB = 1.048.576 byte. Tệp kích thước S có `ceil(S / 1048576)` khối. Khối i bắt đầu ở `i × 1048576`. Khối cuối chỉ chứa byte thực còn lại. Tệp rỗng có 0 khối. ID là SHA-256 toàn tệp; tên giống nhau không đủ để gộp nguồn.

### Luồng xử lý một lượt tải

1. Máy nhận gọi `/peer/index` rồi `/peer/manifest?id=...` tại các nguồn.
2. Gộp các bản sao cùng ID và hiển thị số nguồn cho người dùng.
3. Người dùng chọn tải; bộ lập lịch chọn tối đa 4 khối còn thiếu.
4. Mỗi worker gọi `/peer/chunk`, kiểm tra độ dài và SHA-256.
5. Ghi chunk hợp lệ qua file tạm và đổi tên. Khối sai hoặc yêu cầu lỗi thử nguồn khác.
6. Nếu không nguồn nào trả dữ liệu đúng, giữ tiến độ và chờ thử lại.
7. Khi đủ khối, ghép theo chỉ số, kiểm tra hash toàn tệp rồi mới báo COMPLETED.

### Ví dụ request/response

Đây là ví dụ minh họa định dạng; thay `<ID>` bằng SHA-256 thật trong UI:

```http
GET /peer/chunk?id=<ID>&index=0 HTTP/1.1
Host: 192.168.1.10:8080

HTTP/1.1 200 OK
Content-Type: application/octet-stream
Content-Length: 1048576
X-Chunk-SHA256: <SHA-256-khoi-0>

<1048576 byte nhi phan>
```

GET yêu cầu byte của khối, HTTP response trả metadata và body. Nếu không chia sẻ tệp, trả 404. Nếu chỉ số sai, trả 400. Nếu chunk nguồn không còn khớp hash lúc công bố, trả 409; lỗi đọc như tệp bị cắt ngắn có thể trả 500. Máy nhận chỉ chấp nhận HTTP 200 có đúng độ dài/hash.

Demo dùng HTTP/1.1 trên TCP/IP. TCP đảm bảo thứ tự byte trong một kết nối, còn HTTP tổ chức thông điệp request/response. Checkpoint chunk trên đĩa giúp phục hồi giữa nhiều kết nối/lần chạy. Tham khảo: [MDN — HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview).

### Phục hồi

Mất một nguồn: thử nguồn kế tiếp cho khối đó. Mất tất cả: WAITING, sau 2 giây bắt đầu vòng thử tiếp theo. Thời gian phát hiện nguồn lỗi còn phụ thuộc timeout 2 giây kết nối, 6 giây đọc và số nguồn. Khi nguồn trở lại, phiên đang chạy tự tiếp tục. Sau khi khởi động lại máy nhận, hash lại các chunk, bỏ chunk hỏng và chờ người dùng nhấn Tiếp tục.

## 6. HTTPS: cơ chế cần trình bày

HTTPS là HTTP được bảo vệ bằng TLS. Nội dung giữa kỳ cần giải thích bắt tay, chứng thư, xác thực máy chủ và dữ liệu được bảo vệ thế nào. TLS 1.3 có thể minh họa một lần bắt tay đầy đủ, không dùng PSK, như sau:

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello và key share
    S->>C: ServerHello và key share
    Note over C,S: Suy ra khóa bắt tay
    S->>C: EncryptedExtensions, Certificate, CertificateVerify, Finished
    C->>C: Kiểm tra chuỗi chứng thư, hostname và bằng chứng khóa
    C->>S: Finished
    C->>S: HTTP request được TLS bảo vệ
    S->>C: HTTP response được TLS bảo vệ
```

Sơ đồ giản lược bỏ các nhánh xác thực client/tái sử dụng phiên. Nguồn: [RFC 8446, mục 2 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html#section-2).

**Trạng thái thực tế:** mặc định dùng HTTP, đã có chế độ HTTPS/TLS với chứng thư PKCS12/truststore và mTLS tùy chọn. Kiểm thử đã xác nhận truyền tệp HTTPS đúng hash, từ chối chứng thư không tin cậy/sai hostname và từ chối client thiếu/sai chứng thư khi bật mTLS. Xem TRIEN_KHAI_TIEP.md để chạy; SHA-256 vẫn không thay thế xác thực TLS.

## 7. Phân công, timeline và cách trình bày

`KE_HOACH_NHOM.md` có phân công đề xuất cho đúng bốn thành viên và timeline tương đối 6 tuần. Tuần 4 được đề xuất làm mốc giữa kỳ, chưa phải lịch chính thức. Excel không cung cấp ngày báo cáo, vai trò đã thống nhất hoặc lịch sử đóng góp, nên các thông tin này chưa thể xác nhận thay nhóm.

Thứ tự trình bày đề xuất: vấn đề và mục tiêu; thành viên/kế hoạch; kiến trúc và UI; chunk/giao thức/luồng; phục hồi và demo; HTTPS; kiểm thử/giới hạn; hỏi đáp. Slide 1–18 đã theo tiến trình này. Kịch bản 10–12 phút và câu hỏi có trong `KICH_BAN_DEMO.md`.

Sheet 2 ghi nội dung 50%, trình bày/trả lời 30%, làm việc nhóm 20%. Mỗi người nên giải thích được phần mình phụ trách và cơ chế tổng thể, sử dụng minh chứng log/hash thay cho các nhận xét chung.

## 8. Demo và minh chứng đã chuẩn bị

### Demo trực tiếp bằng một lệnh

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File demo.ps1
```

Script tạo tệp mẫu 64 MiB, hai bản sao trên nguồn A/B, chạy 3 JVM riêng ở 8081/8082/8083, cấu hình nguồn cho máy nhận. Mở URL node R hiển thị trong terminal, tìm tệp và bắt đầu tải. Terminal cho phép **A/B** tắt hoặc mở lại từng nguồn, **R** tắt/mở lại máy nhận, **Q** dừng cả demo. Cùng session dùng lại đúng thư mục dữ liệu để phục hồi. File và log giữ trong `demo-data/<session>/`.

Sau khi mở lại R, **tải lại trang trình duyệt (F5)** để nhận token mới, rồi nhấn **Tiếp tục** nếu phiên còn dở. Token điều khiển thay đổi theo lần khởi động.

Có thể tăng kích thước để nhìn rõ tiến độ: `demo.ps1 -SizeMiB 256`. Nếu dùng 3 cổng khác: `-FirstPort 8091`. Script demo bind loopback trên cùng máy. Chạy nhiều máy LAN theo README với IP thật.

### Kiểm tra và sinh bảng đo

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File midterm-check.ps1
```

Lệnh chạy 203 kiểm tra phục hồi hiện có, sau đó đo một nguồn và hai nguồn với cùng nội dung. Báo cáo sinh tại `MINH_CHUNG_THUC_NGHIEM.md`, CSV đi kèm, trạng thái gốc trong `target/midterm-evidence-*/`. Đây là đo **loopback cùng máy**, mỗi trường hợp một lần, không coi là tốc độ LAN thật hay kết luận đa nguồn luôn nhanh hơn.

Kiểm tra riêng script demo không cần thao tác UI:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File demo.ps1 -SmokeTest -SizeMiB 4
```

Lệnh xác nhận 3 tiến trình JVM, cả hai nguồn cung cấp khối và hash đầu/cuối khớp, sau đó dừng các tiến trình do chính script tạo.

## 9. Đối chiếu mức hoàn thành giữa kỳ

| Yêu cầu D1 | Đầu ra | Trạng thái |
|---|---|---|
| Tên, lý do, thành viên | Slide 1/2/4, mục 1/2 báo cáo | Đã có theo Excel |
| Phân công | Slide 4, KE_HOACH_NHOM.md | Có bản đề xuất; cần nhóm xác nhận đóng góp thật |
| Timeline | Slide 5, kế hoạch 6 tuần | Có lịch tương đối; chưa có ngày báo cáo chính thức |
| “phát thảo AI” | Slide 6/7/17, kiến trúc/UI/vai trò AI | Đã chuẩn bị cả hai cách hiểu; thuật ngữ gốc còn mơ hồ |
| Chức năng/công nghệ/kỹ thuật | Slide 8/9/10/13, mã Java | Đã triển khai và kiểm tra |
| Giao thức/web protocol | Slide 11/12, ví dụ HTTP và luồng | Đã có |
| HTTPS, cơ chế hoạt động | Slide 14, mục 6 báo cáo | Đã giải thích và triển khai TLS/mTLS tùy chọn; PPTX V2 cần bổ sung |
| Luồng dữ liệu | Slide 6/12, THIET_KE.md | Đã có quy trình và sơ đồ |
| Hỗ trợ trình bày | Slide 15/16/18, demo.ps1, kịch bản/hỏi đáp | Đã chuẩn bị công cụ và tài liệu |

**Việc còn cần xác nhận ngoài môi trường hiện tại:** chạy trên ít nhất 3 máy LAN thật, thao tác UI trực tiếp, mở slide bằng PowerPoint desktop, ngày trình bày và phân công chính thức. Không đánh dấu các việc đó hoàn thành bằng kết quả loopback hoặc dữ liệu giả. UDP discovery, chia sẻ chunk tải dở và dọn khối tạm theo yêu cầu đã được bổ sung. TLS/mTLS và hủy/xóa phiên đã được triển khai và kiểm thử trên cùng máy; cần bổ sung vào phần trình bày mới.
