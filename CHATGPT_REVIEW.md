# LAN Transfer • Hồ sơ đánh giá V5

15/12/2026 · [Trạng thái](PROJECT_STATUS.md) · [Ma trận yêu cầu](FINAL_REVIEW.md) · [Việc cần xác nhận](DANH_SACH_VIEC_CAN_LAM_THU_CONG.md)

[Word V5](docs/BAO_CAO_GIUA_KY_V5.docx) · [PDF 28 trang](docs/BAO_CAO_GIUA_KY_V5.pdf) · [PowerPoint V5](docs/slides/BAO_CAO_GIUA_KY_V5.pptx) · [PDF 25 slide](docs/slides/BAO_CAO_GIUA_KY_V5.pdf)

[Kịch bản V5](docs/KICH_BAN_THUYET_TRINH_V5.md) · [Đọc 17 ảnh](docs/GIAI_THICH_17_ANH_WIRESHARK.md) · [Phản biện Wireshark](docs/CAU_HOI_PHAN_BIEN_WIRESHARK.md)

## Kết quả và giới hạn

- [Giai đoạn 22](docs/progress/PROMPT_22_WIRESHARK_IMAGES.md) đã đối chiếu 17 frame đích và ảnh UDP Request bổ sung. [Ảnh công khai](docs/images/wireshark-v5/) chỉ giữ phần cần đọc. Một số cột Info bị rút gọn, dùng chi tiết gói cùng CSV.
- [Giai đoạn 23](docs/progress/PROMPT_23_REPORT_V5.md) đã xuất và xem hai PDF. Khắc phục khung chữ slide 4. Giữ bản V4. Không sửa Java hoặc chạy lại test ứng dụng. [Lần kiểm tra Maven](docs/progress/PROMPT_17_NETBEANS_DEMO.md) đạt 342 assertion trong 7 bộ.
- Chưa xác nhận phân công, timeline thực tế, máy chiếu, GUI NetBeans sau khi khởi động laptop và LAN vật lý. [Checklist](CHECKLIST_BAO_CAO.md) và [demo](docs/DEMO_NETBEANS_V4.md).

## Đề nghị đánh giá độc lập

1. Dùng [bảng khối](docs/wireshark/chunks.csv) đối chiếu B06–07. Hai khoảng GET giao nhau và hash khớp có đủ để kết luận gì về đóng góp nguồn?
2. So B08–11 với [timeline UTC+7](docs/wireshark/timeline.csv) và [nhật ký UTC](docs/wireshark/journal.csv). Phân biệt SYN thất bại, GET và khối được ghi. Kiểm tra tập năm chỉ số còn thiếu.
3. So B12–17 với [Hello](docs/wireshark/tls15_handshakes.csv) và [ba phép truyền](docs/wireshark/tls15_summary.csv). Đánh dấu kết luận nào cần log client. Không nhầm demo 128 MiB với bài mạng 12 MiB hoặc đối chứng 4.194.323 byte.
4. So slide với [yêu cầu giữa kỳ](docs/YEU_CAU_GIUA_KY.md), ghi số trang, slide, bằng chứng và độ ưu tiên nếu còn thiếu.
