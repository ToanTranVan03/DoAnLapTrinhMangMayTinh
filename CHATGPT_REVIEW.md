# LAN Transfer — Hồ sơ đánh giá giữa kỳ

**Nhóm 6 · 15/12/2026.** Trưởng nhóm Trần Văn Toàn điều phối demo. Bộ nộp tại máy dùng Word V9 và PowerPoint V11 HUTECH, 35 slide. Giao diện LAN Transfer có logo và biểu tượng A xanh dương, B tím, R xanh ngọc. [Chạy NetBeans](docs/HUONG_DAN_NETBEANS_F6.md) · [Kiểm tra đóng gói](docs/progress/PROMPT_38_DONG_GOI_NHOM_6.md).

Hai bản mã nguồn giải nén đạt 352/352 kiểm tra mỗi bản. Truyền thử 8 MiB qua hai nguồn trên một laptop, SHA-256 khớp. Phiên F6 128 MiB mới phục hồi 52 khối, kết thúc A 14 và B 114. Chưa đánh giá LAN nhiều máy vật lý.

## Bộ trước FINAL_V2

[Chỉ mục FINAL](docs/FINAL_BAO_CAO_GIUA_KY/README.md) · [Đối chiếu yêu cầu](docs/FINAL_BAO_CAO_GIUA_KY/08_CHECKLIST/DOI_CHIEU_YEU_CAU.md) · [Kiểm tra chất lượng](docs/FINAL_BAO_CAO_GIUA_KY/08_CHECKLIST/KIEM_TRA_CHAT_LUONG.md) · [Nhật ký](docs/progress/PROMPT_33_FINAL_GIUA_KY.md)

Dùng Word V8 (39 trang), PowerPoint V10 HUTECH (34 slide chính và phụ lục 35), kịch bản 12 phút và demo riêng 3–5 phút tại máy. Ghi nhận 25/25 kịch bản trên loopback. Giữ mẫu mới cho buổi diễn vì R đã hoàn tất phiên F6 cũ. Cần tổng duyệt và thử máy chiếu. Các phiên bản dưới đây là mốc lịch sử.

## Thực nghiệm nhiều node trên một máy · 15/12/2026

Đạt 25/25 kịch bản trên loopback với tối đa 10 JVM, 352/352 phép hồi quy và 44/44 tệp đúng SHA-256 trong bảng kết quả chính. So sánh riêng 18 lượt chính và 6 lượt thăm dò. Chưa đo LAN vật lý. [Báo cáo](docs/BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) · [Demo](docs/HUONG_DAN_DEMO_NHIEU_NODE.md) · [Mức sẵn sàng](docs/DANH_GIA_SAN_SANG_BAO_CAO.md) · [Nhật ký](docs/progress/PROMPT_32_NHIEU_NODE.md)

## NetBeans F6 và phục hồi 128 MiB · 15/12/2026

Người dùng đã trực tiếp xác nhận F6 trên NetBeans 22 với JDK 22. A, B và R chạy đồng thời trên một laptop Windows qua 127.0.0.1. R giữ 116 khối sau restart (A 30, B 86). Chỉ bật B và nhấn Tiếp tục, B cấp thêm 12 khối. Kết quả cuối A 30, B 98, đủ 128/128. Codex đối chiếu sáu ảnh, checkpoint, JSON, 128 khối trên đĩa và Get-FileHash. JSON ghi lần mở lại thứ hai sau khi hoàn thành với 128 khối và 0 byte tải mới. Ba tệp trùng SHA-256. Chưa xác định phương thức lấy địa chỉ ban đầu trong lần này.

[Thực nghiệm](docs/THUC_NGHIEM_NETBEANS_F6.md) · [CSV](docs/SHA256_NETBEANS_F6.csv) · [Demo V9](docs/KICH_BAN_DEMO_V9.md) · [80 câu phản biện](docs/PHAN_BIEN_V4.md) · [Nhật ký](docs/progress/PROMPT_31_NETBEANS_F6_V9.md)

Bản báo cáo dùng tại máy là Word V7 (34 trang), PowerPoint V9 HUTECH (32 slide) và kịch bản V9 (17 trang). Mỗi người dự kiến nói 180 giây. Chưa thử LAN vật lý và máy chiếu. Các mốc chưa xác nhận F6 bên dưới ghi trạng thái của những lần kiểm tra trước.

15/12/2026 · [Trạng thái](PROJECT_STATUS.md) · [Ma trận yêu cầu](FINAL_REVIEW.md) · [Việc cần xác nhận](DANH_SACH_VIEC_CAN_LAM_THU_CONG.md)

## NetBeans và demo trực tiếp · 15/12/2026

[Phiếu nhanh](docs/PHIEU_NHANH_DEMO.md) · [NetBeans F6](docs/HUONG_DAN_NETBEANS_F6.md) · [Một laptop](docs/HUONG_DAN_DEMO_1_LAPTOP.md) · [LAN hai hoặc ba máy](docs/HUONG_DAN_DEMO_LAN_NHIEU_MAY.md) · [Sự cố](docs/XU_LY_SU_CO_KHI_BAO_CAO.md) · [Nhật ký](docs/progress/PROMPT_28_NETBEANS_DEMO.md)

Đã dựng lại JAR tại gốc với bản sửa Prompt 27, đạt 352/352 kiểm tra. Lượt CLI 128 MiB trên 8081–8083 giữ A/B ở 2/8 qua restart, kết thúc 60/68, đúng SHA-256. Bốn profile chạy đồng thời qua Maven tích hợp NetBeans 22. Cần xác nhận F6 trực tiếp trong IDE và thử LAN vật lý. Các ghi chú về JAR cũ bên dưới thuộc thời điểm Prompt 27.

## Khôi phục thống kê nguồn · 15/12/2026

[Báo cáo đối chiếu](docs/BAO_CAO_KHAC_PHUC_RESTART.md) · [Nhật ký Prompt 27](docs/progress/PROMPT_27_KHAC_PHUC_RESTART.md)

Đã sửa khoảng trống giữa ghi khối và lưu thống kê. Số 127/128 bên dưới thuộc bản cũ. Lượt CLI 128 MiB mới trên loopback giữ A/B ở 2/12 qua lần dừng máy nhận, kết thúc 59/69, đủ 128 khối và đúng SHA-256. Đạt 352 phép kiểm tra. Retry giảm 25 xuống 23 khi dừng đột ngột. Không gán lại nguồn cho dữ liệu cũ thiếu bằng chứng. Đã thử trên bản dựng riêng, cần dựng lại JAR gốc sau khi các JVM cũ kết thúc. Chưa kiểm tra LAN vật lý và IDE.

## Trình chiếu V8 HUTECH · 15/12/2026

[Demo có ngắt nguồn](docs/KICH_BAN_DEMO_V8.md) · [Checklist](docs/CHECKLIST_TRUOC_BAO_CAO_V8.md) · [Kiểm tra và danh sách tệp cục bộ](docs/progress/PROMPT_26_HUTECH_V8.md)

Bản dùng để tập là PowerPoint V8 gồm 28 slide, Word V6 là báo cáo kỹ thuật. Kịch bản tập V8 có 15 trang. Toàn nói 1–9 và 28, Huy 10–15, Tú 16–21, Vũ 22–27. Dự kiến mỗi người 180 giây. Toàn thao tác demo, Vũ giải thích. Các phân vai V7 và V6 bên dưới chỉ giữ để đối chiếu.

Hai lượt CLI 128 MiB trên loopback đều khớp SHA-256. Khi dừng giữa đợt, bộ đếm theo nguồn chỉ ghi 127/128 khối và báo `checkpoint-gap`. Đã xác minh riêng sáu lần bấm slide 10 bằng PowerPoint. Chưa xác nhận F6, máy chiếu, thời lượng nói thực tế hoặc LAN nhiều máy. Tệp trình chiếu, kịch bản Office, PDF và ảnh tổng hợp giữ tại máy.

## Trình chiếu V7 HUTECH · 15/12/2026

[Kịch bản 28 slide](docs/KICH_BAN_THUYET_TRINH_V7.md) · [Thiết kế, kiểm tra và SHA-256](docs/progress/PROMPT_25_HUTECH_DESIGN.md)

Dùng Word V6 cùng bài trình chiếu V7 trên máy làm việc. Dự kiến mỗi người 3 phút ngoài demo. Toàn phụ trách slide 1–7, 9, 26 và 28. Huy trình bày 8, 10–14. Tú trình bày 15–18, 22 và 27. Vũ trình bày 19–21 và 23–25. Các số slide trong hồ sơ V6 bên dưới chỉ áp dụng cho V6.

PowerPoint đã mở, xuất 28 trang PDF và nhận đủ sáu lần bấm ở slide 10. Cần tập trực tiếp trên máy chiếu. Chưa xác định quyền công khai hình mẫu nên PowerPoint V7, PDF và ảnh tổng hợp chỉ lưu trong thư mục cục bộ `docs/slides/`. Bản V6 vẫn truy cập được trên GitHub.

## Hồ sơ V6 công khai

[Word V6](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V6.docx) · [PDF 29 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V6.pdf) · [PowerPoint V6](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V6.pptx) · [PDF 26 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V6.pdf)

[Phân công](docs/PHAN_CONG_NHOM.md) · [Gantt sáu tuần](docs/TIMELINE_NHOM.md) · [Kịch bản V6](docs/KICH_BAN_THUYET_TRINH_V6.md) · [Bốn tài liệu ôn tập](docs/thanh-vien/) · [Kiểm tra V6](docs/progress/PROMPT_24_PHAN_CONG.md)

Trần Văn Toàn là trưởng nhóm. Toàn, Dương Gia Huy, Nguyễn Chí Tú và Nguyễn Dương Trường Vũ mỗi người nhận 25% trách nhiệm theo kế hoạch. Phân công này thay thế các đề xuất cũ. Chưa có ngày thực hiện cụ thể hoặc đánh giá mức hoàn thành từng người.

Toàn trình bày slide 1–7 và 25–26, Huy 8–12, Tú 13–19, Vũ 20–24. Dự kiến 3 phút mỗi người, ngoài thời gian demo do Toàn điều phối. Tú giải thích số liệu phục hồi, Vũ phụ trách kỹ thuật phục hồi và trình bày đối chứng TLS.

## Bản V5 để đối chiếu

[Word V5](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V5.docx) · [PDF 28 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V5.pdf) · [PowerPoint V5](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V5.pptx) · [PDF 25 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V5.pdf)

[Kịch bản V5](docs/KICH_BAN_THUYET_TRINH_V5.md) · [Đọc 17 ảnh](docs/GIAI_THICH_17_ANH_WIRESHARK.md) · [Phản biện Wireshark](docs/CAU_HOI_PHAN_BIEN_WIRESHARK.md)

## Kết quả và giới hạn

- [Giai đoạn 22](docs/progress/PROMPT_22_WIRESHARK_IMAGES.md) đã đối chiếu 17 frame đích và ảnh UDP Request bổ sung. [Ảnh công khai](docs/images/wireshark-v5/) chỉ giữ phần cần đọc. Một số cột Info bị rút gọn, dùng chi tiết gói cùng CSV.
- [Giai đoạn 23](docs/progress/PROMPT_23_REPORT_V5.md) đã xuất và xem hai PDF. Khắc phục khung chữ slide 4. Giữ bản V4. Không sửa Java hoặc chạy lại test ứng dụng. [Lần kiểm tra Maven](docs/progress/PROMPT_17_NETBEANS_DEMO.md) đạt 342 assertion trong 7 bộ.
- Chưa xác nhận ngày thực hiện, máy chiếu, GUI NetBeans sau khi khởi động laptop và LAN vật lý. [Checklist](CHECKLIST_BAO_CAO.md) và [demo](docs/DEMO_NETBEANS_V4.md).

## Đề nghị đánh giá độc lập

1. Dùng [bảng khối](docs/wireshark/chunks.csv) đối chiếu B06–07. Hai khoảng GET giao nhau và hash khớp có đủ để kết luận gì về đóng góp nguồn?
2. So B08–11 với [timeline UTC+7](docs/wireshark/timeline.csv) và [nhật ký UTC](docs/wireshark/journal.csv). Phân biệt SYN thất bại, GET và khối được ghi. Kiểm tra tập năm chỉ số còn thiếu.
3. So B12–17 với [Hello](docs/wireshark/tls15_handshakes.csv) và [ba phép truyền](docs/wireshark/tls15_summary.csv). Đánh dấu kết luận nào cần log client. Không nhầm demo 128 MiB với bài mạng 12 MiB hoặc đối chứng 4.194.323 byte.
4. So slide V6 với [yêu cầu giữa kỳ](docs/YEU_CAU_GIUA_KY.md), ghi số trang, slide, bằng chứng và độ ưu tiên nếu còn thiếu.


## CK04 — 18/12/2026

Đã tích hợp SQLite schema v3, hàng đợi 1–4 tệp và lịch sử; Maven cuối 526 assertions, core66/UI9/mTLS8, CSV64 tệp hoàn tất SHA-256 khớp. Đã sửa race clear/history bằng transaction. F6 GUI/LAN vật lý vẫn tạm hoãn. Không commit/push/Portable CK04, chưa CK05. [Báo cáo CK04](CUOI_KY/CK04/BAO_CAO_CK04.md), [kiểm thử và giới hạn](CUOI_KY/CK04/KET_QUA_KIEM_THU.md).


## CK05 — kiểm chứng ngày 18/12/2026

Đã triển khai Adaptive/EWMA, SourcePool, giới hạn streaming theo flow, metrics và UI Hiệu năng. Java 583 assertions; core66, UI22, CK02 ba nhóm, mTLS8, tương thích51, nguồn mTLS trở lại5 đều PASS. Ma trận cuối150/150 và195 hash đầu ra khớp; giữ nguyên lượt lỗi observer trước sửa. API sources chụp dưới khóa SourcePool, không cộng active từ các job khác thời điểm. [Báo cáo](CUOI_KY/CK05/BAO_CAO_CK05.md) · [Giới hạn và demo](CUOI_KY/CK05/HUONG_DAN_DEMO_VA_GIOI_HAN.md). F6 GUI/LAN vật lý chưa nghiệm thu; chưa CK06, chưa commit/push. Java class cuối khớp bản Maven583; chỉ bổ sung kích thước SVG sau lần build đó và đã nghiệm thu UI/benchmark cuối trên JAR cuối.


## CK05.1 — kiểm tra lưu mốc, 18/12/2026
Clean build583 assertions PASS; smoke15/15 trên3 JVM mTLS, SQLite/queue/history, Adaptive/restart/SHA-256 và revoke. Không sửa Java/HTML, không benchmark150 mới. JAR clean build và fingerprint class khác artifact CK05, HTML trùng byte; phạm vi số đo cũ giữ theo hash cũ. Đã chuẩn bị source/test/script/launcher/docs cho checkpoint trên feature/final-project; main/tag giữa kỳ giữ nguyên, CK06 chưa triển khai. [Báo cáo](CUOI_KY/CK05_1/BAO_CAO_CK05_1.md).
