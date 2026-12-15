# Thiết kế hệ thống

Cập nhật 13/12/2026: có UDP discovery, chia sẻ khối tải dở, auto-seed và dọn chunk. [Đặc tả bổ sung](BO_SUNG_MANG_PHAN_TAN.md) mô tả giao thức, endpoint và giới hạn. POM và cấu hình IDE được giữ nguyên.

## Kiến trúc

Mỗi máy chạy một node có HTTP server và bộ nhận tệp. Không có tracker trung tâm. Người dùng tìm node qua UDP IPv4 hoặc nhập URL thủ công; máy nhận hỏi danh mục và gộp tệp theo SHA-256 nội dung. Các khối đã xác minh và tệp hoàn tất tự được phục vụ cho node khác.

```mermaid
flowchart LR
    UI[Trình duyệt localhost] -->|API quản trị + token| R[Node nhận Java]
    A[Node nguồn A] -->|Manifest và khối 0,2,4| R
    B[Node nguồn B] -->|Manifest và khối 1,3,5| R
    R --> C[transfers / các khối đã xác minh]
    C --> V[Ghép và SHA-256 toàn tệp]
    V --> D[downloads / tệp hoàn tất]
```

“Phân tán” ở bản này thể hiện ở các nguồn dữ liệu ngang hàng trên nhiều máy và lập lịch tải tại máy nhận. Đã có trao đổi khối tải dở và nhận từ các nguồn chỉ giữ các phần bổ sung. Đây chưa phải BitTorrent đầy đủ, đã có ưu tiên khối hiếm, chưa có DHT.

## Luồng truyền

```mermaid
sequenceDiagram
    participant U as UI localhost
    participant R as Node nhận
    participant A as Nguồn A
    participant B as Nguồn B
    U->>R: Lưu địa chỉ và tìm tệp
    R->>A: GET /peer/index và /peer/manifest?id
    R->>B: GET /peer/index và /peer/manifest?id
    R-->>U: Danh mục gộp theo SHA-256
    U->>R: POST /api/download
    par 4 khối mỗi đợt
        R->>A: GET /peer/chunk?id&index=0
        A-->>R: byte của khối 0
    and
        R->>B: GET /peer/chunk?id&index=1
        B-->>R: byte của khối 1
    end
    R->>R: Kiểm tra độ dài + SHA-256, ghi chunk nguyên tử
    Note over A,R: Nếu A lỗi, thử B cho khối còn thiếu
    R->>R: Ghép đúng thứ tự, SHA-256 toàn tệp
    R-->>U: COMPLETED và đường dẫn tệp
```

## Manifest và dữ liệu trên đĩa

Khối mặc định **1,048,576 byte** (1 MiB). `N = ceil(size / chunkSize)`, tệp rỗng có N=0. Offset khối i bằng `i × chunkSize`, độ dài khối cuối là `min(chunkSize, size − offset)`. ID tệp là SHA-256 của toàn bộ byte, độc lập với tên tệp. Các nguồn phải có nội dung giống nhau mới cùng ID.

Manifest dùng văn bản UTF-8, theo thứ tự:

```text
LANFILE/1
<SHA-256 toàn tệp, 64 ký tự hex thường>
<tên tệp UTF-8 mã hóa Base64>
<kích thước thập phân>
1048576
<SHA-256 khối 0>
<SHA-256 khối 1>
...
```

`transfers/<id>/manifest.txt` lưu metadata. `peers.txt` lưu nguồn. `0.chunk`, `1.chunk`… lưu byte đã xác minh. Chỉ số khối và ID được kiểm tra trước khi dùng, không lấy đường dẫn tệp tùy ý từ peer. File tạm được ghi cùng filesystem, sau đó đổi tên nguyên tử khi filesystem hỗ trợ. Nếu filesystem không hỗ trợ ATOMIC_MOVE, dùng rename thường và luôn xác minh lại khi resume. Đây không phải cam kết chống mất điện ở cấp phần cứng/fsync.

Sau khi ghép ra `assembled.tmp`, kiểm tra độ dài và hash toàn tệp rồi chuyển sang `downloads/<id-prefix>-<name>`. Khối được giữ để dễ kiểm tra giữa kỳ. Cần đủ dung lượng cho khối và bản ghép.

## Lập lịch và phục hồi

Mỗi phiên tạo tối đa 4 yêu cầu chunk đồng thời theo từng đợt. Mặc định đọc bitmap availability, ưu tiên khối có ít nguồn cung cấp, luân phiên trong các nguồn đang có khối; nguồn chưa hỗ trợ snapshot được thử sau các nguồn đã biết. Làm mới định kỳ sau đợt tải, đổi thuật toán/danh sách nguồn từ đợt kế tiếp. Có chế độ theo thứ tự/luân phiên như bản cũ. Chưa chọn nguồn theo tốc độ; xem TOI_UU_VA_MINH_CHUNG.md về thuật toán và giới hạn băng thông tổng.

Khối hợp lệ được ghi trước khi đánh dấu hoàn thành. Nếu một đợt không lấy được khối nào, dừng quét phần còn lại để tránh hỏi vô ích cả tệp. Khi không có tiến độ, trạng thái chuyển WAITING và chờ 2 giây trước vòng tiếp theo. Thời gian phục hồi còn phụ thuộc timeout kết nối/đọc và số nguồn, không đảm bảo đúng 2 giây từ lúc nguồn trở lại.

```mermaid
stateDiagram-v2
    [*] --> PAUSED: khôi phục từ đĩa
    PAUSED --> DOWNLOADING: tiếp tục
    DOWNLOADING --> WAITING: không nguồn nào trả khối đúng
    WAITING --> DOWNLOADING: nguồn trả lại dữ liệu
    DOWNLOADING --> PAUSED: tạm dừng
    WAITING --> PAUSED: tạm dừng
    DOWNLOADING --> VERIFYING: đủ khối
    VERIFYING --> COMPLETED: hash toàn tệp đúng
    DOWNLOADING --> ERROR: lỗi ghi đĩa
    VERIFYING --> ERROR: ghép/hash lỗi
    ERROR --> DOWNLOADING: tiếp tục và kiểm tra lại
    DOWNLOADING --> CANCELLING: hủy
    WAITING --> CANCELLING: hủy
    CANCELLING --> CANCELLED: worker đã dừng
    PAUSED --> CANCELLED: hủy
    CANCELLED --> [*]: xóa phiên, dọn khối tạm
```

Tạm dừng đợi các yêu cầu trong đợt đang chạy kết thúc. Khi node đóng đột ngột, chỉ các chunk đã ghi thành công được giữ. Khi mở lại, đọc manifest và hash lại từng chunk; khối hỏng bị loại, phiên chờ người dùng nhấn Tiếp tục. Không tải lại khối đã xác minh đúng.

## Giao thức và endpoint

Demo dùng **HTTP/1.1 trên TCP/IP**, không phải socket tự thiết kế framing riêng. TCP cung cấp luồng byte có thứ tự trong một kết nối; HTTP đóng khung request/response, còn trạng thái chunk trên đĩa giúp phục hồi qua nhiều kết nối và lần chạy.

| Endpoint | Phương thức | Dữ liệu và mục đích |
|---|---|---|
| `/peer/index` | GET | Các ID, mỗi dòng một ID |
| `/peer/catalog` | GET | Danh mục JSON, không lộ đường dẫn nguồn |
| `/peer/manifest?id=<sha256>` | GET | Manifest văn bản UTF-8 |
| `/peer/chunk?id=<sha256>&index=<i>` | GET | Byte nhị phân của một khối |
| `/peer/availability?id=<sha256>` | GET | Chỉ số các khối node có thể phục vụ |
| `/api/status` | GET | Tiến độ, nguồn đã dùng, nhật ký, tệp chia sẻ |
| `/api/peers` | POST | Form `peers`: địa chỉ nguồn mỗi dòng |
| `/api/share` | POST | Form `path`: đường dẫn tuyệt đối tại máy quản trị |
| `/api/discover` | POST | Hỏi danh mục các nguồn đã lưu |
| `/api/discover-peers` | POST | Form `ports`, tìm node qua UDP IPv4, không tự lưu nguồn |
| `/api/cleanup` | POST | Form `id`, xác minh tệp hoàn tất rồi dọn chunk, giữ tệp và metadata |
| `/api/download` | POST | Form `id`: tạo/tiếp tục phiên |
| `/api/sharing` | POST | Form id/enabled, ngừng/bật chia sẻ tệp gốc và auto-seed, không xóa dữ liệu |
| `/api/settings` | POST | Form downloadLimitKiB/scheduler, lưu lựa chọn tải của node |
| `/api/report` | GET | Xuất trạng thái/môi trường/thống kê, cần token quản trị |
| `/api/cancel` | POST | Form `id`, hủy bền vững, ngừng chia sẻ; chờ worker kết thúc |
| `/api/remove` | POST | Form `id`, chỉ xóa phiên đã dừng, giữ tệp hoàn tất |
| `/api/pause`, `/api/resume` | POST | Form `id`: điều khiển phiên |

`/api/*` yêu cầu loopback, Host localhost/127.0.0.1/[::1] đúng cổng, header `X-Lan-Token` từ trang UI. Form mã hóa `application/x-www-form-urlencoded`, phản hồi quản trị là JSON. Mã 200 thành công, 400 dữ liệu sai, 403 chặn quản trị, 404 không có tệp, 405 sai phương thức, 409 khối nguồn đã đổi, 413 yêu cầu quá lớn, 500 lỗi xử lý/I/O. Timeout: connect 2 giây, read 6 giây. Client không tự theo HTTP redirect.

## HTTP và HTTPS

HTTP trao đổi yêu cầu và phản hồi. Với HTTP/1.1 dùng ở đây, TCP nằm dưới HTTP. **HTTPS là HTTP được bảo vệ bằng TLS**: bên nhận xác minh chứng thư/tên máy chủ, quá trình bắt tay thống nhất tham số và khóa phiên, sau đó TLS mã hóa và bảo vệ tính toàn vẹn dữ liệu. Chi tiết bắt tay phụ thuộc phiên bản TLS.

Đã triển khai chế độ HTTPS với `HttpsServer` + `SSLContext` riêng từng node, PKCS12 có SAN khớp hostname/IP, truststore ở client và mTLS tùy chọn. Giữ kiểm tra trust/hostname mặc định. Node HTTPS chỉ nhận nguồn HTTPS, không hạ xuống HTTP. UDP thông báo thêm scheme https, nhưng bản thân UDP không xác thực. Xem TRIEN_KHAI_TIEP.md.

SHA-256 trong manifest phát hiện dữ liệu sai so với metadata. Nếu kẻ tấn công thay cả manifest và dữ liệu qua HTTP, hash không chứng minh nguồn đáng tin. Token quản trị loopback không thay thế TLS/xác thực peer.

Tài liệu tham khảo đã đối chiếu: [MDN – Overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview), [MDN – Transport Layer Security](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Transport_Layer_Security). Mô tả endpoint, thuật toán và tham số còn lại dựa trực tiếp trên mã project.

## Phác thảo UI và AI hỗ trợ

Giao diện chia hai vùng: bên trái cấu hình nguồn và công bố tệp, bên phải danh mục và tiến độ. Luồng thao tác là lưu nguồn, tìm tệp, bắt đầu tải, xem số khối/từng nguồn, tạm dừng/tiếp tục. Nhật ký cho thấy lỗi và nguồn thay thế.

Theo đối chiếu phần đầu ghi âm, AI có thể hỗ trợ phác giao diện khi chưa có sản phẩm hoàn chỉnh. AI hỗ trợ quá trình phát triển và không nằm trong luồng truyền tệp. Không suy ra yêu cầu đổi kiến trúc hoặc ngày báo cáo từ đoạn âm thanh chưa rõ.

## Giới hạn và phát triển tiếp

Đã có UDP IPv4 discovery, chia sẻ chunk tải dở và dọn chunk theo yêu cầu sau khi xác minh tệp hoàn tất. Có TLS/mTLS tùy cấu hình và hủy/xóa phiên trên UI. Đã có giới hạn băng thông download tổng và lịch sử thống kê; chưa có benchmark LAN thực. Tốc độ đa nguồn phụ thuộc ổ đĩa, CPU hash và đường truyền chung; không cam kết nhanh gấp đôi. Mốc tiếp theo ưu tiên đo đạc LAN thật và kiểm soát tài nguyên.


## Benchmark và quản lý chia sẻ

Benchmark.java chạy A/B/A+B lặp lại với thư mục và node nhận riêng từng lượt, đo thời gian đến COMPLETED/checkpoint, hash lại độc lập và ghi JSON/CSV. Chỉ tính median so sánh khi có đóng góp thực từ đúng các nguồn; không suy số máy vật lý từ URL. benchmark-lan.ps1 là lệnh tiện dùng cho nhóm.

SharingPreferences.java lưu lựa chọn theo ID và đường dẫn tệp gốc trong sharing.properties. Danh mục và endpoint peer loại tệp đã tắt, kể cả khi có job auto-seed cùng ID. Nội dung ở đường dẫn bị tắt thay đổi không tự làm bật chia sẻ sau khởi động. Công bố lại cùng đường dẫn thay metadata cũ, giữ nguyên tệp. Xem DO_LAN_VA_QUAN_LY_CHIA_SE.md.

## Quan sát mạng bổ sung ngày 15/12/2026

/api/status có network chứa bind/IPv4/events. Mỗi job có chunkBins tối đa 256, sourceDetails, retryRequests và failoverAttempts. Dữ liệu mới theo tiến trình, không phải packet TCP. SourceDetails là kết quả yêu cầu gần nhất, chưa có heartbeat. Xem KIEN_THUC_LAP_TRINH_MANG.md và báo cáo V3.
