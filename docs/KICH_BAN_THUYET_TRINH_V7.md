# LAN Transfer · Kịch bản thuyết trình V7

Nhóm 1 trình bày trong 12 phút, chưa tính phần demo và hỏi đáp. Mỗi thành viên có 180 giây dự kiến, gồm cả thời gian chỉ hình và chuyển lời. Dùng thứ tự này khi tập với V7. Các tài liệu [ôn tập cá nhân](thanh-vien/) giữ số slide V6.

| Người trình bày | Slide V7 | Trọng tâm |
|---|---|---|
| Trần Văn Toàn | 1–7, 9, 26, 28 | Giới thiệu, kiến trúc, điều phối demo và kết luận |
| Dương Gia Huy | 8, 10–14 | Công nghệ, luồng dữ liệu và giao thức |
| Nguyễn Chí Tú | 15–18, 22, 27 | Chia khối, lập lịch, hai lượt thử và đánh giá |
| Nguyễn Dương Trường Vũ | 19–21, 23–25 | Phục hồi, TLS và mTLS |

## Trước khi lên trình bày

- Xem lại [phân công](PHAN_CONG_NHOM.md) và [sáu tuần dự kiến](TIMELINE_NHOM.md). Tỷ lệ trách nhiệm không đo lịch sử đóng góp.
- Dùng PowerPoint trên máy có bản V7. Ở slide 10, bấm sáu lần để hiện từng bước. Với PDF, cả sáu bước đã hiện sẵn.
- Các ảnh có số frame theo từng bản thu. Dùng [hướng dẫn đọc ảnh](GIAI_THICH_17_ANH_WIRESHARK.md), [bảng khối](wireshark/chunks.csv), [dòng thời gian](wireshark/timeline.csv) và [nhật ký UTC](wireshark/journal.csv) khi cần giải thích chi tiết.
- Đối chiếu [hai phép thử client](progress/PROMPT_15_CAPTURE_TLS.md) với [bảng Hello](wireshark/tls15_handshakes.csv) và [kết quả toàn phiên](wireshark/tls15_summary.csv). Slide 26 dùng [kịch bản demo](DEMO_NETBEANS_V4.md). Ảnh minh họa đã lưu không thay thế kết quả chạy trực tiếp.

## 01. LAN Transfer

**Trần Văn Toàn · 16 giây**

Nếu máy gửi tắt giữa chừng, máy nhận có phải tải lại từ đầu? Nhóm 1 thử trả lời câu hỏi này bằng LAN Transfer với hai nguồn và một máy nhận.

**Chỉ hình** — Tên đề tài và Nhóm 1.

**Chuyển lời** — Em xin giới thiệu bốn phần của bài.

## 02. Nội dung thuyết trình

**Trần Văn Toàn · 12 giây**

Nhóm em đi từ bài toán đến giao thức, sau đó dùng gói tin và nhật ký để kiểm tra phục hồi và bảo mật.

**Chỉ hình** — Bốn mục theo thứ tự từ trên xuống.

**Chuyển lời** — Trước hết là người phụ trách từng phần.

## 03. Phân công của Nhóm 1

**Trần Văn Toàn · 21 giây**

Em là Toàn, trưởng nhóm, phụ trách kiến trúc, HTTP và tích hợp. Huy lo tìm nguồn và giao thức. Tú phụ trách truyền đa nguồn và kiểm tra dữ liệu. Vũ phụ trách phục hồi và bảo mật. Mỗi người nhận một phần tư khối lượng theo kế hoạch.

**Chỉ hình** — Tên bốn thành viên và tỷ lệ 25%.

**Chuyển lời** — Các phần việc được sắp xếp theo sáu tuần.

## 04. Kế hoạch sáu tuần

**Trần Văn Toàn · 19 giây**

Tuần đầu thống nhất yêu cầu. Ba tuần tiếp lần lượt xây dựng kết nối, thuật toán tải và phục hồi. Hai tuần cuối dành cho tích hợp, đo kiểm và tập bảo vệ. Đây là kế hoạch tương đối của nhóm.

**Chỉ hình** — Đọc theo đường chéo từ tuần 1 đến tuần 6.

**Chuyển lời** — Điểm xuất phát là rủi ro khi chỉ có một nguồn.

## 05. Khi nguồn duy nhất ngắt kết nối

**Trần Văn Toàn · 16 giây**

Giả sử A đang gửi tệp cho R rồi rời mạng. Kết nối cũ kết thúc. Nếu R chỉ nhớ tên tệp và số byte, làm sao biết phần nào còn dùng được?

**Chỉ hình** — Đường truyền ngắt và phần tệp còn thiếu.

**Chuyển lời** — Nhóm em chia bài toán thành bốn chức năng.

## 06. Mục tiêu của LAN Transfer

**Trần Văn Toàn · 17 giây**

R cần tìm được các bản sao, lấy từng khối từ nhiều nguồn và kiểm tra nội dung. Sau khi khởi động lại, R phải nhận ra các khối còn tốt để chỉ tải phần thiếu.

**Chỉ hình** — Lần lượt bốn biểu tượng từ trái sang phải.

**Chuyển lời** — Người dùng theo dõi các bước này trên Web.

## 07. Từ phác thảo đến giao diện Web

**Trần Văn Toàn · 19 giây**

AI hỗ trợ phác thảo cách bố trí giao diện. Đây là ảnh ứng dụng thật. Người dùng xem số nguồn, trạng thái và log tại máy nhận. Java thực hiện truyền tệp và kiểm tra hash theo quy tắc xác định.

**Chỉ hình** — Tên LAN Transfer, cổng 8083 và bảng quan sát.

**Chuyển lời** — Em mời Huy giới thiệu công nghệ phía sau giao diện.

## 08. Công nghệ sử dụng

**Dương Gia Huy · 24 giây**

Maven quản lý quá trình xây dựng ứng dụng Java. Nhóm dùng NetBeans để chuẩn bị demo. Trình duyệt hiển thị HTML, CSS và JavaScript. UDP hỗ trợ tìm nguồn, HTTP chạy trên TCP để chuyển dữ liệu. Wireshark giúp đối chiếu hành vi mạng với mã ứng dụng.

**Chỉ hình** — Tách công cụ phát triển, lớp Web và giao thức.

**Chuyển lời** — Em mời Toàn chỉ rõ bên nào mở kết nối.

## 09. Hai nguồn A, B và máy nhận R

**Trần Văn Toàn · 29 giây**

Cả ba node chạy cùng mã LanNode và có kho riêng. R hỏi địa chỉ bằng UDP rồi gửi yêu cầu HTTP đến từng nguồn. A và B trả phần dữ liệu được yêu cầu về R. Trình duyệt chỉ điều khiển R. Trong demo này, ba tiến trình dùng ba cổng trên cùng một laptop.

**Chỉ hình** — Theo mũi tên đi lên khi hỏi và đi xuống khi trả dữ liệu. Chỉ riêng nhánh UDP.

**Chuyển lời** — Huy sẽ lần theo đường đi của một khối từ lúc tìm nguồn.

## 10. Từ tìm nguồn đến ghép tệp

**Dương Gia Huy · 28 giây**

Sau khi tìm địa chỉ, R hỏi danh mục và lấy manifest cho đúng ID. Với rarest-first, R còn hỏi bitmap để biết ai đang có khối nào. Sau mỗi lần tải, R kiểm tra kích thước và hash. Khi đủ khối, R ghép theo chỉ số rồi băm lại toàn tệp.

**Chỉ hình** — Bước 3 phụ thuộc chế độ lập lịch. Bước 5 lặp cho từng khối.

**Chuyển lời** — Ta xem hai gói UDP đầu tiên.

## 11. Tìm nguồn bằng UDP

**Dương Gia Huy · 34 giây**

R gửi LANFILE-DISCOVER/1 kèm nonce. Nguồn trả LANFILE-NODE/1 với cùng nonce, cổng và định danh. Ở đây địa chỉ đều là loopback nên em nhìn chiều cổng. Hai yêu cầu tạo ra bốn phản hồi. PeerDiscovery.find gộp các phản hồi trùng và giữ hai node. Phản hồi chưa chứng minh node có tệp cần tải.

**Chỉ hình** — Ảnh 01a chọn frame 1, ảnh 01 chọn frame 3. So cổng 60180 và 19381.

**Chuyển lời** — Từ đây chuyển sang bản thu M, dùng TCP để hỏi tệp.

[Ảnh 01a](images/wireshark-v5/01a.png) · [Ảnh 01](images/wireshark-v5/01.png)

## 12. Bắt tay ba bước TCP

**Dương Gia Huy · 31 giây**

Trong luồng 0, R dùng cổng tạm 58744 để mở kết nối tới A ở 19481. R gửi SYN, A trả SYN và ACK, R xác nhận bằng ACK. SYN chiếm một số thứ tự nên Ack tương đối ở phản hồi là 1. Hệ điều hành xử lý bắt tay trước khi HTTP gửi GET.

**Chỉ hình** — Chỉ ba chiều mũi tên và frame 4 sau ACK.

**Chuyển lời** — Em phóng to nội dung yêu cầu đầu tiên.

[Ảnh 02](images/wireshark-v5/02.png)

## 13. Yêu cầu và phản hồi HTTP

**Dương Gia Huy · 28 giây**

Ở frame 4, GET cho biết thao tác đọc và đường dẫn /peer/index chọn danh mục. LanNode.handlePeer trả danh sách ID đang công bố. Frame 8 có HTTP 200 OK cho lần hỏi này. R vẫn cần tải manifest và các khối trước khi kết luận tệp hoàn chỉnh.

**Chỉ hình** — Đối chiếu dòng GET với dòng trạng thái trả về.

**Chuyển lời** — ID đưa ta tới hai mô tả khác nhau.

[Ảnh 03](images/wireshark-v5/03.png)

## 14. Manifest và bitmap khối sẵn có

**Dương Gia Huy · 35 giây**

Manifest mô tả kích thước và hash mong đợi của từng khối. R so ID với yêu cầu. Availability lại mô tả nguồn đang có những khối nào. Chuỗi Base64 /w8= giải mã thành FF và 0F. BitSet đọc mười hai bit đầu đều bật. Nếu nguồn ngắt ngay sau đó, việc tải vẫn có thể thất bại.

**Chỉ hình** — Chỉ hai đường dẫn, dòng /w8= và số 12 phía trên bitmap.

**Chuyển lời** — Em mời Tú giải thích cách tách tệp thành khối.

[Ảnh 04](images/wireshark-v5/04.png) · [Ảnh 05](images/wireshark-v5/05.png) · [Ảnh 05b](images/wireshark-v5/05b.png)

## 15. Chia và ghép tệp 12 MiB

**Nguyễn Chí Tú · 31 giây**

Mỗi khối ứng dụng ở lượt M dài 1.048.576 byte. Tệp 12 MiB có chỉ số từ 0 tới 11. Khối 0 đi qua 26 đoạn TCP. Wireshark trình bày kết quả tái lắp ở frame 204 chỉ dài 52 byte. R kiểm tra từng khối rồi ghép theo chỉ số và so SHA-256 toàn tệp.

**Chỉ hình** — Chỉ 12 ô, phản hồi 204 và Content-Length ở ảnh chi tiết.

**Chuyển lời** — Vậy R nên hỏi khối nào và hỏi nguồn nào trước?

[Ảnh 06](images/wireshark-v5/06.png) · [Ảnh 06b](images/wireshark-v5/06b.png)

## 16. Hai cách lập lịch tải

**Nguyễn Chí Tú · 36 giây**

Ở chế độ round-robin, mỗi khối xoay thứ tự nguồn theo chỉ số và vòng thử. Rarest-first hỏi bitmap rồi ưu tiên khối có ít bản sao đã biết. Nếu chỉ A có khối 2 còn cả hai có khối 3, R ưu tiên khối 2. Với mỗi chỉ số, ChunkPlanner.candidates vẫn xoay các nguồn phù hợp và xếp nguồn chưa rõ sau cùng. DownloadJob xử lý tối đa bốn tác vụ lấy khối mỗi đợt.

**Chỉ hình** — Đối chiếu câu hỏi chọn nguồn với câu hỏi chọn khối.

**Chuyển lời** — Ta cần xem mỗi nguồn thực sự cấp bao nhiêu dữ liệu.

## 17. Hai nguồn cùng cấp dữ liệu

**Nguyễn Chí Tú · 32 giây**

Lượt M dùng rarest-first. Yêu cầu tới A kéo dài từ frame 50 đến 204. Khoảng 61 đến 154 của B nằm bên trong khoảng đó. Ảnh GET chỉ thể hiện yêu cầu. Ghép phản hồi và bảng chunks.csv với hash hợp lệ, nhóm xác nhận mỗi nguồn cấp sáu khối, tương ứng sáu MiB.

**Chỉ hình** — Chỉ hai cổng đích và hai nửa biểu đồ. Đơn vị là MiB.

**Chuyển lời** — Sang lượt F, nhóm chủ động dừng A.

[Ảnh 07](images/wireshark-v5/07.png)

## 18. B tiếp tục cấp khối khi A dừng

**Nguyễn Chí Tú · 28 giây**

Lượt F dùng round-robin. Nhật ký ghi A dừng lúc 11 giờ 13 phút 05 giây. Sau các lỗi liên quan cổng A, R gửi GET 287 tới B và nhận phản hồi 357 cho khối 5. fetchObserved cho phép thử nguồn tiếp theo sau lỗi. Một RST riêng lẻ chưa đủ xác định nguyên nhân.

**Chỉ hình** — Đọc cổng 19481, sau đó cặp frame 287 và 357.

**Chuyển lời** — Em mời Vũ giải thích điều gì xảy ra khi B cũng ngắt.

[Ảnh 08](images/wireshark-v5/08.png)

## 19. WAITING và cơ chế thử lại

**Nguyễn Dương Trường Vũ · 29 giây**

Khi cả hai nguồn ngừng phục vụ, các lần mở kết nối gặp RST. Nhật ký R ghi sáu khối hợp lệ và số lần thử lại tăng từ 9 lên 17. Sau một vòng không tiến triển, DownloadJob.run chờ khoảng hai giây rồi thử lại. Thời gian phát hiện lỗi còn phụ thuộc timeout.

**Chỉ hình** — Chỉ hai đợt SYN và RST. Phân biệt retry ứng dụng với TCP truyền lại.

**Chuyển lời** — Tiếp theo nhóm bật lại B, giữ nguyên R.

[Ảnh 09](images/wireshark-v5/09.png)

## 20. R tự tải tiếp khi B trở lại

**Nguyễn Dương Trường Vũ · 25 giây**

B khởi động lại lúc 11 giờ 13 phút 19 giây. R vẫn chạy nên vòng thử kế tiếp có thể lấy khối 8 từ B. Frame 424 là yêu cầu, frame 551 là phản hồi. Sau khi kiểm tra và ghi, tiến độ tăng từ sáu lên bảy khối.

**Chỉ hình** — Chỉ index=8 trong URI và số khối trước, sau.

**Chuyển lời** — Bây giờ nhóm thử dừng chính máy nhận.

[Ảnh 10](images/wireshark-v5/10.png) · [Ảnh 10b](images/wireshark-v5/10b.png)

## 21. Mở lại phiên từ checkpoint

**Nguyễn Dương Trường Vũ · 34 giây**

Khi mở lại đúng thư mục, R đọc manifest, danh sách nguồn và thống kê. validateSaved kiểm kích thước và băm lại từng khối trên đĩa. Bảy khối còn đúng gồm 0 tới 5 và 8. R ở PAUSED. Sau khi nhấn Tiếp tục, chỉ năm chỉ số còn thiếu được yêu cầu. Ảnh cho thấy GET khối 11 và liên kết tới phản hồi 794.

**Chỉ hình** — Đếm bảy ô xanh và năm ô vàng. Đối chiếu timeline.csv với journal.csv.

**Chuyển lời** — Em mời Tú đặt hai lượt thử cạnh nhau.

[Ảnh 11](images/wireshark-v5/11.png) · [Ảnh 11b](images/wireshark-v5/11b.png)

## 22. Kết quả hai lượt truyền 12 MiB

**Nguyễn Chí Tú · 30 giây**

Ở lượt ổn định, A và B chia đều số khối. Lượt gây lỗi có 17 GET nhưng chỉ 12 khối được công nhận, trong đó B cấp mười. Hai tệp đều khớp SHA-256. Thời gian hoạt động khác nhau vì giới hạn tốc độ và kịch bản lỗi cũng khác. Chưa thể xếp hạng thuật toán.

**Chỉ hình** — Chỉ hai mức KiB/s, thời gian và hash đầu ra.

**Chuyển lời** — Em mời Vũ phân tích người quan sát có thể đọc được gì trên mạng.

## 23. HTTP và HTTPS trên đường truyền

**Nguyễn Dương Trường Vũ · 27 giây**

Bài đối chứng dùng tệp 4.194.323 byte. HTTP để lộ phương thức và đường dẫn. Với HTTPS, người quan sát vẫn thấy thời điểm, cổng và độ dài nhưng không đọc trực tiếp nội dung HTTP. Một bản ghi Application Data có thể mang thông điệp bắt tay được bảo vệ.

**Chỉ hình** — So GET /peer/chunk với Application Data ở ảnh bên phải.

**Chuyển lời** — Muốn biết phiên bản TLS, ta xem ServerHello.

[Ảnh 12](images/wireshark-v5/12.png) · [Ảnh 14](images/wireshark-v5/14.png)

## 24. Máy chủ chọn TLS 1.3

**Nguyễn Dương Trường Vũ · 29 giây**

ClientHello ở frame 4 đề xuất các tham số. Trong ServerHello ở frame 6, phần mở rộng supported_versions chọn 0x0304, tức TLS 1.3. Trường tương thích 0x0303 dễ gây nhầm. Bộ mã được chọn là TLS_AES_256_GCM_SHA384. Vẫn còn các bước xác thực trước khi kết thúc bắt tay.

**Chỉ hình** — Chỉ phiên bản và bộ mã ở phần chi tiết.

**Chuyển lời** — Điều này đặc biệt quan trọng khi kiểm tra mTLS.

[Ảnh 13](images/wireshark-v5/13.png) · [Ảnh 13b](images/wireshark-v5/13b.png)

## 25. Xác thực hai chiều với mTLS

**Nguyễn Dương Trường Vũ · 36 giây**

Ở chế độ mTLS, máy chủ yêu cầu thêm chứng thư máy khách. Hai phép thử đều có ServerHello. Nhật ký client cho thấy trường hợp thiếu chứng thư không nhận được phản hồi HTTP, còn client hợp lệ nhận 200. Luồng 2 bắt đầu phiên truyền Java riêng. Bảng tổng hợp cho biết toàn phiên tải đủ năm khối trong 2.199 mili giây và hash khớp. Không gán kết quả toàn phiên cho một luồng.

**Chỉ hình** — So ảnh 15, 16 với kết quả phía client, rồi chỉ ảnh 17.

**Chuyển lời** — Em mời Toàn điều phối phần demo.

[Ảnh 15](images/wireshark-v5/15.png) · [Ảnh 16](images/wireshark-v5/16.png) · [Ảnh 17](images/wireshark-v5/17.png)

## 26. Demo trên một laptop

**Trần Văn Toàn · 17 giây**

Em mở hai nguồn và máy nhận. Ta sẽ quan sát số khối từng nguồn, dừng lần lượt A và B rồi mở lại B và R. Tệp demo là 128 MiB, khác hai bài đo vừa xem.

**Chỉ hình** — Tạm dừng đồng hồ để demo. Nếu dùng ảnh lưu, thông báo rõ với lớp.

**Chuyển lời** — Em mời Tú đánh giá phạm vi kết quả.

## 27. Giới hạn và bước thử tiếp theo

**Nguyễn Chí Tú · 23 giây**

Nhóm đã quan sát hai nguồn cùng cấp dữ liệu và phục hồi phiên trên một laptop. Loopback không phản ánh nhiễu Wi-Fi hoặc độ trễ giữa máy thật. Bước tiếp là đo lặp trên ba máy LAN với cùng tệp, giới hạn và điều kiện lỗi.

**Chỉ hình** — Chỉ kết quả đã kiểm tra và kế hoạch thử ba máy.

**Chuyển lời** — Em mời Toàn kết luận.

## 28. Kết luận và cảm ơn

**Trần Văn Toàn · 14 giây**

Trong lượt thử, R giữ được bảy khối đúng và chỉ tải thêm năm khối sau khi mở lại. Nhóm em cảm ơn thầy cô và các bạn. Chúng em xin mời câu hỏi.

**Chỉ hình** — Nhấn mạnh bảy khối được giữ và năm khối tải tiếp.

**Chuyển lời** — Mời giảng viên đặt câu hỏi và chuyển cho thành viên phụ trách.
