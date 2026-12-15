# Nguyễn Chí Tú · Ôn tập bảo vệ

[Slide 13–19](../slides/BAO_CAO_GIUA_KY_V6.pdf) · [Kịch bản chung](../KICH_BAN_THUYET_TRINH_V6.md) · [Trách nhiệm](../PHAN_CONG_NHOM.md)

## 1. Nhiệm vụ

Chia và ghép chunk, tải đa nguồn bằng nhiều luồng, áp dụng round-robin và rarest-first, kiểm tra SHA-256, kiểm thử hiệu năng và viết báo cáo Word.

Đây là phân công của trưởng nhóm. Mỗi người chịu trách nhiệm 25% khối lượng dự kiến. Tỷ lệ này không phản ánh số commit, mức hoàn thành hay lịch sử đóng góp.

## 2. Từ khái niệm đến cơ chế

Chunk là một đoạn tệp có chỉ số, khác với đoạn TCP. Nhiều tác vụ có thể lấy các chỉ số độc lập, nhưng kết quả phải được ghép đúng thứ tự. Round-robin xoay nguồn thử trước. Rarest-first ưu tiên khối ít nơi có, rồi vẫn cần chọn nguồn. Mục tiêu giảm nguy cơ thiếu khối hiếm có thể phải trả thêm chi phí hỏi bitmap.

## 3. Các tệp Java cần học

1. [Manifest.java](../../src/main/java/vn/doan/laptrinhmang/Manifest.java)
2. [DownloadJob.java](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java)
3. [ChunkPlanner.java](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java)
4. [Benchmark.java](../../src/main/java/vn/doan/laptrinhmang/Benchmark.java)

## 4. Lớp và phương thức trọng tâm

- **Manifest** · `create`
- **DownloadJob** · `run`, `fetchObserved`, `assemble`
- **ChunkPlanner** · `order`, `candidates`
- **Benchmark** · `trial`

## 5. Đọc mã theo từng khối

Mở liên kết để xem đúng đoạn mã. Trước khi đọc lời giải, hãy dự đoán đầu ra và điều gì xảy ra nếu một nguồn ngắt.

### [Manifest.create · dòng 38–55](../../src/main/java/vn/doan/laptrinhmang/Manifest.java#L38-L55)

Đọc từng khối, băm riêng rồi cập nhật bộ băm toàn tệp bằng chính byte gốc. So kích thước và thời điểm sửa trước và sau khi đọc để phát hiện tệp thay đổi. length lấy phần nhỏ hơn giữa kích thước chuẩn và số byte còn lại.

### [DownloadJob.run · dòng 179–205](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L179-L205)

Kiểm tra lại đĩa rồi gom các chỉ số thiếu. Nếu danh sách rỗng, chuyển sang ghép. Nếu còn, chọn planner và tạo từng đợt tối đa bốn Callable. invokeAll chờ cả đợt rồi mới ghi checkpoint.

### [ChunkPlanner.order · dòng 39–46](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java#L39-L46)

Đếm nguồn xác nhận có khối. Nếu biết hết nguồn, bỏ qua khối chưa nơi nào có trong vòng hiện tại. Nếu có nguồn chưa rõ, giữ khối có 0 bản đã biết ở cuối. Phá hòa bằng chỉ số tăng dần.

### [ChunkPlanner.candidates · dòng 46–56](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java#L46-L56)

Tách nguồn biết có khối và nguồn chưa rõ. Xoay từng danh sách theo index cộng round rồi nối nhóm chưa rõ sau cùng. Với A, B ở vòng 0, chỉ số 0 thử A trước và 1 thử B trước.

### [DownloadJob.fetchObserved · dòng 235–271](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L235-L271)

Đọc dữ liệu theo chỉ số. Nếu độ dài hoặc SHA-256 sai, ghi lỗi và chuyển sang ứng viên tiếp. Chỉ sau khi ghi thành công mới đánh dấu done và cộng số byte, số khối của nguồn.

### [DownloadJob.assemble · dòng 272–291](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java#L272-L291)

Ghép vào tệp tạm theo chỉ số tăng dần. Kiểm tra kích thước và hash toàn tệp. Khi tệp đích đã tồn tại với nội dung khác, báo lỗi. Khi hợp lệ mới đặt COMPLETED.

### [Benchmark.trial · dòng 71–89](../../src/main/java/vn/doan/laptrinhmang/Benchmark.java#L71-L89)

Chọn A, B hoặc cả hai, tạo kho riêng, đặt mức giới hạn và thuật toán rồi bắt đầu đo. Theo dõi cả trạng thái và cờ running. Khi so sánh, giữ cùng tệp, tốc độ đặt và điều kiện mạng.

## 6. Luồng thực tế

Trong M, yêu cầu A từ frame 50 tới 204 bao trùm khoảng 61–154 của B. Mỗi bên cấp sáu khối. Trong F, A dừng, B cấp khối 5, sau đó cả hai ngắt. B trở lại cấp khối 8. Khi mở lại R, năm chỉ số thiếu được tải nốt. F mất 47,671 giây hoạt động so với 8,969 giây của M.

## 7. Đọc ảnh Wireshark

Mở ảnh ở kích thước gốc. Đối chiếu [hướng dẫn](../GIAI_THICH_17_ANH_WIRESHARK.md), [bảng khối](../wireshark/chunks.csv), [diễn biến F](../wireshark/timeline.csv) và [kết quả TLS](../wireshark/tls15_summary.csv). Mỗi số frame chỉ có nghĩa trong bản thu tương ứng.

**Hình B06    Một khối qua nhiều đoạn TCP    •    frame 204**

[06](../images/wireshark-v5/06.png) · [06b](../images/wireshark-v5/06b.png)

B06   •   Frame cuối chỉ dài 52 byte. Đọc Content-Length sau khi ghép.

**Hình B07    Hai nguồn cùng truyền    •    frame 61**

[07](../images/wireshark-v5/07.png)

B07   •   Đối chiếu chunks.csv xác nhận mỗi nguồn cấp 6 khối hợp lệ.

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

## 8. Thực hành demo

Chuẩn bị theo [hướng dẫn NetBeans](../DEMO_NETBEANS_V4.md). Các bước sau là kịch bản luyện tập trên một laptop.

1. Chọn cùng ID ở A và B, đặt R ở round-robin, 1024 KiB/s. Tải tệp demo 128 MiB. Mở lưới khối và xem số khối từng nguồn.
2. Đợi cả hai số tăng rồi phối hợp với Toàn dừng A. Chỉ ra khác biệt giữa số yêu cầu và khối đã xác minh.
3. Dùng bảng khối của lượt M để chỉ hai khoảng giao nhau. Mở timeline của F và tính phần bù của tập 0–5, 8 trước khi xem B11.
4. Đợi tệp demo hoàn thành và so hash với nguồn. Nếu chưa xong, chỉ báo tiến độ thực tế. Không dùng số M làm thời gian demo.

## 9. Lời thoại từng slide

### Slide 13 · Hai nguồn cùng trả dữ liệu

**Nguyễn Chí Tú • 30 giây**

Ảnh chỉ lọc yêu cầu. Em nhìn cột Destination Port để phân biệt 19481 và 19482, rồi ghép phản hồi theo CSV. B bắt đầu và kết thúc trong khi yêu cầu A vẫn còn, nên hai khoảng thời gian giao nhau. Trong lượt ổn định, bảng kiểm tra ghi nhận sáu khối từ A và sáu từ B.

**Điểm nhấn** — B07   •   Đối chiếu chunks.csv xác nhận mỗi nguồn cấp 6 khối hợp lệ.

[Mở ảnh 07](../images/wireshark-v5/07.png)

### Slide 14 · Cách R chọn khối và nguồn

**Nguyễn Chí Tú • 30 giây**

Hai chiến lược trả lời hai câu hỏi khác nhau. Khối nào nên ưu tiên và thử máy nào trước? Khi hai nguồn đều có mọi khối, kết quả chia đều chưa nói lên lợi thế của rarest-first. Ví dụ, nếu chỉ A còn khối 2 nhưng cả hai đều có khối 3, rarest-first ưu tiên khối 2.

**Điểm nhấn** — ChunkPlanner.order chọn thứ tự khối, candidates xếp các nguồn.

### Slide 15 · A dừng, B trả khối 5

**Nguyễn Chí Tú • 22 giây**

Các dòng đỏ có cổng 19481. Đối chiếu mốc dừng A với yêu cầu sang B và số khối hợp lệ tăng. Trong fetchObserved, R có thể đổi nguồn cho cùng chỉ số.

**Điểm nhấn** — B08   •   Nhật ký ghi dừng A lúc 11:13:05. RST riêng lẻ không đủ kết luận.

[Mở ảnh 08](../images/wireshark-v5/08.png)

### Slide 16 · Khi cả hai nguồn cùng ngắt

**Nguyễn Chí Tú • 23 giây**

Em chỉ hai đợt SYN và RST cách nhau khoảng hai giây. Trong timeline.csv, số khối đứng yên. Bộ đếm retry do ứng dụng quản lý, khác việc TCP truyền lại một đoạn.

**Điểm nhấn** — B09   •   WAITING được ghi tại R. Trên mạng chỉ thấy các lần kết nối.

[Mở ảnh 09](../images/wireshark-v5/09.png)

### Slide 17 · B trở lại, R nhận thêm khối 8

**Nguyễn Chí Tú • 22 giây**

B khởi động lúc 11 giờ 13 phút 19 giây. Ở phần chi tiết, Request URI cho thấy index bằng 8. Sau khi xác minh, R đạt bảy khối. Bây giờ em mới tạm dừng R để kiểm tra checkpoint.

**Điểm nhấn** — B10   •   R vẫn đang chạy nên tự thử lại khi B sẵn sàng.

[Mở ảnh 10](../images/wireshark-v5/10.png) · [Mở ảnh 10b](../images/wireshark-v5/10b.png)

### Slide 18 · R chỉ cần tải năm khối còn thiếu

**Nguyễn Chí Tú • 28 giây**

R đọc checkpoint và validateSaved kiểm lại dữ liệu trên đĩa. Ở frame 758, chỉ số 11 có phản hồi 794. Em so tập chỉ số từ bảng yêu cầu với nhật ký thay vì dựa riêng vào ảnh đã lọc.

**Điểm nhấn** — B11   •   R mở lại ở PAUSED. Người dùng nhấn Tiếp tục.

[Mở ảnh 11](../images/wireshark-v5/11.png) · [Mở ảnh 11b](../images/wireshark-v5/11b.png)

### Slide 19 · Hai lượt 12 MiB cùng khớp SHA-256

**Nguyễn Chí Tú • 25 giây**

Hai lượt cùng khớp hash nguồn. Đó là bằng chứng về nội dung trong phạm vi đối chiếu. Em không xếp hạng hai thuật toán theo thời gian này và không coi SHA-256 là mã hóa. Hash giúp kiểm tra nội dung. Để xem người quan sát đọc được gì trên đường truyền, em xin chuyển lời cho Vũ.

**Điểm nhấn** — Thời gian hoạt động khác nhau do cả tốc độ đặt trước và tình huống lỗi.

## 10. 15 câu phản biện và đáp án

1. **Một MiB bằng bao nhiêu byte?** 1.048.576 byte, tức 2 mũ 20.
2. **Tệp 4.194.323 byte có mấy khối?** Bốn khối đủ và một khối 19 byte.
3. **Tệp 12 MiB có chỉ số 12 không?** Không. Các chỉ số chạy từ 0 đến 11.
4. **Có băm chuỗi các hash khối để lấy ID không?** Manifest.create cập nhật bộ băm toàn tệp bằng byte gốc.
5. **Vì sao băm hai cấp?** Hash khối cô lập lỗi để tải lại. Hash toàn tệp kiểm tra kết quả ghép.
6. **Round-robin có bảo đảm mỗi bên đúng một nửa?** Nó xoay thứ tự thử. Lỗi và độ sẵn có có thể làm lệch số khối.
7. **Rarest-first ưu tiên gì?** Khối có ít nguồn xác nhận nhất trong các khối có bản sao đã biết.
8. **Hai khối hiếm như nhau thì sao?** order ưu tiên chỉ số nhỏ hơn.
9. **Không có bitmap có bị loại?** Nguồn chưa rõ được thử sau nguồn biết có khối.
10. **invokeAll có bất lợi gì?** Một tác vụ chậm có thể khiến cả đợt chờ trước khi chuyển đợt.
11. **Khối đến sai thứ tự có sao không?** Mỗi khối lưu theo chỉ số. assemble đọc theo chỉ số tăng dần.
12. **Làm sao chứng minh hai nguồn cùng cấp?** Ghép cổng và khoảng GET với phản hồi, nguồn ghi nhận và hash trong bảng khối.
13. **Vì sao 17 GET chỉ tạo 12 khối hợp lệ?** Lượt F có yêu cầu lỗi và thử lại. Chỉ số khối đã xác minh mới tính vào tiến độ.
14. **Sau khi mở R còn thiếu gì ở lượt F?** Bảy khối 0–5 và 8 đã lưu. Phần bù là 6, 7, 9, 10 và 11.
15. **Có thể kết luận thuật toán nào nhanh hơn từ M và F?** Không. M đặt 1536 KiB/s, F đặt 384 KiB/s và có sự cố. Cần lặp cùng điều kiện.

## 11. Những lỗi cần tránh

- Đồng nhất đợt bốn tác vụ với bốn kết nối cố định.
- Gọi SHA-256 là mã hóa.
- Xếp hạng hai thuật toán từ hai cấu hình khác nhau.

## 12. Tự đánh giá trước khi bảo vệ

- [ ] Giải thích được Manifest và lần theo một nhánh lỗi trong mã.
- [ ] Chỉ đúng frame, đọc được trường cần thiết và nêu điều ảnh chưa chứng minh.
- [ ] Tự trả lời đủ 15 câu trước khi đối chiếu đáp án.
- [ ] Thử thao tác demo và chuẩn bị ảnh nếu phiên trực tiếp gặp lỗi.
- [ ] Nói trong ba phút, gồm thời gian chỉ ảnh và chuyển lời, ngoài thời gian demo.
