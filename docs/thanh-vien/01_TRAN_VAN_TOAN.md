# Trần Văn Toàn · Ôn tập bảo vệ

[Slide 1–7 và 25–26](../slides/BAO_CAO_GIUA_KY_V6.pdf) · [Kịch bản chung](../KICH_BAN_THUYET_TRINH_V6.md) · [Trách nhiệm](../PHAN_CONG_NHOM.md)

## 1. Nhiệm vụ

Trưởng nhóm. Quản lý nhóm, tiến độ và GitHub. Phân tích yêu cầu, thiết kế kiến trúc, triển khai HTTP Server và HTTP Client, tích hợp hệ thống, xây dựng giao diện Web và điều phối demo.

Đây là phân công của trưởng nhóm. Mỗi người chịu trách nhiệm 25% khối lượng dự kiến. Tỷ lệ này không phản ánh số commit, mức hoàn thành hay lịch sử đóng góp.

## 2. Từ khái niệm đến cơ chế

Một node là một tiến trình có địa chỉ, cổng và kho dữ liệu riêng. A và B cấp tệp, R yêu cầu các phần của tệp. Trên loopback, cả ba dùng cùng địa chỉ nên cần đọc thêm cổng. HTTP quy định yêu cầu và phản hồi, TCP vận chuyển byte. Khi kết nối mất, chính ứng dụng cần nhớ phần đã ghi.

## 3. Các tệp Java cần học

1. [Main.java](../../src/main/java/vn/doan/laptrinhmang/Main.java)
2. [LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java)
3. [Wire.java](../../src/main/java/vn/doan/laptrinhmang/Wire.java)

## 4. Lớp và phương thức trọng tâm

- **Main** · `main`
- **LanNode** · Hàm tạo, `handle`, `handlePeer`, `download`
- **Wire** · `get`

## 5. Đọc mã theo từng khối

Mở liên kết để xem đúng đoạn mã. Trước khi đọc lời giải, hãy dự đoán đầu ra và điều gì xảy ra nếu một nguồn ngắt.

### [Main.main · dòng 7–27](../../src/main/java/vn/doan/laptrinhmang/Main.java#L7-L27)

Chương trình nhận từng cặp tham số. Nếu thiếu giá trị hoặc lặp tên, quá trình khởi chạy dừng. Mỗi cấu hình demo cần một cổng và một kho dữ liệu. Sau khi đăng ký thao tác đóng node lúc thoát, chương trình mới gọi start.

### [LanNode.LanNode · dòng 47–75](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L47-L75)

Hàm tạo chuẩn bị kho, khôi phục dữ liệu và chọn HttpServer hoặc HttpsServer. Cả hai đưa yêu cầu về handle. Nếu mở UDP thất bại, node vẫn có thể phục vụ HTTP. Thử nhập URL bằng tay để cô lập lỗi.

### [LanNode.handle · dòng 173–192](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L173-L192)

Đọc đường dẫn rồi tách nhánh /peer/. Nhánh này kiểm tra GET và suất phục vụ. finally trả lại suất cả khi xử lý lỗi. Các yêu cầu quản trị đi tiếp qua kiểm tra địa chỉ loopback và Host.

### [LanNode.handlePeer · dòng 267–305](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L267-L305)

Đọc danh mục trước khi cần ID. Với yêu cầu khối, kiểm tra tệp được chia sẻ, tính độ dài rồi dịch con trỏ tới index nhân kích thước khối. Nếu đây là phiên tải, đọc qua job.readChunk.

### [Wire.get · dòng 13–54](../../src/main/java/vn/doan/laptrinhmang/Wire.java#L13-L54)

Wire.Client chuyển cấu hình cho Wire.get. Đặt giới hạn kết nối 2 giây và đọc 6 giây. Đọc dư tối đa một byte để phát hiện thân quá dài. finally đóng kết nối kể cả khi mã trả về khác 200.

### [LanNode.download · dòng 360–385](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L360-L385)

Tìm phiên theo ID trong vùng đồng bộ. Thả khóa khi chờ manifest, rồi kiểm tra lại trước khi tạo phiên. Hai yêu cầu tới gần nhau có thể cùng chờ mạng nhưng không nên tạo hai phiên cho cùng ID.

## 6. Luồng thực tế

R mở bảng điều khiển → tìm A và B → hỏi danh mục → gộp theo ID → khởi tạo DownloadJob → nhận, kiểm tra và ghép → đối chiếu SHA-256. Điểm bàn giao cho Huy là lúc R cần biết địa chỉ nguồn.

## 7. Đọc ảnh Wireshark

Mở ảnh ở kích thước gốc. Đối chiếu [hướng dẫn](../GIAI_THICH_17_ANH_WIRESHARK.md), [bảng khối](../wireshark/chunks.csv), [diễn biến F](../wireshark/timeline.csv) và [kết quả TLS](../wireshark/tls15_summary.csv). Mỗi số frame chỉ có nghĩa trong bản thu tương ứng.

**Hình B01    Tìm nguồn bằng UDP    •    frame 3**

[01](../images/wireshark-v5/01.png) · [01a](../images/wireshark-v5/01a.png)

B01   •   Hai yêu cầu, bốn phản hồi, hai định danh khác nhau.

**Hình B07    Hai nguồn cùng truyền    •    frame 61**

[07](../images/wireshark-v5/07.png)

B07   •   Đối chiếu chunks.csv xác nhận mỗi nguồn cấp 6 khối hợp lệ.

**Hình B09    Chờ và thử lại    •    frame 389**

[09](../images/wireshark-v5/09.png)

B09   •   WAITING được ghi tại R. Trên mạng chỉ thấy các lần kết nối.

**Hình B11    Khôi phục từ checkpoint    •    frame 758**

[11](../images/wireshark-v5/11.png) · [11b](../images/wireshark-v5/11b.png)

B11   •   R mở lại ở PAUSED. Người dùng nhấn Tiếp tục.

**Hình B14    Bản ghi HTTPS được bảo vệ    •    frame 10**

[14](../images/wireshark-v5/14.png)

B14   •   Loại ngoài 23 có thể chứa cả thông điệp bắt tay đã mã hóa.

## 8. Thực hành demo

Chuẩn bị theo [hướng dẫn NetBeans](../DEMO_NETBEANS_V4.md). Các bước sau là kịch bản luyện tập trên một laptop.

1. Kiểm tra cổng và kho riêng, mở Run Source A, Run Source B rồi Run Receiver R. Đối chiếu 8081, 8082 và 8083 trong Output.
2. Tại R, tìm 8081–8082, chọn ID có hai nguồn. Đặt round-robin, 1024 KiB/s và bắt đầu tải tệp 128 MiB.
3. Khi cả hai nguồn đã cấp khối, dừng riêng A, quan sát B rồi dừng B. Đợi WAITING, bật B. Khi tiến độ tăng và còn khối thiếu, mở lại R cùng kho và nhấn Tiếp tục.
4. Bật A, đợi COMPLETED và đối chiếu đủ 64 ký tự bằng Get-FileHash -Algorithm SHA256 cho từng tệp. Nếu thiếu thời gian, chuyển sang ảnh lưu và nêu rõ lượt đo.

## 9. Lời thoại từng slide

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

### Slide 25 · Demo trên một laptop

**Trần Văn Toàn • 20 giây**

Em chuyển sang demo, chỉ hai số khối đang tăng rồi theo dõi WAITING và PAUSED. Nếu chưa đủ thời gian tải, em dùng bản thu đã lưu và nói rõ đây là hai lượt khác nhau.

**Điểm nhấn** — Round-robin  •  1024 KiB/s  •  Mỗi node có kho riêng.

### Slide 26 · Điều gì còn lại sau khi mất kết nối?

**Trần Văn Toàn • 25 giây**

TCP giữ thứ tự trong từng kết nối. Checkpoint giữ tiến độ giữa nhiều kết nối. Thử nghiệm hiện tại chỉ trên một máy. 342 là số phép khẳng định chứ không phải số kịch bản. Nhóm em xin mời thầy và các bạn đặt câu hỏi.

**Điểm nhấn** — 7 bộ kiểm thử đạt 342 phép khẳng định. Nhóm xin mời câu hỏi.

## 10. 15 câu phản biện và đáp án

1. **Vì sao chọn hai nguồn?** Nếu A ngắt, B còn có thể cấp phần thiếu khi giữ đúng nội dung.
2. **Đây có phải ba máy thật?** Đây là ba JVM trên một laptop, dùng các cổng và kho riêng.
3. **Server và client nằm ở đâu?** Mỗi LanNode có máy chủ và Wire.Client. Vai trò phụ thuộc chiều yêu cầu.
4. **Trình duyệt lấy từng chunk à?** Trình duyệt điều khiển R. Java ở R gửi GET tới nguồn.
5. **Vì sao dùng cùng chương trình?** Node có thể vừa cung cấp nội dung được phép chia sẻ vừa yêu cầu dữ liệu.
6. **HTTP 405 nghĩa gì ở nhánh peer?** Phương thức gửi tới không phải GET.
7. **Khi nào trả 503?** Khi không lấy được suất phục vụ yêu cầu peer.
8. **Vì sao có 404 dù từng thấy ID?** Nguồn có thể đã ngừng chia sẻ từ khi lấy danh mục.
9. **403 ở bảng điều khiển có thể do đâu?** Địa chỉ khách không phải loopback hoặc Host không hợp lệ.
10. **HTTP 200 đủ xác nhận tải xong chưa?** Cần đối chiếu từng khối và hash tệp ghép.
11. **Timeout đọc 6 giây có giới hạn toàn phiên?** Nó giới hạn thời gian chờ đọc, một phiên có nhiều lần đọc.
12. **Vì sao thả khóa khi lấy manifest?** Tránh chặn truy vấn trạng thái và thao tác đóng node trong lúc chờ mạng.
13. **Giới hạn bốn phiên khác bốn tác vụ ra sao?** LanNode kiểm số phiên đang chạy. DownloadJob chia mỗi đợt thành tối đa bốn tác vụ lấy khối.
14. **AI tham gia truyền tệp không?** AI hỗ trợ phác thảo giao diện. Luồng truyền chạy bằng Java.
15. **25% được tính từ Git thế nào?** Đây là tỷ lệ phân công của trưởng nhóm. Muốn đánh giá thực tế cần chứng cứ công việc riêng.

## 11. Những lỗi cần tránh

- Gọi ba JVM là ba máy LAN.
- Coi 342 assertion là 342 kịch bản.
- Nhầm tỷ lệ được giao với phần việc đã hoàn thành.

## 12. Tự đánh giá trước khi bảo vệ

- [ ] Giải thích được Main và lần theo một nhánh lỗi trong mã.
- [ ] Chỉ đúng frame, đọc được trường cần thiết và nêu điều ảnh chưa chứng minh.
- [ ] Tự trả lời đủ 15 câu trước khi đối chiếu đáp án.
- [ ] Thử thao tác demo và chuẩn bị ảnh nếu phiên trực tiếp gặp lỗi.
- [ ] Nói trong ba phút, gồm thời gian chỉ ảnh và chuyển lời, ngoài thời gian demo.
