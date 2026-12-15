# Dương Gia Huy · Ôn tập bảo vệ

[Slide 8–12](../slides/BAO_CAO_GIUA_KY_V6.pdf) · [Kịch bản chung](../KICH_BAN_THUYET_TRINH_V6.md) · [Trách nhiệm](../PHAN_CONG_NHOM.md)

## 1. Nhiệm vụ

Triển khai UDP Discovery, tìm node và giao tiếp TCP qua HTTP. Xử lý Manifest và Availability, phân tích giao thức bằng Wireshark, hỗ trợ giao diện và báo cáo Word.

Đây là phân công của trưởng nhóm. Mỗi người chịu trách nhiệm 25% khối lượng dự kiến. Tỷ lệ này không phản ánh số commit, mức hoàn thành hay lịch sử đóng góp.

## 2. Từ khái niệm đến cơ chế

Hãy tách ba câu hỏi. UDP giúp tìm địa chỉ đang trả lời. HTTP qua TCP cho biết địa chỉ đó công bố tệp nào. Manifest mô tả nội dung mong đợi, còn Availability mô tả các khối đang có tại một thời điểm. Một bit bật là lời báo của nguồn. Muốn tin dữ liệu, R phải tự kiểm tra byte nhận được.

## 3. Các tệp Java cần học

1. [PeerDiscovery.java](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java)
2. [LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java)
3. [Manifest.java](../../src/main/java/vn/doan/laptrinhmang/Manifest.java)
4. [Availability.java](../../src/main/java/vn/doan/laptrinhmang/Availability.java)
5. [ChunkPlanner.java](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)

## 4. Lớp và phương thức trọng tâm

- **PeerDiscovery** · `listen`, `find`
- **LanNode** · `discover`
- **Manifest** · `decode`
- **Availability** · `decode`
- **ChunkPlanner** · `refresh`

## 5. Đọc mã theo từng khối

Mở liên kết để xem đúng đoạn mã. Trước khi đọc lời giải, hãy dự đoán đầu ra và điều gì xảy ra nếu một nguồn ngắt.

### [PeerDiscovery.listen · dòng 25–36](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java#L25-L36)

Luồng nghe đọc datagram dưới dạng ASCII, kiểm tra mẫu yêu cầu và gửi phản hồi về đúng địa chỉ, cổng gửi. Phản hồi mang nonce, cổng dịch vụ và ID tiến trình.

### [PeerDiscovery.find · dòng 52–72](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java#L52-L72)

Tạo tập đích gồm loopback và địa chỉ broadcast khả dụng. Sinh nonce mới, mở cổng tạm rồi gửi yêu cầu theo từng đích và cổng. Lỗi trên một giao diện không làm mất kết quả từ giao diện khác.

### [PeerDiscovery.find · dòng 52–92](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java#L52-L92)

Nhận trong cửa sổ khoảng 1,2 giây. Bỏ phản hồi sai nonce, địa chỉ không phải IPv4, cổng không khớp hoặc trùng chính mình. Gộp theo ID và ưu tiên URL loopback khi có.

### [LanNode.discover · dòng 335–359](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L335-L359)

Lấy /peer/index, lọc ID đúng dạng rồi xét tối đa 500 dòng hợp lệ mỗi nguồn. remoteManifest gọi Manifest.decode và so ID. computeIfAbsent tạo một hàng cho mỗi ID rồi thêm URL nguồn vào hàng đó.

### [Manifest.decode · dòng 52–65](../../src/main/java/vn/doan/laptrinhmang/Manifest.java#L52-L65)

Phân biệt LANFILE/1 với dữ liệu tùy ý. Tách theo dòng và giải mã tên từ Base64. Truyền kích thước, kích thước khối và danh sách hash vào hàm tạo. length tính riêng phần cuối có thể ngắn.

### [Availability.decode · dòng 17–23](../../src/main/java/vn/doan/laptrinhmang/Availability.java#L17-L23)

Kiểm tra phiên bản, ID, số khối và dòng kết thúc trước khi đổi Base64 thành BitSet. Nếu nhận bitmap của tệp khác, hàm ném ngoại lệ thay vì ghép nhầm vào lịch.

### [ChunkPlanner.refresh · dòng 17–38](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java#L17-L38)

Gửi song song yêu cầu bitmap. Nếu nguồn không trả đúng định dạng, lưu trạng thái chưa rõ để còn có thể thử khối. Dù có bitmap, bên nhận vẫn kiểm tra hash.

## 6. Luồng thực tế

R gửi yêu cầu UDP → A và B trả nonce → R gộp ID node → mở kết nối TCP → GET /peer/index → GET /peer/manifest → khi dùng rarest-first, hỏi /peer/availability → GET /peer/chunk. Phân biệt ID tiến trình với ID tệp.

## 7. Đọc ảnh Wireshark

Mở ảnh ở kích thước gốc. Đối chiếu [hướng dẫn](../GIAI_THICH_17_ANH_WIRESHARK.md), [bảng khối](../wireshark/chunks.csv), [diễn biến F](../wireshark/timeline.csv) và [kết quả TLS](../wireshark/tls15_summary.csv). Mỗi số frame chỉ có nghĩa trong bản thu tương ứng.

**Hình B01    Tìm nguồn bằng UDP    •    frame 3**

[01](../images/wireshark-v5/01.png) · [01a](../images/wireshark-v5/01a.png)

B01   •   Hai yêu cầu, bốn phản hồi, hai định danh khác nhau.

**Hình B02    Bắt tay ba bước TCP    •    frame 2**

[02](../images/wireshark-v5/02.png)

B02   •   Luồng 0 từ cổng 58744 tới nguồn A ở cổng 19481.

**Hình B03    Danh mục HTTP    •    frame 8**

[03](../images/wireshark-v5/03.png)

B03–04   •   Phản hồi 200 ở đây chưa phải là tệp hoàn chỉnh.

**Hình B04    Manifest của tệp    •    frame 14**

[04](../images/wireshark-v5/04.png)

B03–04   •   Phản hồi 200 ở đây chưa phải là tệp hoàn chỉnh.

**Hình B05    Bitmap khối sẵn có    •    frame 43**

[05](../images/wireshark-v5/05.png) · [05b](../images/wireshark-v5/05b.png)

B05   •   Bitmap giúp chọn nguồn. SHA-256 kiểm tra dữ liệu nhận được.

**Hình B06    Một khối qua nhiều đoạn TCP    •    frame 204**

[06](../images/wireshark-v5/06.png) · [06b](../images/wireshark-v5/06b.png)

B06   •   Frame cuối chỉ dài 52 byte. Đọc Content-Length sau khi ghép.

## 8. Thực hành demo

Chuẩn bị theo [hướng dẫn NetBeans](../DEMO_NETBEANS_V4.md). Các bước sau là kịch bản luyện tập trên một laptop.

1. Mở R ở cổng 8083, dùng Tìm node với dải 8081–8082. Nếu không có kết quả, kiểm tra Output rồi nhập từng URL đúng vào danh sách và lưu nguồn.
2. Ở A, B kiểm tra cùng bản tệp đã được chia sẻ. Làm mới danh mục tại R và chỉ một hàng có hai nguồn.
3. Mở lần lượt ảnh 01a, 01, 02 và 04. Chỉ nonce, cổng và ID tệp. Giải thích vì sao cổng trong bản đo khác demo.
4. Đọc FF 0F trong phần chi tiết B05 rồi chỉ Content-Length ở B06. Chuyển sang Tú sau khi giải thích ranh giới khối.

## 9. Lời thoại từng slide

### Slide 8 · UDP tìm được hai nguồn

**Dương Gia Huy • 36 giây**

Ở đây 127.0.0.1 giống nhau nên em nhìn cổng. PeerDiscovery.find ghép câu trả lời theo nonce và loại trùng. Một phản hồi chỉ cho biết có dịch vụ trả lời tại lúc hỏi. Em chỉ yêu cầu ở ảnh trên và phản hồi ở ảnh dưới. Hai yêu cầu có thể tạo bốn phản hồi, nhưng sau khi gộp chỉ còn hai node. Nonce giúp ghép đúng lượt hỏi, không xác thực danh tính.

**Điểm nhấn** — B01   •   Hai yêu cầu, bốn phản hồi, hai định danh khác nhau.

[Mở ảnh 01a](../images/wireshark-v5/01a.png) · [Mở ảnh 01](../images/wireshark-v5/01.png)

### Slide 9 · TCP bắt tay trước khi gửi GET

**Dương Gia Huy • 36 giây**

Ở frame 2, A xác nhận SYN bằng Ack tương đối bằng 1. Sau ACK cuối mới xuất hiện GET. Wire.Client dùng thư viện HTTP, hệ điều hành thực hiện bắt tay TCP. Em lần theo cùng một luồng từ cổng tạm 58744 tới 19481. ACK ở tầng vận chuyển chưa nói rằng R đã kiểm tra hay ghi được khối.

**Điểm nhấn** — B02   •   Luồng 0 từ cổng 58744 tới nguồn A ở cổng 19481.

[Mở ảnh 02](../images/wireshark-v5/02.png)

### Slide 10 · Từ danh mục đến manifest

**Dương Gia Huy • 36 giây**

R dùng ID thay vì tên để nhận ra hai bản sao. LanNode.remoteManifest nhận dữ liệu, Manifest.decode kiểm cấu trúc. Phần thân manifest của lượt 12 MiB dài 885 byte. Danh mục chỉ cho em biết nên hỏi ID nào. Manifest cho biết kích thước và hash từng khối. Nếu ID trả về khác ID yêu cầu, R dừng dùng câu trả lời đó.

**Điểm nhấn** — B03–04   •   Phản hồi 200 ở đây chưa phải là tệp hoàn chỉnh.

[Mở ảnh 03](../images/wireshark-v5/03.png) · [Mở ảnh 04](../images/wireshark-v5/04.png)

### Slide 11 · Nguồn đang có những khối nào?

**Dương Gia Huy • 36 giây**

Availability.decode chuyển Base64 thành FF và 0F. Java BitSet đọc đủ mười hai bit đầu. Khi một máy tắt sau khi trả bitmap, bộ lập lịch vẫn phải thử lại ở nguồn khác. Ví dụ, FF bật tám bit đầu và 0F bật bốn bit tiếp theo. Vậy nguồn báo đang có các chỉ số từ 0 đến 11. Base64 chỉ biểu diễn dãy byte này dưới dạng văn bản.

**Điểm nhấn** — B05   •   Bitmap giúp chọn nguồn. SHA-256 kiểm tra dữ liệu nhận được.

[Mở ảnh 05](../images/wireshark-v5/05.png) · [Mở ảnh 05b](../images/wireshark-v5/05b.png)

### Slide 12 · Một khối 1 MiB qua 26 đoạn TCP

**Dương Gia Huy • 36 giây**

Số byte của frame, số byte tái lắp và độ dài nội dung HTTP là ba đại lượng khác nhau. R kiểm kích thước dự kiến và hash trước khi công nhận khối. Ở đây em đọc Content-Length bằng 1.048.576 byte trên nội dung đã tái lắp. Nếu nhìn riêng frame 52 byte, ta sẽ đánh giá sai kích thước khối. R đã biết cách đọc một khối. Em mời Tú giải thích cách R lấy nhiều khối từ hai nguồn và phục hồi khi mất nguồn.

**Điểm nhấn** — B06   •   Frame cuối chỉ dài 52 byte. Đọc Content-Length sau khi ghép.

[Mở ảnh 06](../images/wireshark-v5/06.png) · [Mở ảnh 06b](../images/wireshark-v5/06b.png)

## 10. 15 câu phản biện và đáp án

1. **UDP có bắt tay trước khi gửi không?** Datagram có thể gửi ngay và có thể bị mất hoặc trùng.
2. **Mục đích nonce là gì?** Ghép phản hồi với lượt hỏi hiện tại, giảm nhầm gói cũ.
3. **Vì sao bốn phản hồi chỉ có hai node?** Một ID có thể trả lời nhiều lần, find gộp theo ID.
4. **Cổng tạm nào dành cho người hỏi?** Hệ điều hành cấp cổng khi socket được mở với cổng 0.
5. **150 ms có phải toàn bộ lượt tìm?** Đó là timeout mỗi lần nhận. Vòng chờ xét hạn khoảng 1,2 giây.
6. **UDP không tìm thấy thì sao?** Kiểm tra cổng và cấu hình mạng, nhập URL nguồn đã biết rồi làm mới danh mục.
7. **TCP làm gì sau discovery?** Cung cấp luồng byte có thứ tự cho giao tiếp HTTP.
8. **Ba bước bắt tay là gì?** Bên mở gửi SYN, bên kia gửi SYN/ACK, bên mở xác nhận bằng ACK.
9. **ACK tương đối 1 có ý nghĩa gì?** SYN tiêu thụ một số thứ tự nên phía kia chờ số kế tiếp.
10. **Danh mục và manifest khác gì?** /peer/index liệt kê ID, manifest mô tả một tệp và hash từng khối.
11. **ID sai được phát hiện ở đâu?** remoteManifest so ID trong kết quả giải mã với ID yêu cầu.
12. **Hai tệp cùng tên có được gộp không?** Chỉ gộp khi cùng ID nội dung.
13. **FF 0F biểu diễn gì?** Theo thứ tự bit của BitSet, mười hai bit đầu bật, ứng với khối 0 đến 11.
14. **Bitmap có bảo đảm lần tải tới thành công?** Nguồn có thể rời mạng hoặc thay đổi sau thời điểm trả lời.
15. **Vì sao frame 52 byte liên quan khối 1 MiB?** Wireshark hiển thị nội dung đã tái lắp từ nhiều đoạn tại frame cuối.

## 11. Những lỗi cần tránh

- Đếm phản hồi thành số node.
- Gọi Base64 là mã hóa bảo mật.
- Dùng độ dài một frame thay cho kích thước khối.

## 12. Tự đánh giá trước khi bảo vệ

- [ ] Giải thích được PeerDiscovery và lần theo một nhánh lỗi trong mã.
- [ ] Chỉ đúng frame, đọc được trường cần thiết và nêu điều ảnh chưa chứng minh.
- [ ] Tự trả lời đủ 15 câu trước khi đối chiếu đáp án.
- [ ] Thử thao tác demo và chuẩn bị ảnh nếu phiên trực tiếp gặp lỗi.
- [ ] Nói trong ba phút, gồm thời gian chỉ ảnh và chuyển lời, ngoài thời gian demo.
