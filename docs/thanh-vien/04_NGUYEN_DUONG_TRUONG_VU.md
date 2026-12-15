# Nguyễn Dương Trường Vũ · Ôn tập bảo vệ

[Slide 20–24](../slides/BAO_CAO_GIUA_KY_V6.pdf) · [Kịch bản chung](../KICH_BAN_THUYET_TRINH_V6.md) · [Trách nhiệm](../PHAN_CONG_NHOM.md)

## 1. Nhiệm vụ

Xử lý retry, failover, checkpoint và resume khi mất kết nối. Triển khai HTTPS, TLS và mTLS, kiểm thử bảo mật, phân tích Wireshark và hỗ trợ PowerPoint.

Đây là phân công của trưởng nhóm. Mỗi người chịu trách nhiệm 25% khối lượng dự kiến. Tỷ lệ này không phản ánh số commit, mức hoàn thành hay lịch sử đóng góp.

## 2. Từ khái niệm đến cơ chế

Phục hồi và bảo mật giải quyết hai rủi ro khác nhau. Khối đã xác minh trên đĩa giúp tiếp tục sau khi mất kết nối. TLS bảo vệ dữ liệu trong lúc truyền và hỗ trợ xác thực đối tác. HTTPS là HTTP chạy qua TLS. Với mTLS, cả hai phía cần chứng minh danh tính. Hash trùng với manifest tự nó chưa chứng minh ai đã gửi manifest.

## 3. Các tệp Java cần học

1. [DownloadJob.java](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)
2. [LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java)
3. [TlsSettings.java](../../src/main/java/vn/doan/laptrinhmang/TlsSettings.java)
4. [Wire.java](../../src/main/java/vn/doan/laptrinhmang/Wire.java)

## 4. Lớp và phương thức trọng tâm

- **DownloadJob** · `fetchObserved`, `run`, `checkpoint`, `validateSaved`
- **LanNode** · `restore`, Hàm tạo
- **TlsSettings** · `load`
- **Wire** · `get`

## 5. Đọc mã theo từng khối

Mở liên kết để xem đúng đoạn mã. Trước khi đọc lời giải, hãy dự đoán đầu ra và điều gì xảy ra nếu một nguồn ngắt.

### [DownloadJob.fetchObserved · dòng 235–269](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L235-L269)

attempted ghi chỉ số đã thử. Nếu chỉ số từng được yêu cầu, lần mới tăng retryRequests. Khi ứng viên trước trong cùng lần gọi vừa lỗi, thử ứng viên kế còn tăng failoverAttempts. Một lần thử chưa bảo đảm thành công.

### [DownloadJob.run · dòng 179–230](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L179-L230)

Sau mỗi đợt, lưu checkpoint. Nếu cả vòng không tăng số khối và không có thay đổi cấu hình cần lập lịch lại, chuyển WAITING rồi ngủ hai giây. Khi tạm dừng, thoát vòng và lưu thống kê ở finally.

### [DownloadJob.checkpoint · dòng 349–365](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L349-L365)

Đưa thời gian, bộ đếm, nguồn, tập chỉ số từng thử và sự kiện vào Properties rồi ghi statistics.properties qua Wire.atomicWrite. Các byte của khối nằm riêng trên đĩa.

### [LanNode.restore · dòng 87–115](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L87-L115)

Đọc lại danh sách nguồn, quét thư mục phiên và giải mã manifest.txt. Chỉ khôi phục khi tên thư mục khớp ID. Ưu tiên danh sách nguồn từng lưu cho phiên.

### [DownloadJob.validateSaved · dòng 48–94](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L48-L94)

Hàm tạo gọi validateSaved để so kích thước và băm từng tệp khối. Khối hỏng bị loại, khối đúng được đánh dấu. I/O nằm ngoài vùng khóa để trang trạng thái vẫn đọc được dữ liệu.

### [TlsSettings.load · dòng 13–33](../../src/main/java/vn/doan/laptrinhmang/TlsSettings.java#L13-L33)

Nạp hai kho PKCS12. Kiểm tra có khóa riêng, tạo bộ quản lý khóa và bộ quản lý tin cậy, sau đó khởi tạo SSLContext. Kho danh tính và kho tin cậy phục vụ hai mục đích khác nhau.

### [LanNode.LanNode · dòng 47–69](../../src/main/java/vn/doan/laptrinhmang/LanNode.java#L47-L69)

Khi bật HTTPS, đặt TLS 1.3 và 1.2 trong danh sách cho phép. setNeedClientAuth nhận cờ bắt buộc chứng thư client. Phiên bản cụ thể phụ thuộc kết quả thương lượng.

### [Wire.get · dòng 28–37](../../src/main/java/vn/doan/laptrinhmang/Wire.java#L28-L37)

Với kết nối HTTPS có ngữ cảnh, dùng socket factory đã cấu hình. Giữ kiểm tra tên máy mặc định. Chứng thư đáng tin nhưng sai tên vẫn có thể bị từ chối.

## 6. Luồng thực tế

Trong F, R đứng ở 6/12 khi cả hai nguồn ngắt, retry tăng từ 9 lên 17. B trở lại đưa tiến độ lên 7/12. R mở lại ở PAUSED rồi tiếp tục năm khối thiếu. Ở bài TLS riêng, client gửi ClientHello, server chọn tham số trong ServerHello, hai phía hoàn thành xác thực theo chế độ trước khi trao đổi HTTP thành công.

## 7. Đọc ảnh Wireshark

Mở ảnh ở kích thước gốc. Đối chiếu [hướng dẫn](../GIAI_THICH_17_ANH_WIRESHARK.md), [bảng khối](../wireshark/chunks.csv), [diễn biến F](../wireshark/timeline.csv) và [kết quả TLS](../wireshark/tls15_summary.csv). Mỗi số frame chỉ có nghĩa trong bản thu tương ứng.

**Hình B08    Chuyển nguồn khi mất A    •    frame 287**

[08](../images/wireshark-v5/08.png)

B08   •   Nhật ký ghi dừng A lúc 11:13:05. RST riêng lẻ không đủ kết luận.

**Hình B09    Chờ và thử lại    •    frame 389**

[09](../images/wireshark-v5/09.png)

B09   •   WAITING được ghi tại R. Trên mạng chỉ thấy các lần kết nối.

**Hình B10    B hoạt động trở lại    •    frame 551**

[10](../images/wireshark-v5/10.png) · [10b](../images/wireshark-v5/10b.png)

B10   •   R vẫn đang chạy nên tự thử lại khi B sẵn sàng.

**Hình B11    Khôi phục từ checkpoint    •    frame 758**

[11](../images/wireshark-v5/11.png) · [11b](../images/wireshark-v5/11b.png)

B11   •   R mở lại ở PAUSED. Người dùng nhấn Tiếp tục.

**Hình B12    HTTP đọc được đường dẫn    •    frame 22**

[12](../images/wireshark-v5/12.png)

B12   •   8 GET gồm một danh mục, hai manifest và năm khối.

**Hình B13    Phiên bản và bộ mã TLS    •    frame 6**

[13](../images/wireshark-v5/13.png) · [13b](../images/wireshark-v5/13b.png)

B13   •   Bộ mã được chọn là TLS_AES_256_GCM_SHA384.

**Hình B14    Bản ghi HTTPS được bảo vệ    •    frame 10**

[14](../images/wireshark-v5/14.png)

B14   •   Loại ngoài 23 có thể chứa cả thông điệp bắt tay đã mã hóa.

**Hình B15    mTLS thiếu chứng thư client    •    frame 16**

[15](../images/wireshark-v5/15.png)

B15–16   •   Kết quả xác thực được đối chiếu ở client.

**Hình B16    mTLS với chứng thư hợp lệ    •    frame 25**

[16](../images/wireshark-v5/16.png)

B15–16   •   Kết quả xác thực được đối chiếu ở client.

**Hình B17    Phiên truyền Java qua mTLS    •    frame 50**

[17](../images/wireshark-v5/17.png)

B17   •   HTTP, HTTPS và mTLS cùng SHA-256 trên tệp 4.194.323 byte.

## 8. Thực hành demo

Chuẩn bị theo [hướng dẫn NetBeans](../DEMO_NETBEANS_V4.md). Các bước sau là kịch bản luyện tập trên một laptop.

1. Phối hợp với Toàn dừng A rồi B trong đúng phiên demo. Ghi số khối khi WAITING. Bật lại B và đợi tiến độ tăng.
2. Khi còn khối thiếu, khởi động lại R cùng kho, xác nhận PAUSED, nhấn Tiếp tục. Đối chiếu số khối với mốc trước khi dừng.
3. Chuyển sang ảnh đối chứng đã lưu. Chỉ GET tại 19581, trường phiên bản ở B13 rồi bản ghi được bảo vệ tại 19582.
4. So B15 với B16 và kết quả client. Mở bảng tổng hợp, chỉ năm khối và hash của B17. Không trình chiếu kho khóa hay dữ liệu xác thực.

## 9. Lời thoại từng slide

### Slide 20 · HTTP để lộ đường dẫn và chỉ số khối

**Nguyễn Dương Trường Vũ • 35 giây**

Bắt đầu bài 4.194.323 byte. Bốn khối đầu đủ một MiB, phần cuối là 19 byte. Bản HTTP đối chứng cho thấy người đọc bản thu có thể nhận ra tài nguyên được yêu cầu. Em chỉ vào index bằng 3 trên cổng 19581. Tám GET gồm một lần hỏi danh mục, hai lần hỏi manifest và năm lần lấy khối. Số yêu cầu vì thế khác số khối.

**Điểm nhấn** — B12   •   8 GET gồm một danh mục, hai manifest và năm khối.

[Mở ảnh 12](../images/wireshark-v5/12.png)

### Slide 21 · ServerHello chọn TLS 1.3

**Nguyễn Dương Trường Vũ • 40 giây**

Client đề xuất ở frame 4, máy chủ chọn ở frame 6. Trường tương thích 0x0303 dễ gây nhầm. Sau khi xác minh máy chủ và thiết lập khóa phiên, TLS bảo vệ nội dung HTTP. Để kết luận, em mở supported_versions và đọc 0x0304. Bộ mã được chọn là TLS_AES_256_GCM_SHA384. Cấu hình máy chủ cho phép cả TLS 1.2 nên phải nhìn giá trị đã thương lượng.

**Điểm nhấn** — B13   •   Bộ mã được chọn là TLS_AES_256_GCM_SHA384.

[Mở ảnh 13](../images/wireshark-v5/13.png) · [Mở ảnh 13b](../images/wireshark-v5/13b.png)

### Slide 22 · HTTPS che nội dung HTTP

**Nguyễn Dương Trường Vũ • 33 giây**

Cùng tệp, lần này em mở luồng 0 trên cổng 19582. Dòng Application Data chưa cho biết có bao nhiêu khối bên trong. Phải đối chiếu trạng thái của R và hash đầu ra. Người quan sát vẫn thấy cổng, độ dài và thời điểm. Bản ghi loại 23 còn có thể mang thông điệp bắt tay được bảo vệ. Vì vậy em không đếm số GET bằng số bản ghi.

**Điểm nhấn** — B14   •   Loại ngoài 23 có thể chứa cả thông điệp bắt tay đã mã hóa.

[Mở ảnh 14](../images/wireshark-v5/14.png)

### Slide 23 · Cả hai phép thử mTLS đều có ServerHello

**Nguyễn Dương Trường Vũ • 40 giây**

mTLS yêu cầu máy chủ xác minh thêm chứng thư máy khách. Luồng 0 kết thúc với FIN và RST. Luồng 1 cũng có hai Hello nhưng client nhận HTTP 200. Không suy nguyên nhân hay mã HTTP từ gói đã mã hóa. Ở lần đầu, client thiếu chứng thư. Ở lần sau, client có chứng thư hợp lệ. ServerHello chỉ xác nhận việc chọn tham số trước khi kết thúc xác thực.

**Điểm nhấn** — B15–16   •   Kết quả xác thực được đối chiếu ở client.

[Mở ảnh 15](../images/wireshark-v5/15.png) · [Mở ảnh 16](../images/wireshark-v5/16.png)

### Slide 24 · Tệp qua mTLS khớp bản gốc

**Nguyễn Dương Trường Vũ • 32 giây**

Hai luồng đầu trong bản thu mTLS dành cho hai phép thử. Luồng 2 mở đầu lượt Java. Số khối và thời gian lấy từ tls15_summary.csv cho toàn job, không gán cho một luồng. Cả ba cách truyền cho cùng hash. Một lần đo trên loopback chưa cho biết chi phí TLS trên LAN. Em mời Toàn điều phối phần demo và tổng kết những gì nhóm đã kiểm chứng.

**Điểm nhấn** — B17   •   HTTP, HTTPS và mTLS cùng SHA-256 trên tệp 4.194.323 byte.

[Mở ảnh 17](../images/wireshark-v5/17.png)

## 10. 15 câu phản biện và đáp án

1. **Retry khác TCP retransmission thế nào?** Retry phát sinh yêu cầu ứng dụng mới. TCP có thể truyền lại byte trong cùng kết nối.
2. **Failover được tính khi nào?** Khi thử ứng viên tiếp theo sau lỗi trong cùng lần fetchObserved, kể cả nếu lần sau cũng lỗi.
3. **WAITING có cần nhấn Tiếp tục?** R đang chạy sẽ tự thử lại sau khoảng hai giây cộng thời gian xử lý.
4. **PAUSED khác gì?** Phiên dừng chờ thao tác tiếp tục, ví dụ khi mở lại phiên chưa xong.
5. **Vì sao không tin tuyệt đối checkpoint?** Khối có thể bị sửa hoặc mất sau lần lưu. validateSaved đọc lại dữ liệu.
6. **statistics.properties có phải tệp tải dở?** Nó chứa thống kê và lịch sử. Dữ liệu nằm ở các tệp khối.
7. **Nếu tệp ghép sai hash thì sao?** assemble ném ngoại lệ, không xác nhận COMPLETED.
8. **HTTPS bảo vệ phần nào?** TLS bảo vệ nội dung HTTP trong kênh. Địa chỉ, cổng và thời điểm vẫn quan sát được.
9. **mTLS bổ sung gì?** Máy chủ yêu cầu và kiểm chứng thêm chứng thư của máy khách.
10. **Kho khóa khác kho tin cậy thế nào?** Một bên cung cấp danh tính cục bộ và khóa riêng. Bên kia cung cấp căn cứ tin cậy đối tác.
11. **Có chứng thư tin cậy là đủ chưa?** Client còn kiểm tra tên máy trong URL.
12. **Vì sao 0x0303 chưa kết luận TLS 1.2?** Đây có thể là trường tương thích. B13 có supported_versions chọn 0x0304.
13. **ServerHello chứng minh xác thực client chưa?** Hai phép thử đều có ServerHello. Phải đối chiếu kết quả client sau bắt tay.
14. **Loại 23 có luôn là một khối không?** Bản ghi được bảo vệ có thể chứa cả thông điệp bắt tay. Không có ánh xạ một đối một.
15. **Không thấy GET thì chứng minh tải thành công bằng gì?** Đối chiếu trạng thái COMPLETED, năm khối và SHA-256 với bảng tổng hợp client.

## 11. Những lỗi cần tránh

- Coi RST là bằng chứng duy nhất về nguyên nhân lỗi.
- Đọc một bản ghi TLS thành một GET.
- Nhầm WAITING tự thử lại với PAUSED chờ người dùng.

## 12. Tự đánh giá trước khi bảo vệ

- [ ] Giải thích được DownloadJob và lần theo một nhánh lỗi trong mã.
- [ ] Chỉ đúng frame, đọc được trường cần thiết và nêu điều ảnh chưa chứng minh.
- [ ] Tự trả lời đủ 15 câu trước khi đối chiếu đáp án.
- [ ] Thử thao tác demo và chuẩn bị ảnh nếu phiên trực tiếp gặp lỗi.
- [ ] Nói trong ba phút, gồm thời gian chỉ ảnh và chuyển lời, ngoài thời gian demo.
