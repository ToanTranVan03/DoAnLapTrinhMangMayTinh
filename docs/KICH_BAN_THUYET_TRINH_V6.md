# LAN Transfer · Kịch bản 26 slide

[Phân công](PHAN_CONG_NHOM.md) · [Gantt](TIMELINE_NHOM.md) · [Kịch bản](KICH_BAN_THUYET_TRINH_V6.md) · [Trình chiếu](slides/BAO_CAO_GIUA_KY_V6.pptx)

## Nhịp trình bày

| Người trình bày | Slide V6 | Thời gian |
|---|---|---|
| [Trần Văn Toàn](thanh-vien/01_TRAN_VAN_TOAN.md) | 1–7 và 25–26 | 3 phút |
| [Dương Gia Huy](thanh-vien/02_DUONG_GIA_HUY.md) | 8–12 | 3 phút |
| [Nguyễn Chí Tú](thanh-vien/03_NGUYEN_CHI_TU.md) | 13–19 | 3 phút |
| [Nguyễn Dương Trường Vũ](thanh-vien/04_NGUYEN_DUONG_TRUONG_VU.md) | 20–24 | 3 phút |

Dự kiến 12 phút gồm cả thời gian chỉ ảnh và chuyển lời. Toàn mở đầu 2 phút 15 giây và kết thúc trong 45 giây. Slide 3 bổ sung Gantt nên từ slide 3 của V5 trở đi, số thứ tự tăng một. Tạm dừng đồng hồ ở slide 25 cho [demo](DEMO_NETBEANS_V4.md). Nếu không chạy trực tiếp, nêu rõ đang dùng ảnh lưu trên loopback.

### Slide 1 · LAN Transfer

**Trần Văn Toàn • 15 giây**

Khi máy đang gửi tệp tắt giữa chừng, máy nhận có cần tải lại từ đầu không? Nhóm em kiểm tra bằng hai nguồn A, B và máy nhận R trên cùng laptop.

**Điểm nhấn** — Nhóm 1   •   Báo cáo giữa kỳ   •   15/12/2026

### Slide 2 · Phân công của Nhóm 1

**Trần Văn Toàn • 25 giây**

Em là Trần Văn Toàn, trưởng nhóm, phụ trách kiến trúc, HTTP, tích hợp và demo. Huy phụ trách tìm nguồn và mô tả tệp. Tú phụ trách tải đa nguồn và kiểm tra dữ liệu. Vũ phụ trách phục hồi và bảo mật. Mỗi người nhận 25% trách nhiệm theo kế hoạch.

**Điểm nhấn** — Tỷ lệ này không đo số commit hoặc tiến độ thực tế.

### Slide 3 · Kế hoạch sáu tuần

**Trần Văn Toàn • 20 giây**

Tuần đầu, cả nhóm thống nhất yêu cầu. Từ tuần hai đến tuần bốn, nhóm lần lượt kết nối các node, tải từng khối rồi thử phục hồi và bảo mật. Hai tuần cuối dành cho kiểm thử tích hợp và tập bảo vệ.

**Điểm nhấn** — Mỗi ô màu chỉ tuần dự kiến thực hiện.

### Slide 4 · Vì sao cần nhiều nguồn?

**Trần Văn Toàn • 15 giây**

Nếu chỉ biết tên tệp và số byte đã nhận, em chưa biết khối nào đáng tin. Vì vậy R quản lý từng khối. B có thể trả đúng phần đang thiếu mà không cần biết lịch sử của A.

**Điểm nhấn** — Kiểm tra bằng số khối mỗi nguồn, phần tải lại và SHA-256 cuối.

### Slide 5 · Giao diện web điều khiển máy nhận

**Trần Văn Toàn • 18 giây**

Ý tưởng phác thảo là để người dùng thấy nguồn nào đang cấp dữ liệu, tiến độ và sự cố ở một nơi. HTML, CSS và JavaScript hiển thị dữ liệu thật. Luồng truyền không gọi dịch vụ AI.

**Điểm nhấn** — AI hỗ trợ phác thảo giao diện. Ảnh bên là ứng dụng đã chạy.

### Slide 6 · Một chương trình, ba vai trò trong demo

**Trần Văn Toàn • 22 giây**

Main tạo LanNode theo cổng và kho dữ liệu riêng. Trình duyệt gửi lệnh cho R. Chính Java ở R mở kết nối tới nguồn. R cũng có thể chia sẻ lại khối đã kiểm tra khi được phép.

**Điểm nhấn** — Java 21 • HttpServer • HttpURLConnection • DatagramSocket • JSSE

### Slide 7 · Ba phép thử trả lời ba câu hỏi

**Trần Văn Toàn • 20 giây**

Em sẽ nói rõ tệp đang dùng khi đổi bản thu. UDP tìm nguồn cũng có bản thu riêng. Khi chuyển từ HTTP thường sang bài TLS, cả cổng lẫn kích thước tệp đều thay đổi. Em mời Huy chỉ ra cách R tìm được A và B trên mạng.

**Điểm nhấn** — Tất cả trên loopback. Chưa đo hiệu năng LAN vật lý.

### Slide 8 · UDP tìm được hai nguồn

**Dương Gia Huy • 36 giây**

Ở đây 127.0.0.1 giống nhau nên em nhìn cổng. PeerDiscovery.find ghép câu trả lời theo nonce và loại trùng. Một phản hồi chỉ cho biết có dịch vụ trả lời tại lúc hỏi. Em chỉ yêu cầu ở ảnh trên và phản hồi ở ảnh dưới. Hai yêu cầu có thể tạo bốn phản hồi, nhưng sau khi gộp chỉ còn hai node. Nonce giúp ghép đúng lượt hỏi, không xác thực danh tính.

**Điểm nhấn** — B01   •   Hai yêu cầu, bốn phản hồi, hai định danh khác nhau.

[Mở ảnh 01a](images/wireshark-v5/01a.png) · [Mở ảnh 01](images/wireshark-v5/01.png)

### Slide 9 · TCP bắt tay trước khi gửi GET

**Dương Gia Huy • 36 giây**

Ở frame 2, A xác nhận SYN bằng Ack tương đối bằng 1. Sau ACK cuối mới xuất hiện GET. Wire.Client dùng thư viện HTTP, hệ điều hành thực hiện bắt tay TCP. Em lần theo cùng một luồng từ cổng tạm 58744 tới 19481. ACK ở tầng vận chuyển chưa nói rằng R đã kiểm tra hay ghi được khối.

**Điểm nhấn** — B02   •   Luồng 0 từ cổng 58744 tới nguồn A ở cổng 19481.

[Mở ảnh 02](images/wireshark-v5/02.png)

### Slide 10 · Từ danh mục đến manifest

**Dương Gia Huy • 36 giây**

R dùng ID thay vì tên để nhận ra hai bản sao. LanNode.remoteManifest nhận dữ liệu, Manifest.decode kiểm cấu trúc. Phần thân manifest của lượt 12 MiB dài 885 byte. Danh mục chỉ cho em biết nên hỏi ID nào. Manifest cho biết kích thước và hash từng khối. Nếu ID trả về khác ID yêu cầu, R dừng dùng câu trả lời đó.

**Điểm nhấn** — B03–04   •   Phản hồi 200 ở đây chưa phải là tệp hoàn chỉnh.

[Mở ảnh 03](images/wireshark-v5/03.png) · [Mở ảnh 04](images/wireshark-v5/04.png)

### Slide 11 · Nguồn đang có những khối nào?

**Dương Gia Huy • 36 giây**

Availability.decode chuyển Base64 thành FF và 0F. Java BitSet đọc đủ mười hai bit đầu. Khi một máy tắt sau khi trả bitmap, bộ lập lịch vẫn phải thử lại ở nguồn khác. Ví dụ, FF bật tám bit đầu và 0F bật bốn bit tiếp theo. Vậy nguồn báo đang có các chỉ số từ 0 đến 11. Base64 chỉ biểu diễn dãy byte này dưới dạng văn bản.

**Điểm nhấn** — B05   •   Bitmap giúp chọn nguồn. SHA-256 kiểm tra dữ liệu nhận được.

[Mở ảnh 05](images/wireshark-v5/05.png) · [Mở ảnh 05b](images/wireshark-v5/05b.png)

### Slide 12 · Một khối 1 MiB qua 26 đoạn TCP

**Dương Gia Huy • 36 giây**

Số byte của frame, số byte tái lắp và độ dài nội dung HTTP là ba đại lượng khác nhau. R kiểm kích thước dự kiến và hash trước khi công nhận khối. Ở đây em đọc Content-Length bằng 1.048.576 byte trên nội dung đã tái lắp. Nếu nhìn riêng frame 52 byte, ta sẽ đánh giá sai kích thước khối. R đã biết cách đọc một khối. Em mời Tú giải thích cách R lấy nhiều khối từ hai nguồn và phục hồi khi mất nguồn.

**Điểm nhấn** — B06   •   Frame cuối chỉ dài 52 byte. Đọc Content-Length sau khi ghép.

[Mở ảnh 06](images/wireshark-v5/06.png) · [Mở ảnh 06b](images/wireshark-v5/06b.png)

### Slide 13 · Hai nguồn cùng trả dữ liệu

**Nguyễn Chí Tú • 30 giây**

Ảnh chỉ lọc yêu cầu. Em nhìn cột Destination Port để phân biệt 19481 và 19482, rồi ghép phản hồi theo CSV. B bắt đầu và kết thúc trong khi yêu cầu A vẫn còn, nên hai khoảng thời gian giao nhau. Trong lượt ổn định, bảng kiểm tra ghi nhận sáu khối từ A và sáu từ B.

**Điểm nhấn** — B07   •   Đối chiếu chunks.csv xác nhận mỗi nguồn cấp 6 khối hợp lệ.

[Mở ảnh 07](images/wireshark-v5/07.png)

### Slide 14 · Cách R chọn khối và nguồn

**Nguyễn Chí Tú • 30 giây**

Hai chiến lược trả lời hai câu hỏi khác nhau. Khối nào nên ưu tiên và thử máy nào trước? Khi hai nguồn đều có mọi khối, kết quả chia đều chưa nói lên lợi thế của rarest-first. Ví dụ, nếu chỉ A còn khối 2 nhưng cả hai đều có khối 3, rarest-first ưu tiên khối 2.

**Điểm nhấn** — ChunkPlanner.order chọn thứ tự khối, candidates xếp các nguồn.

### Slide 15 · A dừng, B trả khối 5

**Nguyễn Chí Tú • 22 giây**

Các dòng đỏ có cổng 19481. Đối chiếu mốc dừng A với yêu cầu sang B và số khối hợp lệ tăng. Trong fetchObserved, R có thể đổi nguồn cho cùng chỉ số.

**Điểm nhấn** — B08   •   Nhật ký ghi dừng A lúc 11:13:05. RST riêng lẻ không đủ kết luận.

[Mở ảnh 08](images/wireshark-v5/08.png)

### Slide 16 · Khi cả hai nguồn cùng ngắt

**Nguyễn Chí Tú • 23 giây**

Em chỉ hai đợt SYN và RST cách nhau khoảng hai giây. Trong timeline.csv, số khối đứng yên. Bộ đếm retry do ứng dụng quản lý, khác việc TCP truyền lại một đoạn.

**Điểm nhấn** — B09   •   WAITING được ghi tại R. Trên mạng chỉ thấy các lần kết nối.

[Mở ảnh 09](images/wireshark-v5/09.png)

### Slide 17 · B trở lại, R nhận thêm khối 8

**Nguyễn Chí Tú • 22 giây**

B khởi động lúc 11 giờ 13 phút 19 giây. Ở phần chi tiết, Request URI cho thấy index bằng 8. Sau khi xác minh, R đạt bảy khối. Bây giờ em mới tạm dừng R để kiểm tra checkpoint.

**Điểm nhấn** — B10   •   R vẫn đang chạy nên tự thử lại khi B sẵn sàng.

[Mở ảnh 10](images/wireshark-v5/10.png) · [Mở ảnh 10b](images/wireshark-v5/10b.png)

### Slide 18 · R chỉ cần tải năm khối còn thiếu

**Nguyễn Chí Tú • 28 giây**

R đọc checkpoint và validateSaved kiểm lại dữ liệu trên đĩa. Ở frame 758, chỉ số 11 có phản hồi 794. Em so tập chỉ số từ bảng yêu cầu với nhật ký thay vì dựa riêng vào ảnh đã lọc.

**Điểm nhấn** — B11   •   R mở lại ở PAUSED. Người dùng nhấn Tiếp tục.

[Mở ảnh 11](images/wireshark-v5/11.png) · [Mở ảnh 11b](images/wireshark-v5/11b.png)

### Slide 19 · Hai lượt 12 MiB cùng khớp SHA-256

**Nguyễn Chí Tú • 25 giây**

Hai lượt cùng khớp hash nguồn. Đó là bằng chứng về nội dung trong phạm vi đối chiếu. Em không xếp hạng hai thuật toán theo thời gian này và không coi SHA-256 là mã hóa. Hash giúp kiểm tra nội dung. Để xem người quan sát đọc được gì trên đường truyền, em xin chuyển lời cho Vũ.

**Điểm nhấn** — Thời gian hoạt động khác nhau do cả tốc độ đặt trước và tình huống lỗi.

### Slide 20 · HTTP để lộ đường dẫn và chỉ số khối

**Nguyễn Dương Trường Vũ • 35 giây**

Bắt đầu bài 4.194.323 byte. Bốn khối đầu đủ một MiB, phần cuối là 19 byte. Bản HTTP đối chứng cho thấy người đọc bản thu có thể nhận ra tài nguyên được yêu cầu. Em chỉ vào index bằng 3 trên cổng 19581. Tám GET gồm một lần hỏi danh mục, hai lần hỏi manifest và năm lần lấy khối. Số yêu cầu vì thế khác số khối.

**Điểm nhấn** — B12   •   8 GET gồm một danh mục, hai manifest và năm khối.

[Mở ảnh 12](images/wireshark-v5/12.png)

### Slide 21 · ServerHello chọn TLS 1.3

**Nguyễn Dương Trường Vũ • 40 giây**

Client đề xuất ở frame 4, máy chủ chọn ở frame 6. Trường tương thích 0x0303 dễ gây nhầm. Sau khi xác minh máy chủ và thiết lập khóa phiên, TLS bảo vệ nội dung HTTP. Để kết luận, em mở supported_versions và đọc 0x0304. Bộ mã được chọn là TLS_AES_256_GCM_SHA384. Cấu hình máy chủ cho phép cả TLS 1.2 nên phải nhìn giá trị đã thương lượng.

**Điểm nhấn** — B13   •   Bộ mã được chọn là TLS_AES_256_GCM_SHA384.

[Mở ảnh 13](images/wireshark-v5/13.png) · [Mở ảnh 13b](images/wireshark-v5/13b.png)

### Slide 22 · HTTPS che nội dung HTTP

**Nguyễn Dương Trường Vũ • 33 giây**

Cùng tệp, lần này em mở luồng 0 trên cổng 19582. Dòng Application Data chưa cho biết có bao nhiêu khối bên trong. Phải đối chiếu trạng thái của R và hash đầu ra. Người quan sát vẫn thấy cổng, độ dài và thời điểm. Bản ghi loại 23 còn có thể mang thông điệp bắt tay được bảo vệ. Vì vậy em không đếm số GET bằng số bản ghi.

**Điểm nhấn** — B14   •   Loại ngoài 23 có thể chứa cả thông điệp bắt tay đã mã hóa.

[Mở ảnh 14](images/wireshark-v5/14.png)

### Slide 23 · Cả hai phép thử mTLS đều có ServerHello

**Nguyễn Dương Trường Vũ • 40 giây**

mTLS yêu cầu máy chủ xác minh thêm chứng thư máy khách. Luồng 0 kết thúc với FIN và RST. Luồng 1 cũng có hai Hello nhưng client nhận HTTP 200. Không suy nguyên nhân hay mã HTTP từ gói đã mã hóa. Ở lần đầu, client thiếu chứng thư. Ở lần sau, client có chứng thư hợp lệ. ServerHello chỉ xác nhận việc chọn tham số trước khi kết thúc xác thực.

**Điểm nhấn** — B15–16   •   Kết quả xác thực được đối chiếu ở client.

[Mở ảnh 15](images/wireshark-v5/15.png) · [Mở ảnh 16](images/wireshark-v5/16.png)

### Slide 24 · Tệp qua mTLS khớp bản gốc

**Nguyễn Dương Trường Vũ • 32 giây**

Hai luồng đầu trong bản thu mTLS dành cho hai phép thử. Luồng 2 mở đầu lượt Java. Số khối và thời gian lấy từ tls15_summary.csv cho toàn job, không gán cho một luồng. Cả ba cách truyền cho cùng hash. Một lần đo trên loopback chưa cho biết chi phí TLS trên LAN. Em mời Toàn điều phối phần demo và tổng kết những gì nhóm đã kiểm chứng.

**Điểm nhấn** — B17   •   HTTP, HTTPS và mTLS cùng SHA-256 trên tệp 4.194.323 byte.

[Mở ảnh 17](images/wireshark-v5/17.png)

### Slide 25 · Demo trên một laptop

**Trần Văn Toàn • 20 giây**

Em chuyển sang demo, chỉ hai số khối đang tăng rồi theo dõi WAITING và PAUSED. Nếu chưa đủ thời gian tải, em dùng bản thu đã lưu và nói rõ đây là hai lượt khác nhau.

**Điểm nhấn** — Round-robin  •  1024 KiB/s  •  Mỗi node có kho riêng.

### Slide 26 · Điều gì còn lại sau khi mất kết nối?

**Trần Văn Toàn • 25 giây**

TCP giữ thứ tự trong từng kết nối. Checkpoint giữ tiến độ giữa nhiều kết nối. Thử nghiệm hiện tại chỉ trên một máy. 342 là số phép khẳng định chứ không phải số kịch bản. Nhóm em xin mời thầy và các bạn đặt câu hỏi.

**Điểm nhấn** — 7 bộ kiểm thử đạt 342 phép khẳng định. Nhóm xin mời câu hỏi.
