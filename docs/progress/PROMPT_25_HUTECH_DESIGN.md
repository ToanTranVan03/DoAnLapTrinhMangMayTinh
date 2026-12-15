# 25 · Thiết kế báo cáo giữa kỳ V7 theo mẫu HUTECH

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Đánh giá](../../CHATGPT_REVIEW.md)

## Mục tiêu và phạm vi phát hành

Thiết kế lại bài trình bày 16:9 từ mẫu người dùng cung cấp, giữ nội dung [Word V6](../BAO_CAO_GIUA_KY_V6.docx), [PowerPoint V6](../slides/BAO_CAO_GIUA_KY_V6.pptx), [yêu cầu học phần](../YEU_CAU_GIUA_KY.md) và [phân công](../PHAN_CONG_NHOM.md). Đã viết [kịch bản V7](../KICH_BAN_THUYET_TRINH_V7.md) và cập nhật hai trang tổng hợp ở đầu nhật ký.

Slide hướng dẫn của mẫu ghi quyền đối với nhân vật thuộc Fanpage Đại học HUTECH và nêu mục đích trình bày trên lớp. Không tìm thấy quyền phân phối công khai toàn bộ tài nguyên. Chỉ đưa bốn tệp Markdown vào Git. Mẫu, PowerPoint, PDF và ảnh tổng hợp ở máy làm việc. Không đưa hình của mẫu vào tài liệu công khai.

## Phân tích và triển khai

- Mở bản mẫu bằng Microsoft PowerPoint, xuất 55 ảnh 1440 × 810 và xem toàn bộ bố cục. Gói mẫu có 3 master, 37 layout, 275 nhóm đối tượng, 72 đối tượng ảnh và 1.597 shape tính cả phần tử con. Không có phần dữ liệu SmartArt hoặc biểu đồ gốc. Hình biểu đồ mẫu được ghép bằng đối tượng đồ họa. Có 17 slide chứa timing và không thấy transition cấp slide.
- Chọn master 2, layout 12. Giữ nền thương hiệu, logo, đường xanh, chân trang đỏ, xanh và vàng. Khung gốc 960 × 540 pt. Dùng Arial, tiêu đề nội dung 29–31 pt và chữ thuyết minh chủ yếu 18–23 pt. Bìa dựa trực tiếp mẫu 2, mục lục mẫu 3, phân công mẫu 8, thuật toán mẫu 24 và luồng sáu bước mẫu 52. Dùng hình từ kho 54–55. Không mang trang hướng dẫn hoặc kho hình vào bài.
- Tạo Gantt sáu tuần dạng bảng, sơ đồ yêu cầu và phản hồi bằng shape, biểu đồ vành khuyên có bảng dữ liệu nhúng. Ảnh ứng dụng ở slide 7 và 26. Các vùng ảnh gói tin được cắt bằng tham số hiển thị trong PowerPoint, giữ nguyên ảnh nhúng. Một số slide nhiều minh chứng dành chỗ cho số liệu, nhãn và sơ đồ nên diện tích ảnh không đồng đều.
- Đối chiếu [PeerDiscovery](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java), [ChunkPlanner](../../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java), [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) và [LanNode](../../src/main/java/vn/doan/laptrinhmang/LanNode.java). Bước hỏi bitmap thuộc luồng rarest-first. Trong [lượt ổn định](../wireshark/chunks.csv), A và B mỗi bên 6 MiB. Lượt F có 17 GET, 12 khối hợp lệ, A cấp 2 và B cấp 10. Thời gian hoạt động 47,671 giây so với 8,969 giây ở M. Khác cả giới hạn 384 và 1.536 KiB/s lẫn điều kiện lỗi nên không xếp hạng thuật toán.
- Đọc lại kết quả hai client lưu tại máy và đối chiếu [nhật ký thử TLS](PROMPT_15_CAPTURE_TLS.md). Thiếu chứng thư dẫn đến RemoteDisconnected, client hợp lệ nhận HTTP 200 và ID khớp. ServerHello xuất hiện ở cả hai. [Phiên Java riêng](../wireshark/tls15_summary.csv) nhận đủ 5 khối qua mTLS trong 2.199 ms.

## Kiểm tra tự động và quan sát trực tiếp

- PowerPoint mở 28 slide, xuất PDF và ảnh riêng từng slide. So [23 tệp PNG](../images/wireshark-v5/) với phần nhúng, khớp từng byte 23/23, bao gồm 17 minh chứng và ảnh yêu cầu UDP bổ sung. Logo và nền master giữ nguyên dữ liệu gốc. PowerPoint đọc hai điểm dữ liệu 6 và 6. Kiểm tra 28 ghi chú có tên, thời lượng, lời nói, chỉ hình và chuyển lời. Tổng 720 giây, 180 giây mỗi người, chưa đo khi tập.
- Đo khung chữ kể cả trong nhóm với PowerPoint COM, không thấy phần chữ vượt khung hơn 1 pt. PDF có 28 trang, font Arial và Arial Bold, không phát hiện ký tự thay thế hoặc lời nhắc nhập nội dung. Xem ảnh tổng hợp từng slide và các trang PDF, phóng to các vùng cần sửa. Đã chỉnh khung cam ở slide 13, 17, 18, tách cột gói tin và đánh số lại luồng slide 10. Kết xuất lại sau khi chỉnh.
- Xác nhận qua COM có 28 chuyển cảnh 0,4 giây, không đặt tự chuyển. Tám hiệu ứng Fade 0,4 giây liên kết tới hình trên bìa và trang kết cùng sáu bước ở slide 10. Mở Slide Show dạng cửa sổ tại 1, 10, 28. Kiểm tra chỉ số lần bấm 1 đến 6 trên slide 10 trước khi chuyển trang. Lượt kiểm tra đầu có lỗi đóng lại tài liệu sau khi thoát Slide Show. Đã kiểm tra tài liệu còn mở trước khi đóng và chạy lại thành công.
- Không sửa hoặc chạy lại Java, Maven CLI và NetBeans IDE. Không đo lại mạng. Các số liệu nêu trên thuộc bài đo loopback trước đó.

## Tệp cục bộ và SHA-256

- `docs/slides/BAO_CAO_GIUA_KY_V7_HUTECH.pptx` · `ce406bbcd0ee511deed382d5053928954e07186206ebf2f049d887663ec3ba43`
- `docs/slides/BAO_CAO_GIUA_KY_V7_HUTECH.pdf` · `e58ee9b2fb7288763c825f329ef38524344c25b6cf232c4d02c2b984adb499aa`
- `docs/slides/PREVIEW_V7_HUTECH.png` · `99856250d6f7d78eb3ddc3f11d017207094c6c7be674c2469d6a03ca1da9a852`

## Giới hạn và bước tiếp

Chưa xác minh trên máy chiếu, chưa đánh giá bằng mắt độ mượt từng hiệu ứng hoặc đo thời lượng nói thật. Thử trình chiếu ở cuối phòng, nhất là các trường nhỏ và đường dẫn dài bị cắt ở mép ảnh. Dùng ảnh PNG gốc để đọc đầy đủ khi phản biện. Tập [demo](../DEMO_NETBEANS_V4.md) và kiểm tra LAN ba máy trước khi suy rộng kết quả. Chỉ chia sẻ công khai tệp chứa hình mẫu khi đã có quyền.
