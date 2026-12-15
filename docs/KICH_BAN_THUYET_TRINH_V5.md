# Kịch bản giữa kỳ V5 • 25 slide

[PowerPoint](slides/BAO_CAO_GIUA_KY_V5.pptx) · [PDF](slides/BAO_CAO_GIUA_KY_V5.pdf) · [Ảnh phóng to](GIAI_THICH_17_ANH_WIRESHARK.md) · [Phản biện](CAU_HOI_PHAN_BIEN_WIRESHARK.md)

Đề xuất tập 12 phút chưa kể demo. Dành 2 phút cho slide 1–6, 3 phút cho 7–13, 3 phút cho 14–18, 3 phút cho 19–23 và 1 phút kết. Có thể chuyển người ở 7, 14 và 19. Chốt phân công thật trước khi nói. Nếu cần demo, tạm dừng ở slide 24 và chọn [kịch bản 5, 10 hoặc 15 phút](DEMO_NETBEANS_V4.md).

## 01. LAN Transfer

Khi máy đang gửi tệp tắt giữa chừng, máy nhận có cần tải lại từ đầu không? Nhóm em kiểm tra bằng hai nguồn A, B và máy nhận R trên cùng laptop.

**Điểm nhấn** — Nhóm 1   •   Báo cáo giữa kỳ   •   15/12/2026

## 02. Phân công đề xuất của nhóm 1

Nhóm em chia công việc theo đường đi của tệp, từ mở dịch vụ đến kiểm tra bản nhận. Đây là phương án dự kiến trong kế hoạch nhóm. Phần đóng góp và mốc thực tế cần từng thành viên xác nhận.

**Điểm nhấn** — Kế hoạch đề xuất • Tuần 1–2 thiết kế, 3–4 tải và phục hồi, 5–6 đo kiểm.

## 03. Vì sao cần nhiều nguồn?

Nếu chỉ biết tên tệp và số byte đã nhận, em chưa biết khối nào đáng tin. Vì vậy R quản lý từng khối. B có thể trả đúng phần đang thiếu mà không cần biết lịch sử của A.

**Điểm nhấn** — Kiểm tra bằng số khối mỗi nguồn, phần tải lại và SHA-256 cuối.

## 04. Giao diện web điều khiển máy nhận

Ý tưởng phác thảo là để người dùng thấy nguồn nào đang cấp dữ liệu, tiến độ và sự cố ở một nơi. HTML, CSS và JavaScript hiển thị dữ liệu thật. Luồng truyền không gọi dịch vụ AI.

**Điểm nhấn** — AI hỗ trợ phác thảo giao diện. Ảnh bên là ứng dụng đã chạy.

## 05. Một chương trình, ba vai trò trong demo

Main tạo LanNode theo cổng và kho dữ liệu riêng. Trình duyệt gửi lệnh cho R. Chính Java ở R mở kết nối tới nguồn. R cũng có thể chia sẻ lại khối đã kiểm tra khi được phép.

**Điểm nhấn** — Java 21 • HttpServer • HttpURLConnection • DatagramSocket • JSSE

## 06. Ba phép thử trả lời ba câu hỏi

Em sẽ nói rõ tệp đang dùng khi đổi bản thu. UDP tìm nguồn cũng có bản thu riêng. Khi chuyển từ HTTP thường sang bài TLS, cả cổng lẫn kích thước tệp đều thay đổi.

**Điểm nhấn** — Tất cả trên loopback. Chưa đo hiệu năng LAN vật lý.

## 07. UDP tìm được hai nguồn

Ở đây 127.0.0.1 giống nhau nên em nhìn cổng. PeerDiscovery.find ghép câu trả lời theo nonce và loại trùng. Một phản hồi chỉ cho biết có dịch vụ trả lời tại lúc hỏi.

**Điểm nhấn** — B01   •   Hai yêu cầu, bốn phản hồi, hai định danh khác nhau.

[Mở ảnh 01a](images/wireshark-v5/01a.png) · [Mở ảnh 01](images/wireshark-v5/01.png)

## 08. TCP bắt tay trước khi gửi GET

Ở frame 2, A xác nhận SYN bằng Ack tương đối bằng 1. Sau ACK cuối mới xuất hiện GET. Wire.Client dùng thư viện HTTP, hệ điều hành thực hiện bắt tay TCP.

**Điểm nhấn** — B02   •   Luồng 0 từ cổng 58744 tới nguồn A ở cổng 19481.

[Mở ảnh 02](images/wireshark-v5/02.png)

## 09. Từ danh mục đến manifest

R dùng ID thay vì tên để nhận ra hai bản sao. LanNode.remoteManifest nhận dữ liệu, Manifest.decode kiểm cấu trúc. Phần thân manifest của lượt 12 MiB dài 885 byte.

**Điểm nhấn** — B03–04   •   Phản hồi 200 ở đây chưa phải là tệp hoàn chỉnh.

[Mở ảnh 03](images/wireshark-v5/03.png) · [Mở ảnh 04](images/wireshark-v5/04.png)

## 10. Nguồn đang có những khối nào?

Availability.decode chuyển Base64 thành FF và 0F. Java BitSet đọc đủ mười hai bit đầu. Khi một máy tắt sau khi trả bitmap, bộ lập lịch vẫn phải thử lại ở nguồn khác.

**Điểm nhấn** — B05   •   Bitmap giúp chọn nguồn. SHA-256 kiểm tra dữ liệu nhận được.

[Mở ảnh 05](images/wireshark-v5/05.png) · [Mở ảnh 05b](images/wireshark-v5/05b.png)

## 11. Một khối 1 MiB qua 26 đoạn TCP

Số byte của frame, số byte tái lắp và độ dài nội dung HTTP là ba đại lượng khác nhau. R kiểm kích thước dự kiến và hash trước khi công nhận khối.

**Điểm nhấn** — B06   •   Frame cuối chỉ dài 52 byte. Đọc Content-Length sau khi ghép.

[Mở ảnh 06](images/wireshark-v5/06.png) · [Mở ảnh 06b](images/wireshark-v5/06b.png)

## 12. Hai nguồn cùng trả dữ liệu

Ảnh chỉ lọc yêu cầu. Em nhìn cột Destination Port để phân biệt 19481 và 19482, rồi ghép phản hồi theo CSV. B bắt đầu và kết thúc trong khi yêu cầu A vẫn còn, nên hai khoảng thời gian giao nhau.

**Điểm nhấn** — B07   •   Đối chiếu chunks.csv xác nhận mỗi nguồn cấp 6 khối hợp lệ.

[Mở ảnh 07](images/wireshark-v5/07.png)

## 13. Cách R chọn khối và nguồn

Hai chiến lược trả lời hai câu hỏi khác nhau. Khối nào nên ưu tiên và thử máy nào trước? Khi hai nguồn đều có mọi khối, kết quả chia đều chưa nói lên lợi thế của rarest-first.

**Điểm nhấn** — ChunkPlanner.order chọn thứ tự khối, candidates xếp các nguồn.

## 14. A dừng, B trả khối 5

Các dòng đỏ có cổng 19481. Đối chiếu mốc dừng A với yêu cầu sang B và số khối hợp lệ tăng. Trong fetchObserved, R có thể đổi nguồn cho cùng chỉ số.

**Điểm nhấn** — B08   •   Nhật ký ghi dừng A lúc 11:13:05. RST riêng lẻ không đủ kết luận.

[Mở ảnh 08](images/wireshark-v5/08.png)

## 15. Khi cả hai nguồn cùng ngắt

Em chỉ hai đợt SYN và RST cách nhau khoảng hai giây. Trong timeline.csv, số khối đứng yên. Bộ đếm retry do ứng dụng quản lý, khác việc TCP truyền lại một đoạn.

**Điểm nhấn** — B09   •   WAITING được ghi tại R. Trên mạng chỉ thấy các lần kết nối.

[Mở ảnh 09](images/wireshark-v5/09.png)

## 16. B trở lại, R nhận thêm khối 8

B khởi động lúc 11 giờ 13 phút 19 giây. Ở phần chi tiết, Request URI cho thấy index bằng 8. Sau khi xác minh, R đạt bảy khối. Bây giờ em mới tạm dừng R để kiểm tra checkpoint.

**Điểm nhấn** — B10   •   R vẫn đang chạy nên tự thử lại khi B sẵn sàng.

[Mở ảnh 10](images/wireshark-v5/10.png) · [Mở ảnh 10b](images/wireshark-v5/10b.png)

## 17. R chỉ cần tải năm khối còn thiếu

R đọc checkpoint và validateSaved kiểm lại dữ liệu trên đĩa. Ở frame 758, chỉ số 11 có phản hồi 794. Em so tập chỉ số từ bảng yêu cầu với nhật ký thay vì dựa riêng vào ảnh đã lọc.

**Điểm nhấn** — B11   •   R mở lại ở PAUSED. Người dùng nhấn Tiếp tục.

[Mở ảnh 11](images/wireshark-v5/11.png) · [Mở ảnh 11b](images/wireshark-v5/11b.png)

## 18. Hai lượt 12 MiB cùng khớp SHA-256

Hai lượt cùng khớp hash nguồn. Đó là bằng chứng về nội dung trong phạm vi đối chiếu. Em không xếp hạng hai thuật toán theo thời gian này và không coi SHA-256 là mã hóa.

**Điểm nhấn** — Thời gian hoạt động khác nhau do cả tốc độ đặt trước và tình huống lỗi.

## 19. HTTP để lộ đường dẫn và chỉ số khối

Bắt đầu bài 4.194.323 byte. Bốn khối đầu đủ một MiB, phần cuối là 19 byte. Bản HTTP đối chứng cho thấy người đọc bản thu có thể nhận ra tài nguyên được yêu cầu.

**Điểm nhấn** — B12   •   8 GET gồm một danh mục, hai manifest và năm khối.

[Mở ảnh 12](images/wireshark-v5/12.png)

## 20. ServerHello chọn TLS 1.3

Client đề xuất ở frame 4, máy chủ chọn ở frame 6. Trường tương thích 0x0303 dễ gây nhầm. Sau khi xác minh máy chủ và thiết lập khóa phiên, TLS bảo vệ nội dung HTTP.

**Điểm nhấn** — B13   •   Bộ mã được chọn là TLS_AES_256_GCM_SHA384.

[Mở ảnh 13](images/wireshark-v5/13.png) · [Mở ảnh 13b](images/wireshark-v5/13b.png)

## 21. HTTPS che nội dung HTTP

Cùng tệp, lần này em mở luồng 0 trên cổng 19582. Dòng Application Data chưa cho biết có bao nhiêu khối bên trong. Phải đối chiếu trạng thái của R và hash đầu ra.

**Điểm nhấn** — B14   •   Loại ngoài 23 có thể chứa cả thông điệp bắt tay đã mã hóa.

[Mở ảnh 14](images/wireshark-v5/14.png)

## 22. Cả hai phép thử mTLS đều có ServerHello

mTLS yêu cầu máy chủ xác minh thêm chứng thư máy khách. Luồng 0 kết thúc với FIN và RST. Luồng 1 cũng có hai Hello nhưng client nhận HTTP 200. Không suy nguyên nhân hay mã HTTP từ gói đã mã hóa.

**Điểm nhấn** — B15–16   •   Kết quả xác thực được đối chiếu ở client.

[Mở ảnh 15](images/wireshark-v5/15.png) · [Mở ảnh 16](images/wireshark-v5/16.png)

## 23. Tệp qua mTLS khớp bản gốc

Hai luồng đầu trong bản thu mTLS dành cho hai phép thử. Luồng 2 mở đầu lượt Java. Số khối và thời gian lấy từ tls15_summary.csv cho toàn job, không gán cho một luồng.

**Điểm nhấn** — B17   •   HTTP, HTTPS và mTLS cùng SHA-256 trên tệp 4.194.323 byte.

[Mở ảnh 17](images/wireshark-v5/17.png)

## 24. Demo trên một laptop

Em chuyển sang demo, chỉ hai số khối đang tăng rồi theo dõi WAITING và PAUSED. Nếu chưa đủ thời gian tải, em dùng bản thu đã lưu và nói rõ đây là hai lượt khác nhau.

**Điểm nhấn** — Round-robin  •  1024 KiB/s  •  Mỗi node có kho riêng.

## 25. Điều gì còn lại sau khi mất kết nối?

TCP giữ thứ tự trong từng kết nối. Checkpoint giữ tiến độ giữa nhiều kết nối. Thử nghiệm hiện tại chỉ trên một máy. 342 là số phép khẳng định chứ không phải số kịch bản. Nhóm em xin mời thầy và các bạn đặt câu hỏi.

**Điểm nhấn** — 7 bộ kiểm thử đạt 342 phép khẳng định. Nhóm xin mời câu hỏi.
