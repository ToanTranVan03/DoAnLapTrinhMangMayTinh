# 22 · Kiểm chứng ảnh Wireshark

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md)

## Mục tiêu và thực hiện

Kiểm tra ảnh người dùng chụp từ các bản thu giai đoạn 13 và 15. Đọc đệ quy 3 PNG, 15 WebP gồm 17 ảnh đánh số và một ảnh UDP Request bổ sung. Đối chiếu trực quan tên bản thu, bộ lọc, dòng chọn và giao thức với kết quả chạy lại [script](../../open-wireshark-demo.ps1) ở chế độ CheckOnly. Bản bổ sung chọn frame 1 trong cùng lượt UDP, đối chiếu [CSV](../wireshark/udp.csv).

## Kết quả, giới hạn và cách xử lý

17/17 bộ lọc trả về frame đích. Cả 18 ảnh giải mã được, không trắng, không trùng theo SHA-256 pixel RGB. Các cặp UDP hoặc Hello có bố cục giống nhau nhưng khác dòng chọn. Một số ảnh không có cột Stream riêng, dùng biểu thức lọc và bảng Hello. Cột Info của ảnh 07, 10 và 11 bị rút gọn. Tra chi tiết HTTP hoặc bảng khối để đọc đầy đủ. Ở ảnh 14 một số số frame cuối bị rút gọn, chỉ dẫn các dòng rõ. Không suy mã HTTP từ TLS hay trạng thái job từ TCP.

[23 PNG](../images/wireshark-v5/) gồm 17 vùng danh sách, 1 yêu cầu UDP và 5 vùng chi tiết từ cùng ảnh. Giữ pixel gốc, bỏ phần nền, thanh ngoài, dữ liệu phiên thừa. Không sửa bản gốc, không công bố bản thu. Không thu thêm lưu lượng.

## Tệp và bước tiếp

[Đối chiếu từng ảnh và mã Java](../GIAI_THICH_17_ANH_WIRESHARK.md) · [Câu hỏi](../CAU_HOI_PHAN_BIEN_WIRESHARK.md). Tích hợp vào V5. Khi chiếu thử, phóng to PNG nếu cần đọc URI. Không cần chụp lại đủ bộ.
