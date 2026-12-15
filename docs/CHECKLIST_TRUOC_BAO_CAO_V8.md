# Nhóm 1 · Kiểm tra trước buổi báo cáo

Đánh dấu sau khi thử trên máy dùng để trình bày. [Kịch bản demo](KICH_BAN_DEMO_V8.md) có lệnh, cổng, dấu hiệu cần thấy và phương án thay thế.

## Trước buổi tập

- [ ] Có bản cục bộ PowerPoint V8, PDF 28 trang, ảnh tổng quan và kịch bản Word/PDF 15 trang. Không phụ thuộc kết nối GitHub để mở bài.
- [ ] Toàn tập slide 1–9 trong 161 giây, slide 28 trong 19 giây. Huy tập 10–15, Tú tập 16–21, Vũ tập 22–27, mỗi bạn 180 giây.
- [ ] Bấm giờ 12 phút. Tập chuyển người sau 9, 15, 21 và 27. Ở slide 26 Toàn thao tác, Vũ nói. Tách thời gian thao tác khỏi đồng hồ phần nói.
- [ ] Java báo JDK 21 trở lên, JAR sẵn sàng, ổ đĩa đủ chỗ. Kiểm tra cả TCP và UDP, không dừng tiến trình lạ.
- [ ] Chạy thử SmokeTest rồi tạo phiên riêng. Xác nhận A, B, R đúng ba cổng và hai nguồn cùng chia sẻ tệp 128 MiB.
- [ ] Trong NetBeans, kiểm tra JDK, dự án Maven và profile A/B/R. Chỉ thử F6 khi cổng tương ứng trống. Nếu IDE yêu cầu dừng phiên đang chạy, hủy và dùng CLI. Không gọi kiểm tra CLI là kết quả F6.
- [ ] Mở Wireshark nếu dùng trực tiếp, thử phóng to Packet Details. Chuẩn bị [ảnh minh chứng](GIAI_THICH_17_ANH_WIRESHARK.md) nếu không có quyền bắt gói. Chỉ trình chiếu vùng đã rà soát.

## Tại phòng, trước giờ chiếu

- [ ] Cắm nguồn và cáp. Chọn đúng màn hình trình chiếu 16:9, giữ Speaker Notes trên màn hình người nói. Tắt thông báo cá nhân.
- [ ] Mở PowerPoint bằng ứng dụng desktop, xem logo, footer, Arial có dấu. Đứng cuối phòng đọc thử bitmap slide 14, cổng slide 17, phiên bản TLS slide 24 và kết quả client slide 25.
- [ ] Chạy slide 10. Sáu lần bấm hiện sáu bước, lần thứ bảy sang slide 11. PDF dự phòng hiện sẵn mọi bước.
- [ ] Mở ba tab theo cổng của phiên thật, chọn R. Kiểm tra round-robin và 1024 KiB/s trước khi tải. Chuẩn bị cửa sổ so hash và ghi đúng thư mục Session data.
- [ ] Tập ngắt A, ngắt B, xem WAITING, bật B, mở lại R ở PAUSED, nhấn Tiếp tục và so SHA-256. Có ảnh dự phòng nếu máy chiếu, trình duyệt hoặc IDE gặp lỗi.

## Trước khi kết luận

- [ ] Phân biệt 128 MiB demo, 12 MiB của M/F và 4.194.323 byte đối chứng TLS. Không dùng 8,969 và 47,671 giây để xếp hạng hai thuật toán.
- [ ] Giải thích được vì sao bộ đếm nguồn có thể thiếu sau khi mở lại, vì sao cần đọc lại hash và vì sao ServerHello chưa xác nhận mTLS.
- [ ] Chỉ nhận kết quả loopback. Ghi riêng các bước vừa quan sát trực tiếp và phần dùng ảnh lưu.
- [ ] Kết thúc đúng phiên bằng Q. Giữ nguyên dữ liệu nếu cần phân tích lỗi. Không công khai tệp có tài nguyên mẫu, bản thu thô hoặc dữ liệu demo.
