# Kiểm tra bộ tài liệu chính thức ngày 15/12/2026

| Thành phần tại máy | Kiểm tra | Kết quả |
|---|---|---|
| Word V8 | Cập nhật mục lục bằng Word, kiểm tra hình, bảng, trang và liên kết tham khảo | 39 trang, 21 hình đánh số chính, 12 bảng và B01–B17 ở phụ lục. Giữ đủ 38 nội dung ảnh khác nhau của V7, bổ sung 5 biểu đồ. |
| PowerPoint V10 | So hash nội dung ảnh với V9, xuất PDF và ảnh tổng quan | 34 slide chính và phụ lục 35. Giữ đủ 48 nội dung ảnh khác nhau của V9. Có biểu đồ chỉnh được ở slide 17 và ma trận ở slide 31. |
| Hoạt ảnh | Chạy trình chiếu có cửa sổ bằng PowerPoint | Sáu lần Next cho chỉ số 1–6 tại slide 10. Lần thứ bảy vào slide 11. PDF hiển thị tĩnh. |
| Kịch bản | Đối chiếu lời thoại, chỉ hình, thao tác và câu chuyển với Notes của từng slide | 14 trang, khớp 35/35. Toàn 161 + 19 giây, Huy, Tú, Vũ mỗi người 180 giây. Thời lượng dự kiến, chưa bấm giờ thực tế. |
| Demo | Kiểm tra cấu hình, hai mẫu nguồn và thư mục nhận | 4 trang và một phiếu A4. Phiên cũ đã hoàn tất. Hai tệp product-live cùng hash và khác ID cũ tại lúc kiểm tra. Chưa truyền lại mẫu mới. |
| Ôn tập | So lời thoại từng người với Notes và số câu trong bốn tài liệu | Toàn 11 trang, Huy 9, Tú 11, Vũ 12. Tổng hợp đủ ID câu 1–80, có câu dùng chung. |
| Kết xuất | Xem ảnh kết xuất của 9 PDF, gồm cả tài liệu cá nhân | 136 trang và slide. Không thấy trang trắng, tràn chữ hay hình che nội dung ở bản kết xuất. Ảnh gói tin cần kiểm tra độ đọc khi chiếu. |

## Đối chiếu dữ liệu

Đọc [bảy CSV và minh chứng](../07_MINH_CHUNG/README.md). T01–T25 đạt 25, lỗi 0, bỏ qua 0 trong phạm vi này. Bản đo mạng ảo tùy chọn nằm ngoài 25 ca. 44/44 đầu ra và 24/24 lượt so lịch khớp SHA-256. Chín lần mở phiên gồm bảy lần giữ dữ liệu và hai bản sao bị can thiệp. T19 không tái hiện thiếu thống kê. T20–T21 có chín lượt đóng góp cho tám khối do tải bù. Bảy bộ hồi quy đã ghi 352/352. Không chạy lại benchmark.

T08 đạt đỉnh lấy mẫu 25 kết nối TCP, 10 JVM, 40 MiB trong 1,6627 giây, làm tròn 1,663. Tổng 24,057 MiB/s, mỗi R từ 4,811 đến 5,133 MiB/s, trần 8 MiB/s. Ba lượt mỗi lịch ở kịch bản nguồn một phần cho 6 và 0 lần thử lại. Không suy ra ưu thế tốc độ chung. Tên đề tài và vai trò đã đối chiếu [Excel gốc](DOI_CHIEU_YEU_CAU.md).

Đã tính lại SHA-256 cho A, B và R của lần F6, khớp cả ba dòng CSV. Ảnh 01 và 02 ghi 116/128. Ảnh 03 hoàn tất. Ảnh 04 kiểm tra hash. Ảnh 05 và 06 là cấu hình. JSON là lần mở sau khi đã hoàn tất. Không dùng trạng thái đó để thay thế bằng chứng 116 khối.

## Việc nhóm cần trực tiếp làm

- [ ] Kiểm tra độ tương phản và chữ trên máy chiếu, nhất là chi tiết Wireshark. Mở sẵn PDF ngoại tuyến.
- [ ] Tổng duyệt có bấm giờ, đặc biệt sáu lần bấm và chuyển sang demo sau slide 33.
- [ ] Xác nhận ID mới chưa tải tại R trước giờ học. Không xóa dữ liệu cũ. Nếu không có ID mới, chọn phương án B và nói rõ dùng minh chứng trước.
- [ ] Khi được hỏi về mạng thật, nêu đúng giới hạn loopback. Chưa đo LAN vật lý, mạng ảo độc lập hoặc mất điện.
