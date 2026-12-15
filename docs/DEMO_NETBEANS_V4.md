# Demo trên một laptop • NetBeans 22

## Trước giờ báo cáo

- [ ] Cắm nguồn, thử máy chiếu, chuẩn bị [ảnh ứng dụng](images/demo/) và [bản thu](wireshark/CHECKLIST_17_ANH.md) ngoại tuyến.
- [ ] Mở PowerShell tại project. Chạy ./demo-control.ps1 Status và kiểm tra TCP lẫn UDP theo [hướng dẫn](HUONG_DAN_NETBEANS_CHI_TIET.md). Nếu bận, dùng phiên có sẵn khi đúng chủ sở hữu. Không chạy chồng, không Clean khi JAR đang dùng.
- [ ] Khi cổng trống, mở thư mục có pom.xml qua File → Open Project. Chọn JDK 21/22. Clean and Build trước khi chạy. Dùng ./prepare-netbeans-demo.ps1 cho bộ mới. Nếu đã có dữ liệu thì kiểm tra hai hash và phiên R trước, giữ nguyên dữ liệu. Dùng tệp có ID mới nếu phiên đã hoàn tất.
- [ ] Sau khi bật lại laptop, kiểm tra lại cổng, mở đúng project và chạy lại từng profile. Dùng thư mục cũ để phục hồi. Không giả định dịch vụ tự bật.

## Thao tác và lời nói

| Bước | Thao tác và dấu hiệu cần thấy | Lời trình bày |
|---|---|---|
|1|Chọn Run Source A, Run Source B, Run Receiver R lần lượt, mỗi lần Run Project (F6). Đọc Output và mở http://127.0.0.1:8081 rồi 8082, 8083 ở ba tab.|Ba JVM dùng data-netbeans-A, -B và -R riêng. R là máy nhận.|
|2|R → Tìm node, dải 8081-8082. Nếu thiếu, nhập hai URL mỗi dòng một nguồn, Lưu nguồn.|UDP giúp tìm địa chỉ, chưa chứng minh nguồn có tệp.|
|3|A và B xem shared đã tự công bố chưa. Nếu cần dán đường dẫn bản tương ứng và bấm Công bố tệp. Làm mới danh mục ở R, tìm cùng ID có hai nguồn.|Cùng SHA-256 mới là căn cứ gộp.|
|4|Ở R đặt 1024 KiB/s, round-robin, lưu rồi tải tệp 128 MiB.|Giới hạn tổng giúp quan sát từng đợt.|
|5|Mở lưới khối, tốc độ và đóng góp. Chờ cả hai số khối tăng.|Hai URL có khối hợp lệ chứng minh A và B đều cấp dữ liệu.|
|6|Dừng riêng phiên A bằng Stop trong Output đã đối chiếu 8081.|Kết nối đang đọc có thể mất thời gian mới báo lỗi.|
|7|Xem nhật ký R và số khối B tăng. Nếu thiếu lỗi, xem bản thu F.|B có thể cấp khối A chưa gửi xong.|
|8|Dừng đúng phiên B khi còn nhiều khối thiếu.|Các yêu cầu đang chạy có thể còn hoàn tất.|
|9|Đợi WAITING, ghi số khối và xem retry.|R giữ khối đúng, chờ rồi thử lại.|
|10|Chạy lại B đúng profile, đợi số khối tăng.|R còn chạy nên tự thử lại.|
|11|Khi chưa xong, dừng R rồi chạy lại cùng thư mục và tải lại trang.|R đọc checkpoint và băm lại khối trên đĩa.|
|12|Xem PAUSED, nhấn Tiếp tục và bật lại A.|Chỉ những chỉ số thiếu hoặc hỏng mới cần tải.|
|13|Đợi COMPLETED. Chạy Get-FileHash -Algorithm SHA256 với đường dẫn nguồn và lặp lại cho bản nhận. So đủ 64 ký tự.|Hash cuối kiểm tra cả thứ tự ghép. Nếu lệch, giữ hiện trạng và dừng kết luận.|
|14|Dùng bản thu đã lưu, mục 13–17 trong checklist, đối chiếu kết quả client ở [CSV](wireshark/tls15_summary.csv).|Phiên đang demo là HTTP. Hai phép thử mTLS riêng cho kết quả khác nhau dù đều có ServerHello.|
|15|Chạy ./open-wireshark-demo.ps1 -Shot 7 rồi chọn thêm số theo checklist. Kiểm tra tên bản thu và frame trước khi chiếu.|Em đối chiếu khối, cổng và luồng TCP với nhật ký thay vì suy trạng thái đĩa từ gói.|

## Phân bổ thời gian

- **5 phút** • Chuẩn bị JVM sẵn. 0–1 phút tìm và tải. 1–2 phút ngắt A rồi B. 2–3 phút phục hồi B và R. 3–4 phút kiểm hash. 4–5 phút chiếu bản thu. Nếu chưa xong dùng ảnh lần trước và nói rõ. Riêng 128 MiB ở 1024 KiB/s cần khoảng 128 giây truyền.
- **10 phút** • 0–2 mở ba node, 2–4 tìm và tải, 4–6 ngắt lần lượt, 6–8 phục hồi và so hash, 8–10 phân tích TCP và TLS.
- **15 phút** • 0–3 giới thiệu Main và khởi động, 3–5 UDP và manifest, 5–7 tải và ngắt, 7–10 WAITING và restart, 10–12 xác minh, 12–15 so hai bản thu và hỏi đáp.

## Dự phòng

A ưu tiên ba phiên IDE để chỉ code. Nếu IDE đòi dừng phiên trước, hủy thao tác. B dùng R trong IDE và hai cửa sổ riêng chạy ./run.ps1 -Bind 127.0.0.1 -Port 8081 -Data data-netbeans-A và tương tự 8082 với data-netbeans-B. Ctrl+C chỉ tại terminal của nguồn cần ngắt. C dùng ./demo-control.ps1 Status rồi Start nếu trống, StopA, StopB, StartB, RestartR, StartA và Stop khi xong. C dễ kiểm soát nhưng dùng bộ dữ liệu khác. Chỉ chuyển phương án khi chính bạn đã giải phóng đúng phiên demo. Nếu máy chiếu hoặc IDE lỗi dùng [ảnh thật](images/demo/) và CSV, giới thiệu là kết quả đã lưu.
