# Trạng thái đồ án LAN Transfer

## 21/12/2026 — CK07.3.6-VIDEO-AUDIT-FINAL

- Xuất 5 MP4 bổ sung 09–13 và bản ghép 13 phần **475 giây (07:55)**; 1920×1080/H.264/yuv420p/CFR30, không âm thanh; ffprobe và giải mã đạt. Giữ nguyên hash 9 video cũ.
- UDP thấy 2 đối tác loopback, ghép nối thật; ba thuật toán cùng tệp 16 MiB mỗi thuật toán 1 lượt, A8/B8/hash đúng; queue pause/resume/cancel và truyền HTTPS/mTLS/SHA có receipt. Không suy rộng thành LAN vật lý hoặc benchmark kết luận thuật toán tốt nhất.
- **09 PARTIAL/BLOCKED**: không quay được FileDialog/Explorer native do công cụ desktop mất kết nối; dùng đường dẫn tay, mở thư mục/PNG nhận thật trong Chrome. Không đánh dấu đạt đủ yêu cầu chọn tệp.
- Quan sát POST /api/discover lỗi 500 "connection not yet open" khi một nguồn còn trống; chưa kết luận nguyên nhân, không sửa source. Có dữ liệu ở cả hai nguồn thì lượt quay truyền được.
- Đã dọn sandbox do nhiệm vụ tạo; source 91 tệp không đổi, không commit/push/ZIP/Portable/Office. [Chi tiết, giới hạn và timeline](docs/progress/PROMPT_CK07_3_6_VIDEO_AUDIT_FINAL.md). Chưa CK07.3.7.


## 21/12/2026 — CK07.3.6-VIDEO-AUDIT

- Hoàn tất 8 MP4 riêng và 1 bản tổng hợp **360 giây**, 1920×1080, H.264, CFR 30, không âm thanh. Giữ nguyên hash 01–06; quay tiếp 07–08 từ ứng dụng thật.
- Ba JVM loopback; Protocol Lab/Guided là mô phỏng tích hợp, chương 19 và Replay dùng archive thật. Native F6 chưa quay; Launcher dùng DesktopMain tương đương. Raw web 25 FPS xuất CFR 30, không nội suy.
- Giải mã toàn bộ 9 video, đối chiếu hash source 91 tệp không đổi; bản ghép không có luồng âm thanh hoặc khoảng đen từ 0,5 giây. Không commit/push/Portable.
- Đầu ra giữ riêng tại `D:\LAN_TRANSFER_PRO_VIDEO_AUDIT`; đã dừng tiến trình thử và dọn dữ liệu nhị phân tạm, giữ video, raw footage, archive và receipt.
- [Chi tiết kiểm chứng, giới hạn và bước tiếp](docs/progress/PROMPT_CK07_3_6_VIDEO_AUDIT.md). Chờ duyệt video, chưa chuyển CK07.3.7.


## 21/12/2026 — CK07.3.6-LAUNCHER-FINAL

- Hoàn thiện nút **Mở tất cả trang quản trị**: ready/owned A→B→R, URL cổng thực, worker ngoài EDT, chống nhấp trùng; giữ mở riêng và không tự bật node từ thao tác mở.
- Sửa icon lỗi sai; giảm cập nhật layout/icon thừa, ổn định khóa một Launcher theo root. Không tái hiện trực tiếp mọi hiện tượng giật/cửa sổ trên desktop người dùng.
- Xác minh thiếu virtual carrier khi TLS handshake trên JDK21/ít CPU; tách executor HTTPS giới hạn. CPU 1/2/4/native: 24/24 lượt hồi quy đạt, không đổi xác thực/TLS/CSP.
- Clean Maven package **693 assertions Java**; Launcher **74 + 45** kiểm tra, 20 vòng đóng/mở, 10 chu kỳ node, 10 Maven F6-equivalent, Unicode 7/7, layout 30 mô phỏng; Web 352/352, Lab 12/67, Guided 20, disk 10, Engine 8; Replay 32 MiB/20.000 frame và gateway đạt.
- Soak mới **1.803,55 giây**, 246 mẫu, console error 0 trong phép đo, một frame Launcher; 16/128/256 MiB SHA-256 A/B/R đúng, hai nguồn cùng đóng góp. Restart R phục hồi 122/128, thống kê A46/B76 được giữ, hoàn thành A49/B79.
- Giữ lịch sử FAIL do harness JSON IPC, nhiều tab SSE và bấm nhầm Start trong test OPEN; không tăng timeout, không cộng thời gian soak cũ. Soak có điều chỉnh hạn tốc độ để quan sát fault, không dùng làm benchmark.
- Native F6 GUI/default browser/Explorer/DPI còn **BLOCKED/chưa quan sát trực tiếp**; LAN nhiều máy vật lý **NOT RUN**. Phần tự động đạt, chưa triển khai CK07.3.7. Không đóng gói Portable/ZIP, không sửa hồ sơ giữa kỳ hoặc làm video.
- [Tổng hợp kỹ thuật và tệp thay đổi](docs/progress/PROMPT_CK07_3_6_LAUNCHER_FINAL.md). Minh chứng và checkpoint đầy đủ giữ riêng trong `CUOI_KY/CK07_3_6_LAUNCHER_FINAL/`; không đưa lên Git.


## CK08.2.4 — Cài đặt, source tiêu biểu và giao diện thật (19/12/2026)

- Word chính thức 87 → 129 trang; mục 3.3 đủ sáu tiểu mục, ở trang vật lý 85–124 (40 trang phạm vi). Thêm 15 trích đoạn Java nguyên văn, 30 hình ứng dụng thật, 8 bảng; đủ 11 chức năng/5 nhóm, 12 Protocol Lab/20 Guided Demo.
- Cổng thu ảnh riêng admin33001–33003/peer43001–43003/bootstrap53001–53003. Ba JVM loopback: tệp mới16 MiB, A4/B12 khối, WAITING, restart R/RECOVERY12 khối, COMPLETED16/16, SHA-256 A/B/R khớp. Đây là kiểm tra tối thiểu thu ảnh, không phải nghiệm thu LAN vật lý/full regression.
- Word COM cập nhật field, xuất PDF, xem từng trang mới, mở lại đạt129 trang; 38/38 bảng dữ liệu đen trắng. 26 kiểm tra bảo toàn/định dạng/source/field đạt; 169/169 tệp bảo vệ khớp; source/UI/Launcher/runtime/ZIP/main/tag/HEAD giữ nguyên. Chỉ hai typo ERD được sửa trong phần thiết kế cũ.
- Đã dọn sandbox 197.46 MiB và21 ảnh dư riêng; giữ backup Word nhỏ/ảnh/receipt. D còn 15.83 GiB. Không còn tiến trình thử riêng; không commit/push hoặc tạo ZIP/PPT/video.
- Giới hạn: F6 GUI, LAN vật lý, hộp thoại chọn tệp native và mọi nút xuất/mở file chưa nghiệm thu mới. Lưu tên khác chỉ trong downloads; NetBeans HTTP khác Portable auto-secure. Giữ khung3.4/4, chưa CK08.2.5. Đủ cơ sở chuyển sau người dùng duyệt.
- [Báo cáo](CUOI_KY/CK08_2/CK08_2_4/BAO_CAO_CK08_2_4.md) · [PDF](CUOI_KY/CK08_2/CK08_2_4/KIEM_TRA_TRINH_BAY.pdf) · [Ảnh mục3.3](CUOI_KY/CK08_2/CK08_2_4/TONG_HOP_CHUONG_3_3.webp) · [11 chức năng](CUOI_KY/CK08_2/CK08_2_4/TONG_HOP_11_CHUC_NANG.webp).


## CK08.2.3 — Hoàn thiện yêu cầu/thiết kế và bảng đen trắng (19/12/2026)

- Word chính thức hiện 87 trang; 3.1–3.2 ở trang vật lý 46–83 (38 trang phạm vi, trang cuối chung khung 3.3). Thêm 28 hình, 20 bảng, 7 mã giả; 25 FR/10 NFR, 7 UML lớp, 2 ERD; glossary 64 thuật ngữ.
- Toàn bộ 30 bảng dữ liệu cũ/mới trắng/đen, TNR, header đậm giữa, viền đơn đen 1 pt theo mẫu. Bảng bố trí bìa giữ không viền; giữ màu ảnh gốc. Hai hướng dẫn định dạng đã cập nhật để áp dụng các chương tiếp theo.
- Word COM đã cập nhật field, xuất PDF và mở lại; xem mọi trang mới/mọi bảng cũ. Nội dung Chương 1–2, bìa/cam đoan/chỗ trống, khung 3.3/3.4/4, 6 Equation và 23 tham khảo giữ nguyên; 169/169 hash tệp bảo vệ khớp. main/tag/HEAD không đổi.
- DDL 10 bảng kiểm tra trong SQLite in-memory; source 142 tệp/tài liệu đã đối chiếu. Không chạy nghiệm thu mới sản phẩm/F6 GUI/LAN/Wireshark/benchmark/soak; không sửa source/UI/Portable/mẫu/FINAL_V4; không commit/push hoặc tạo ZIP/video/PPT.
- Đã dọn sandbox riêng 33.69 MiB, giữ backup Word nhỏ và bằng chứng. D còn 15.85 GiB tại lúc hoàn tất. Đủ cơ sở sang CK08.2.4 sau duyệt; chưa viết 3.3/3.4/4 chi tiết.
- [Báo cáo](CUOI_KY/CK08_2/CK08_2_3/BAO_CAO_CK08_2_3.md) · [PDF](CUOI_KY/CK08_2/CK08_2_3/KIEM_TRA_TRINH_BAY.pdf) · [Ảnh tổng hợp](CUOI_KY/CK08_2/CK08_2_3/TONG_HOP_CHUONG_3.png) · [Truy vết](CUOI_KY/CK08_2/CK08_2_3/DOI_CHIEU_THIET_KE_VA_SOURCE.md).


## CK08.2.2 — Chương 2 cơ sở lý thuyết và giao thức (19/12/2026)

- Đã cập nhật đúng [Word chính thức](CUOI_KY/FINAL/01_BAO_CAO_WORD/BAO_CAO_CUOI_KY_LAN_TRANSFER_PRO_NHOM_6.docx), không tạo bản V mới. 49 trang tổng; Chương 2 = 27 trang (vật lý 18–44, số nội dung 8–34), đủ 11 mục chính và 45 mục cấp 3. Chương 1 giữ nguyên 40 block/7 trang; bìa, cam đoan, ô trống, Hình/Bảng 1.1 và khung Chương 3/4 được bảo toàn.
- Thêm 14 hình, 8 bảng chỉnh sửa và 6 công thức OMML; tổng 15 hình/9 bảng có caption, 52 viết tắt, 23 nguồn. Giữ số tham khảo 1–8. TOC/PAGE/SEQ/STYLEREF, danh mục và số trang đã cập nhật bằng Microsoft Word COM 16.0; đã xem 49 trang render và sửa bảng tách trang/công thức tách đoạn dẫn.
- Đối chiếu 118 tài liệu/source và 27 điểm neo mã: đúng cổng quản trị/peer/bootstrap; HttpURLConnection khác gateway HttpClient; TLS server hỗ trợ 1.3 và 1.2; J-PAKE là ghép nối bổ sung; Adaptive đúng trọng số/α/probe/slot; Queue khác job state; TransferStore WAL khác SessionArchive DELETE; fetch SSE có xác thực khác packet Wireshark.
- SHA-256 169/169 tệp bảo vệ khớp, main/tag/HEAD và thay đổi cục bộ cũ giữ nguyên. Không sửa source/UI/Portable/mẫu/FINAL_V4; không chạy test sản phẩm, benchmark/soak/LAN mới; không stage/commit/push hoặc tạo ZIP/video/PPT.
- Giới hạn: Javadoc cố định BC 1.87 không truy cập được qua web; đã đối chiếu source/API chính thức nhánh main và cách gọi trong project, ghi rõ khác phiên bản. Chưa có nghiệm thu mới F6 GUI/LAN vật lý; thông tin hành chính vẫn để trống. Chương 3/4 chưa viết chi tiết.
- [Báo cáo](CUOI_KY/CK08_2/CK08_2_2/BAO_CAO_CK08_2_2.md) · [PDF](CUOI_KY/CK08_2/CK08_2_2/KIEM_TRA_TRINH_BAY.pdf) · [Ảnh Chương 2](CUOI_KY/CK08_2/CK08_2_2/TONG_HOP_CHUONG_2.png) · [Giao thức](CUOI_KY/CK08_2/CK08_2_2/KIEM_TRA_NOI_DUNG_GIAO_THUC.md) · [Đối chiếu source](CUOI_KY/CK08_2/CK08_2_2/DOI_CHIEU_LY_THUYET_VA_SOURCE.md).
- Đủ cơ sở chuyển sang dự thảo CK08.2.3 sau khi duyệt Chương 2; chưa triển khai CK08.2.3 và chưa đủ hồ sơ nộp hoàn chỉnh.


## CK08.2.1 — Word cuối kỳ và Chương 1 (19/12/2026)

- Đã tạo [Word chính thức duy nhất](CUOI_KY/FINAL/01_BAO_CAO_WORD/BAO_CAO_CUOI_KY_LAN_TRANSFER_PRO_NHOM_6.docx): 20 trang, Chương 1 hoàn chỉnh 7 trang; bìa, cam đoan, mục lục, 42 viết tắt, danh mục bảng/hình, khung bốn chương, 8 tham khảo và tiêu đề phụ lục. Chương 2–4 chưa viết chi tiết, chưa chèn toàn bộ source.
- Microsoft Word COM 16.0 thực sự mở/cập nhật field/lưu/xuất PDF; đã xem đủ 20 trang render, sửa cột STT, số chương và định dạng TOC. Không tuyên bố đã thao tác GUI Word thủ công. [PDF](CUOI_KY/CK08_2/CK08_2_1/KIEM_TRA_TRINH_BAY.pdf) · [Ảnh tổng hợp](CUOI_KY/CK08_2/CK08_2_1/TONG_HOP_CAC_TRANG.png).
- A4, lề trái 3 cm/còn lại 2 cm; nội dung TNR 13/1.5, Heading 1 = 16 đậm, Heading 2–3 = 14 đậm. Ba section: bìa không số, phần đầu i–vii, thân 1–12. TOC, PAGE, STYLEREF/SEQ và hai danh mục là field thật đã cập nhật; 1 hình và 1 bảng có caption theo chương.
- Để trống giảng viên, bốn MSSV, lớp, năm học, ngày ký và chữ ký; không lấy thông tin từ mẫu Nhóm 5. Chưa nghiệm thu mới audio/rubric/F6 GUI/LAN vật lý. Không biến ví dụ minh họa hoặc mục tiêu thành kết quả thực nghiệm.
- SHA-256 169/169 tệp bảo vệ không đổi; không sửa source/UI, mẫu gốc, FINAL_V4 hoặc Portable; không chạy lại test/benchmark/soak sản phẩm. Giữ mọi thay đổi cục bộ có trước, main/tag và HEAD; không stage/commit/push.
- [Báo cáo](CUOI_KY/CK08_2/CK08_2_1/BAO_CAO_CK08_2_1.md) · [Định dạng](CUOI_KY/CK08_2/CK08_2_1/KIEM_TRA_DINH_DANG.md) · [Thông tin cần điền](CUOI_KY/CK08_2/CK08_2_1/DANH_MUC_THONG_TIN_CAN_DIEN.md) · [Quy ước cập nhật cùng DOCX](CUOI_KY/CK08_2/CK08_2_1/QUY_UOC_CAP_NHAT_WORD.md).
- Có thể chuyển sang dự thảo CK08.2.2 sau khi duyệt Chương 1; chưa triển khai giai đoạn đó. Bộ hồ sơ chưa hoàn thiện để nộp chính thức. Các mục CK08.1/CK07 phía dưới là lịch sử tại thời điểm ghi.


## CK08.1 — Kiểm toán yêu cầu và khung hồ sơ (19/12/2026)

- Đã đọc đủ 13 trang PDF mẫu CMP180 và phân tích OOXML mẫu Word môn khác. Giữ đúng bốn chương và đánh số theo PDF, không kế thừa nội dung hoặc metadata Nhóm 5.
- Đã tạo đủ 13 tệp chính tại [CK08_1_KIEM_TOAN](CUOI_KY/CK08_1_KIEM_TOAN/01_BAO_CAO_KIEM_TOAN.md): 8 Markdown, 5 Excel có filter, freeze panes, wrap và màu trạng thái. Đã render/xem từng sheet và đọc lại để QA; chưa mở Excel GUI.
- Ma trận 87 dòng đa nguồn: 13 mục D1 giữa kỳ, 3 trọng số, 39 dòng cấu trúc PDF, 5 mục ASR, 9 chức năng, 12 nhóm số liệu và 6 điểm cần xác nhận. Không gọi đây là 87 yêu cầu giảng viên. Trạng thái: 34 đầy đủ, 43 một phần, 1 chưa đáp ứng, 8 chưa kiểm chứng, 1 chờ LAN.
- Đối chiếu đủ 38 slide V13 và các phần Word V11. Khung Word bốn chương; khung PPT 48 slide (40 chính + 8 dự phòng), đề xuất 28 phút chia đều 7 phút/người. Chưa có thời lượng giảng viên xác nhận.
- Mã sản phẩm có 50 tệp/8.388 dòng; phụ lục sản phẩm ước 200–225 trang, phạm vi mở rộng 400–445 trang. Không tự thay phụ lục đầy đủ bằng GitHub/ZIP.
- Chưa nghe xác nhận mới audio; ASR phần sau có nhiễu, không chốt ngày giờ/tỷ trọng/video từ đoạn chưa rõ. MSSV, lớp, giảng viên, năm học và rubric cuối kỳ cần xác nhận. Dùng Nhóm 6 theo người dùng, không sửa Excel gốc ghi Nhóm 1.
- CK07.4 còn 16 mục NOT RUN. Có thể bắt đầu dự thảo CK08.2, chưa đủ điều kiện nộp chính thức. Chưa triển khai CK08.2; không chạy lại kiểm thử sản phẩm, sửa Java/UI/ZIP/FINAL_V4 hoặc commit/push.

## CK07.3.1 — Sidebar và Portable cập nhật (19/12/2026)

- Đã tổ chức 11 route thành 5 nhóm, thu gọn từng nhóm/toàn thanh, lưu localStorage, bàn phím/ARIA, footer dữ liệu thực; giữ thiết kế và nghiệp vụ.
- Clean build PASS: 653 assertions Java. Nghiệm thu ZIP cuối 32/32, 528 lượt UI (4 kích thước, zoom viewport tương đương 100/125/150%, sáng/tối, mở/compact). Không thêm SSE/listener khi điều hướng.
- ZIP dùng bundled Java 21, ghép nối A/B/R, truyền 32 MiB: A=16, B=16, 32/32 khối, SHA-256 độc lập A/B/R trùng. Loopback một laptop; không tuyên bố LAN vật lý hoặc F6 GUI.
- Đã thay đúng ZIP FINAL_PORTABLE hiện có sau nghiệm thu; VERSION CK07.3.1; SHA `d2e153715237bb8a55928d376962130134a52dde97ec0832fce31e79290075da`. Giữ launcher, runtime, data bản đã giải nén; không commit/push.
- Đã sửa deviceNav bị thiếu qua kiểm tra ảnh và footer dính dòng; giữ log lần UDP thất bại, chưa kết luận nguyên nhân. Không tăng timeout hoặc đổi Java.
- Sandbox riêng đã dọn, 0 JVM test dư; D còn khoảng 15.88 GiB ở thời điểm ghi receipt.
- [Báo cáo](CUOI_KY/CK07_3_1/BAO_CAO_CK07_3_1.md) · [Ảnh tổng hợp](CUOI_KY/CK07_3_1/evidence/00_Tong_Hop_Sidebar.png) · [ZIP](CUOI_KY/RELEASE/LAN_TRANSFER_PRO_NHOM_6_FINAL_PORTABLE.zip).


## Mốc công khai CK07-FINAL

| Giai đoạn | Trạng thái thực tế |
|---|---|
| CK01–CK06 | Hoàn thành |
| CK07.1 | Hoàn thành trên một laptop |
| CK07.2 | Hoàn thành trên một laptop |
| CK07.3 | Đã đóng gói Portable và kiểm thử từ ZIP |
| CK07.4 | Chờ LAN vật lý, F6 GUI, Wireshark và quan sát Launcher/FileDialog |
| CK08 | Chưa triển khai |

Kiểm toán lưu mốc: build từ Git index đạt 653 assertions; smoke chọn phiên, ENOSPC và Portable stage-only đạt. 102 class/web và 3 class launcher khớp Portable đang giữ. Không tạo ZIP mới, chạy lại soak/benchmark hoặc tạo video. Chỉ công khai source, công cụ và tổng hợp kỹ thuật; raw evidence, Office, runtime, ZIP và backup giữ cục bộ. Liên kết trong các mục lịch sử bên dưới có thể chỉ tồn tại ở máy cá nhân. [Hồ sơ công khai](CUOI_KY/CK07_FINAL/KIEM_THU.md) · [Tái tạo từ source](CUOI_KY/CK07_FINAL/TAI_TAO.md).


> 19/12/2026 — **CK07.3 đã đóng gói ZIP cuối**: Temurin Java21 Windows x64, launcher tiếng Việt, cấu hình A/B/R và runtime/dependency offline. Clean build **653 assertions**; ZIP cuối **29 kiểm tra tích hợp +18 kiểm tra runtime/entrypoint**, thêm168assertions chọn lọc trên JRE phân phối đều đạt. 128MiB/128khối, phục hồi14khối, A6/B122, SHA-256 đúng. Đã sửa lỗi mở thư mục qua junction trong TransferApi, thêm7assertions hồi quy;không thay mạng/thuật toán. Project khoảng4,750GiB,Dtrống16,040GiB,sandbox đã dọn. GUI launcher/FileDialog trực quan BLOCKED do native helper không kết nối;F6/LANvật lý chờCK07.4. Không commit/push,video hoặc triển khaiCK07.4. [Báo cáo](CUOI_KY/CK07_3/BAO_CAO_CK07_3.md) · [ZIP](CUOI_KY/RELEASE/LAN_TRANSFER_PRO_NHOM_6_FINAL_PORTABLE.zip).

> 19/12/2026 — **CK07.2 hoàn tất trên một laptop:** clean build,282 assertions chọn lọc,105 benchmark thuật toán,23 lượt tải JVM,12 checks bảo mật,30 lượt chi phí mới đều đạt (warm-up tách riêng). Hai workbook/8 biểu đồ đã kiểm tra;không sửa source sản phẩm. Đã sửa bộ đo launcher/SSE và giữ số liệu bất lợi. D trống16,11GiB,project4,684GiB;sandbox đã dọn. Đủ chuyểnCK07.3 theo phạm vi đã công bố;F6GUI/LANvật lý chờCK07.4,SQLite chưa mã hóa ứng dụng. Không commit/push/video/ZIP. [Báo cáo](CUOI_KY/CK07_2/BAO_CAO_CK07_2.md).

> 19/12/2026 — **Hoàn tất CK07.1 trên một laptop; đủ điều kiện chuyển CK07.2.** MP3 tổng hợp 4,12 MiB đã đạt đa nguồn A3/B2, 5/5 khối, SHA-256 khớp và Chrome giải mã/phát. Đã dọn dữ liệu/encoder test; không sửa sản phẩm, không chạy lại bộ đã đạt, không commit/push. F6 GUI/LAN vật lý tiếp tục CK07.4; chưa triển khai CK07.2. [Báo cáo](CUOI_KY/CK07_1/BAO_CAO_CK07_1.md).

> 19/12/2026 — CK07.1-FINAL:25/25sựcố,MP4đa nguồn/decode,ENOSPC10assertions,browser180s/heapGC/8phiênhashđúng,88UIcódữliệuđạt;cleanbuild646đạt. MP3BLOCKEDchờtệpđượcphépdùng;F6GUI/LANvậtlýchuyểnCK07.4. ChưachốtCK07.2. [Báocáo](CUOI_KY/CK07_1/BAO_CAO_CK07_1.md).

### Quy tắc dữ liệu test CK07.2–CK08

- Chỉ dùng project gốc và sandbox riêng có owner/PID/path được ghi nhận. Ưu tiên tổng dữ liệu tạm cùng lúc dưới 3 GiB, giữ D trống tối thiểu 8 GiB. Đo trước, trong và sau mỗi nhóm; giảm tải hoặc dừng nhóm an toàn nếu vượt ngưỡng.
- Tái sử dụng fixture khi phù hợp. Không để tích lũy hàng chục sandbox. Mỗi nhóm phải lưu receipt, hash, log và ảnh cần thiết rồi tự dọn trong finally, kể cả khi thất bại. Chỉ dừng tiến trình test đã xác minh đúng owner.
- Trước xóa, kiểm tra realpath nằm trong đích test; không đi xuyên junction/symlink; loại dữ liệu thật, tracked, tài liệu, backup và minh chứng duy nhất. Giữ lịch sử và trạng thái INTERRUPTED. Không nhân bản runtime, ZIP hoặc project.

> 19/12/2026 — Dọn riêng CK07.1:99sandbox test đã xác minh;project12.70→4.68GiB,ổ D tăng8.09GiB trống.1573hash khớp,compile Java21/71class đạt;không đổi source/commit/push. [Báo cáo](CUOI_KY/CK07_1/BAO_CAO_DON_DEP.md).

> 19/12/2026 — CK07.1-RESUME: sửa UI race;20/20 lượt độc lập đạt;soak1801,815s/88 phiên/hash đúng;clean build646,unit lựa chọn và88UI đạt. Lượt cũ giữ INTERRUPTED. Chưa chốt CK07.2 do NOT RUN còn mở;F6 GUI/LAN vật lý chuyển CK07.4. [Báo cáo](CUOI_KY/CK07_1/BAO_CAO_CK07_1.md). Dọn duy nhất1 ZIP trùng848646byte,không commit/push.

> 18/12/2026 — CK06-FINAL: clean build **646 assertions Java**, hồi quy UI/API/mTLS và 128 MiB/restart/hash đạt; giữ ghi nhận timeout lần đầu. Benchmark 20 cặp/pha: median overhead +5,28% → +3,32%, stop/readback 120,7 → 16,0 ms, CPU chưa cải thiện. [Kiểm toán](CUOI_KY/CK06_FINAL/BAO_CAO_FINAL.md). **CK06-FINAL và CK07 không tạo video/giọng đọc/kịch bản video; chỉ kiểm thử chuyển động trong ứng dụng, ảnh cần thiết; CK08 mới sản xuất video.** Chưa nghiệm thu LAN vật lý/F6 GUI.


> 18/12/2026 — CK06.4: đã kiểm toán 12 Lab, sửa alias Replay bền/đối chiếu SQLite, Guided 20 chương và MP4 H.264 Full HD 150s/~30FPS. 636 Java, 50 UI, 36 Guided, 31 protocol và hồi quy đạt; 128/128/hash đúng. Chưa LAN vật lý/F6 GUI, commit/push/Portable/CK07; chi phí ghi còn cần benchmark. [Báo cáo](CUOI_KY/CK06_FINAL/KIEN_TRUC_CK06.md).

> 18/12/2026 — CK06.3: Network Animation + SQLite Session Recording/Replay đã triển khai;625 Java,46 UI mới,35+58 UI hồi quy,52unit,20secure và các bộ khác đạt;128/128/hash đúng,phục hồi6khối. Có video FullHD66s,fullscreen trong Chrome. Chưa LAN vật lý/F6GUI,commit/push/Portable/CK06.4. [Báo cáo](CUOI_KY/CK06_FINAL/KIEN_TRUC_CK06.md).

> 18/12/2026 — CK06.2: **Live Network + 12 Protocol Lab** đã tích hợp; 602 Java, 58 UI mới +35 UI cũ, 52 unit animation, 9 SSE,18 secure,10 fault,6 tab lifecycle và 3 restart bổ sung đạt; 128/128/hash đúng. Có 20 ảnh + video Canvas giáo dục; chưa LAN vật lý/F6 GUI, chưa commit/push/Portable/CK06.3. [Báo cáo](CUOI_KY/CK06_FINAL/KIEN_TRUC_CK06.md).

> 18/12/2026 — CK06.1: Dashboard/SSE đã tích hợp; **602 assertions Java, 35 browser, 9 SSE transport, 17 secure** đạt; 128/128 + SHA-256 khớp. Chưa F6 GUI/LAN vật lý; chưa commit/push/Portable/CK06.2. [Báo cáo](CUOI_KY/CK06_FINAL/KIEN_TRUC_CK06.md) · [Minh chứng](docs/images/ck06/completed.png).

> CK05 mới nhất — 18/12/2026: Java **583/583**, benchmark **150/150**, UI **22/22**. [Báo cáo](CUOI_KY/CK05/BAO_CAO_CK05.md). F6 GUI/LAN vật lý còn chờ nghiệm thu; chưa commit/push.

> 18/12/2026 · [CK01 khởi động cuối kỳ](docs/progress/PROMPT_CK01_KHOI_DONG.md) · Baseline 411/411, khôi phục 81 tệp thành công.

> 16/12/2026 · [Video mô phỏng LAN V1](docs/progress/PROMPT_42_VIDEO_MO_PHONG.md) · 14 cảnh có giọng nam và phụ đề, lưu tại máy.

> 16/12/2026 · [Chọn tệp và kết quả LAN](docs/progress/PROMPT_41_5_GITHUB.md) · 411/411 điều kiện kiểm thử CLI. [Kịch bản 38 slide](docs/bao-ve/KICH_BAN_V13.md) · [92 câu phản biện](docs/bao-ve/PHAN_BIEN.md).

> 16/12/2026 · [Kịch bản đầy đủ](docs/progress/PROMPT_41_4_KICH_BAN_DAY_DU.md) · 38 slide, bỏ giới hạn 12 phút.

> 16/12/2026 · [Điều chỉnh lời thoại](docs/progress/PROMPT_41_3_DOI_LOI.md) · Toàn → Huy → Vũ → Tú. Tú kết luận.

> 16/12/2026 · [Prompt 41.2](docs/progress/PROMPT_41_2_FINAL_V4.md) · [FINAL_V4](docs/FINAL_V4/README.md) gồm Word V11 và PowerPoint V13. Bộ nộp cũ giữ nguyên.

> 16/12/2026 · [Prompt 41 học thuật](docs/progress/PROMPT_41_HOC_THUAT.md) · [FINAL_V3](docs/FINAL_V3/README.md) gồm Word V10, PowerPoint V12, minh chứng LAN V1 hai máy và 92 câu phản biện. V2 mới thử một máy.

> 16/12/2026 · [Dọn dữ liệu thử và bản trùng](docs/progress/PROMPT_41_DON_DEP.md) giảm 5,51 GiB, 411/411 kiểm tra CLI đạt. Giữ nguyên FINAL_V2, các gói chính thức và Portable V1/V2.

> 16/12/2026 · [Chọn tệp và Portable V2](docs/progress/PROMPT_40_1_CHON_TEP_PORTABLE_V2.md) đã qua 352 + 59 assertion. Chrome và hộp thoại Windows hoạt động. MP4 qua loopback phục hồi 5 khối, nhận thêm 8, SHA-256 khớp. Cần xác minh V2 trên hai laptop.


> 15/12/2026 · [Bộ portable Nhóm 6](docs/progress/PROMPT_39_PORTABLE_LAN.md) gồm hai ZIP riêng tại máy. Kiểm thử sau giải nén trên ổ C qua loopback đạt 128/128, phục hồi 20 khối, A 6 và B 122. Cần xác minh trên LAN vật lý.


> **15/12/2026 · [Kiểm tra bản clone và giao diện](docs/progress/PROMPT_39_README_GITHUB.md).** [README](README.md) dùng 8 ảnh cùng phiên 128 MiB trên loopback. R phục hồi 24 khối và nhận thêm 104 khối. Tổng nguồn A 10, B 118. Hai script điều khiển và thu minh chứng đã tương thích với cú pháp Web hiện tại.


**Nhóm 6 · 15/12/2026.** Trưởng nhóm Trần Văn Toàn điều phối demo. Bộ nộp tại máy dùng Word V9 và PowerPoint V11 HUTECH, 35 slide. Giao diện LAN Transfer có logo và biểu tượng A xanh dương, B tím, R xanh ngọc. [Chạy NetBeans](docs/HUONG_DAN_NETBEANS_F6.md) · [Kiểm tra đóng gói](docs/progress/PROMPT_38_DONG_GOI_NHOM_6.md).

Hai bản mã nguồn giải nén đạt 352/352 kiểm tra mỗi bản. Truyền thử 8 MiB qua hai nguồn trên một laptop, SHA-256 khớp. Phiên F6 128 MiB mới phục hồi 52 khối, kết thúc A 14 và B 114. Chưa đánh giá LAN nhiều máy vật lý.

## Các mốc trước khi chốt bản Nhóm 6

> 15/12/2026 · Nhận diện Nhóm 6 (bản tại máy) đã đồng bộ trong FINAL_V2 và Web. Ba tab thử nghiệm (bản tại máy) trên loopback 18081–18083.

> 15/12/2026 · FINAL V2 (bản tại máy) ở thời điểm Prompt 37. Prompt 37 (bản tại máy) dùng phiên F6 mới 52 + 76, A 14 và B 114. Bản FINAL trước và ba ZIP giữ nguyên.

> 15/12/2026 · Prompt 36 (bản tại máy) · Trình diễn 128 MiB trên loopback 18081–18083 đạt 128/128, khôi phục 28 khối, hồi quy 352/352. Ảnh tổng hợp (bản tại máy). Favicon còn 404. Chưa đóng gói lại bộ nộp.

> 15/12/2026 · Prompt 35 (bản tại máy) có giao diện mới (bản tại máy) đã được duyệt. Lab 352/352, Chrome loopback 49/49 khối, SHA-256 khớp. Các ZIP Prompt 34 giữ giao diện trước đó.

> 15/12/2026 · Đóng gói giữa kỳ (bản tại máy) đạt 352/352 trên source giải nén. Trước khi demo (bản tại máy), công bố mẫu 6663DEA909BC trên cả A và B rồi kiểm tra hai nguồn tại R.

> [Bộ báo cáo trước](docs/FINAL_BAO_CAO_GIUA_KY/README.md) gồm Word V8 và PowerPoint V10 tại máy. Các liên kết phiên bản cũ bên dưới dùng để đối chiếu lịch sử. Dọn 26 tệp ngày 15/12/2026 (bản tại máy).

## Bộ chính thức ngày 17/12/2026

[Chỉ mục FINAL](docs/FINAL_BAO_CAO_GIUA_KY/README.md) · [Đối chiếu yêu cầu](docs/FINAL_BAO_CAO_GIUA_KY/08_CHECKLIST/DOI_CHIEU_YEU_CAU.md) · [Kiểm tra chất lượng](docs/FINAL_BAO_CAO_GIUA_KY/08_CHECKLIST/KIEM_TRA_CHAT_LUONG.md) · [Nhật ký](docs/progress/PROMPT_33_FINAL_GIUA_KY.md)

Dùng Word V8 (39 trang), PowerPoint V10 HUTECH (34 slide chính và phụ lục 35), kịch bản 12 phút và demo riêng 3–5 phút tại máy. Ghi nhận 25/25 kịch bản trên loopback. Giữ mẫu mới cho buổi diễn vì R đã hoàn tất phiên F6 cũ. Cần tổng duyệt và thử máy chiếu. Các phiên bản dưới đây là mốc lịch sử.

## Thực nghiệm nhiều node trên một máy · 15/12/2026

Đạt 25/25 kịch bản trên loopback với tối đa 10 JVM, 352/352 phép hồi quy và 44/44 tệp đúng SHA-256 trong bảng kết quả chính. So sánh riêng 18 lượt chính và 6 lượt thăm dò. Chưa đo LAN vật lý. [Báo cáo](docs/BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) · [Demo](docs/HUONG_DAN_DEMO_NHIEU_NODE.md) · [Mức sẵn sàng](docs/DANH_GIA_SAN_SANG_BAO_CAO.md) · [Nhật ký](docs/progress/PROMPT_32_NHIEU_NODE.md)

## NetBeans F6 và phục hồi 128 MiB · 15/12/2026

Người dùng đã trực tiếp xác nhận F6 trên NetBeans 22 với JDK 22. A, B và R chạy đồng thời trên một laptop Windows qua 127.0.0.1. R giữ 116 khối sau restart (A 30, B 86). Chỉ bật B và nhấn Tiếp tục, B cấp thêm 12 khối. Kết quả cuối A 30, B 98, đủ 128/128. Codex đối chiếu sáu ảnh, checkpoint, JSON, 128 khối trên đĩa và Get-FileHash. JSON ghi lần mở lại thứ hai sau khi hoàn thành với 128 khối và 0 byte tải mới. Ba tệp trùng SHA-256. Chưa xác định phương thức lấy địa chỉ ban đầu trong lần này.

[Thực nghiệm](docs/THUC_NGHIEM_NETBEANS_F6.md) · [CSV](docs/SHA256_NETBEANS_F6.csv) · [Demo V9](docs/KICH_BAN_DEMO_V9.md) · [80 câu phản biện](docs/PHAN_BIEN_V4.md) · [Nhật ký](docs/progress/PROMPT_31_NETBEANS_F6_V9.md)

Bản báo cáo dùng tại máy là Word V7 (34 trang), PowerPoint V9 HUTECH (32 slide) và kịch bản V9 (17 trang). Mỗi người dự kiến nói 180 giây. Chưa thử LAN vật lý và máy chiếu. Các mốc chưa xác nhận F6 bên dưới ghi trạng thái của những lần kiểm tra trước.

## Sửa profile NetBeans F6 · 15/12/2026

Dùng RunSourceA, RunSourceB, RunReceiverR và RunDefault. Đóng và mở lại dự án để nạp ID mới. Maven CLI đã chạy đồng thời bốn profile, HTTP 200 và đạt 352/352 phép kiểm tra hồi quy qua build.ps1. Cần xác nhận F6 trong IDE. [Hướng dẫn](docs/HUONG_DAN_NETBEANS_F6.md) · [Nhật ký](docs/progress/PROMPT_30_NETBEANS_F6.md)

## Dọn dung lượng dự án · 15/12/2026

Đã xóa 2.333 tệp thử nghiệm trong danh sách được duyệt, giải phóng 7,162 GB dữ liệu. Đạt 352/352 kiểm tra và demo CLI 4 MiB. JAR gốc và dữ liệu NetBeans 128 MiB vẫn nguyên vẹn. Báo cáo dung lượng (bản tại máy) · Nhật ký (bản tại máy)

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

## Báo cáo V6 • 15/12/2026

[Word V6](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V6.docx) · [PDF 29 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V6.pdf) · [PowerPoint V6](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V6.pptx) · [PDF 26 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V6.pdf)

[Phân công](docs/PHAN_CONG_NHOM.md) · [Gantt sáu tuần](docs/TIMELINE_NHOM.md) · [Kịch bản V6](docs/KICH_BAN_THUYET_TRINH_V6.md) · Bốn tài liệu ôn tập (bản tại máy) · [Kiểm tra V6](docs/progress/PROMPT_24_PHAN_CONG.md)

Trần Văn Toàn là trưởng nhóm. Toàn, Dương Gia Huy, Nguyễn Chí Tú và Nguyễn Dương Trường Vũ mỗi người nhận 25% trách nhiệm theo kế hoạch. Phân công này thay thế các đề xuất cũ. Chưa có ngày thực hiện cụ thể hoặc đánh giá mức hoàn thành từng người.

Toàn trình bày slide 1–7 và 25–26, Huy 8–12, Tú 13–19, Vũ 20–24. Dự kiến 3 phút mỗi người, ngoài thời gian demo do Toàn điều phối. Tú giải thích số liệu phục hồi, Vũ phụ trách kỹ thuật phục hồi và trình bày đối chứng TLS.

### Bản V5 lưu để đối chiếu • 15/12/2026

[Word V5](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V5.docx) · [PDF 28 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V5.pdf) · [PowerPoint V5](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V5.pptx) · [PDF 25 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V5.pdf)

[Kịch bản V5](docs/KICH_BAN_THUYET_TRINH_V5.md) · [Đọc 17 ảnh](docs/GIAI_THICH_17_ANH_WIRESHARK.md) · [Phản biện Wireshark](docs/CAU_HOI_PHAN_BIEN_WIRESHARK.md)

Đã tích hợp 17 ảnh Wireshark và ảnh UDP bổ sung trên loopback. Phân công trong V5 là đề xuất cũ.

### Bản V4 lưu để đối chiếu

[Đánh giá độc lập](CHATGPT_REVIEW.md) · [Kiểm tra trước báo cáo](CHECKLIST_BAO_CAO.md) · [Việc thủ công](DANH_SACH_VIEC_CAN_LAM_THU_CONG.md)

[Word](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V4.docx) · [PDF 16 trang](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V4.pdf) · [PowerPoint](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V4.pptx) · [PDF 21 slide](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V4.pdf) · [Tra mã và lời thoại](docs/ON_TAP_V4.md) · [60 câu](docs/PHAN_BIEN_V4.md) · [Demo](docs/DEMO_NETBEANS_V4.md)

Maven CLI đạt 342 assertion, JDI kết nối và 4 JVM phản hồi HTTP 200 trên cổng riêng. Cần xác nhận GUI NetBeans và LAN thật. V3 được giữ làm bản tham khảo.

**Cập nhật 15/12/2026 · Nhóm 6 · Lập trình mạng máy tính**

**Đề tài:** Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.

Mục tiêu là tải các phần của cùng tệp từ nhiều nguồn, kiểm tra nội dung và tiếp tục sau gián đoạn. **Đã kiểm chứng trên một laptop Windows. Chưa nghiệm thu LAN nhiều máy.** Bắt đầu đánh giá bằng [bảng khối](docs/wireshark/chunks.csv), [diễn biến phục hồi](docs/wireshark/timeline.csv) và [báo cáo mạng](docs/wireshark/BAO_CAO_THUC_NGHIEM.md).

## Yêu cầu giữa kỳ và đối chiếu ghi âm

- [Bảng yêu cầu, ô D1](docs/YEU_CAU_GIUA_KY.md) nêu tên đề tài, lý do, thành viên, phân công, timeline, phác thảo giao diện, chức năng, công nghệ, kỹ thuật, giao thức, cơ chế HTTPS và luồng dữ liệu.
- [Đối chiếu ghi âm](docs/DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md) ghi nhận đoạn 00:21–01:35 nhấn mạnh giải thích giao thức hoạt động ra sao và được dùng ở đâu. Đoạn đầu cho phép hiểu AI là công cụ hỗ trợ phác thảo. Chưa đủ căn cứ kết luận phải tích hợp AI, viết TCP socket thuần, hoặc chốt thời lượng báo cáo. Bản tổng hợp có giới hạn nhận dạng tiếng nói.
- Khi trình bày, đi từ thao tác Tìm node tới bản tin UDP, từ Tải tệp tới HTTP trên TCP, rồi chỉ rõ bước nào do Java kiểm hash và lưu tiến độ.

## Kiến trúc và giao thức

Mỗi tiến trình Java có HTTP server, HTTP client và kho riêng. A và B cùng công bố một ID. R hỏi từng nguồn qua cổng client tạm, chọn khối, tải song song, kiểm SHA-256, lưu rồi ghép tệp. R có thể chia sẻ lại. Dashboard quản trị cục bộ và endpoint trao đổi giữa node có vai trò khác nhau.

| Thành phần | Vai trò và mã nguồn |
|---|---|
| Java 21, Maven, PowerShell | [Main](src/main/java/vn/doan/laptrinhmang/Main.java) đọc cổng, bind, thư mục và tùy chọn TLS |
| UDP IPv4 | [PeerDiscovery](src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java) gửi truy vấn, đối chiếu nonce và gộp instance |
| HTTP/TCP, HTTPS | [LanNode](src/main/java/vn/doan/laptrinhmang/LanNode.java) phục vụ yêu cầu, [Wire](src/main/java/vn/doan/laptrinhmang/Wire.java) đọc phản hồi, [TlsSettings](src/main/java/vn/doan/laptrinhmang/TlsSettings.java) cấu hình TLS |
| Truyền và phục hồi | [Manifest](src/main/java/vn/doan/laptrinhmang/Manifest.java), [ChunkPlanner](src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java) và [DownloadJob](src/main/java/vn/doan/laptrinhmang/DownloadJob.java) |
| Giao diện | [HTML và JavaScript](src/main/resources/web/index.html) hiển thị tiến độ, lưới khối, nguồn và nhật ký |

## Trạng thái theo bằng chứng

Đã triển khai nghĩa là có mã hoặc cấu hình. Kiểm thử tự động dựa vào bộ test. Kiểm chứng thực tế ghi rõ môi trường và thao tác đã quan sát. Chưa kiểm chứng không đồng nghĩa với thất bại.

| Hạng mục | Trạng thái | Bằng chứng hoặc giới hạn |
|---|---|---|
| Công bố, tìm nguồn UDP, index, manifest, bitmap, tải đa nguồn | Đã kiểm chứng thực tế | [UDP](docs/wireshark/udp.csv) và [HTTP](docs/wireshark/http.csv) trên loopback |
| Dashboard, lưới chunk, đóng góp, nhật ký, chia sẻ lại | Đã kiểm chứng thực tế | [23 tệp ảnh, 22 nội dung khác nhau](docs/images/demo/README.md) và [kết quả giao diện](docs/MINH_CHUNG_DEMO_SAN_PHAM.json) |
| Rarest-first, round-robin, giới hạn tốc độ | Đã kiểm chứng thực tế | [Đo riêng 10 MiB](docs/KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md). Không mặc định một lịch luôn nhanh hơn |
| Failover, WAITING, checkpoint, Resume, SHA-256 | Đã kiểm chứng thực tế | [Nhật ký](docs/wireshark/journal.csv), restart JVM có tạm dừng trước |
| Quản lý chia sẻ, dọn khối, thống kê, benchmark | Đã kiểm thử tự động | [Bộ kiểm thử](src/test/java/vn/doan/laptrinhmang/) và [nghiệm thu](docs/NGHIEM_THU_DO_AN_GIUA_KY.md) |
| NetBeans Run/Debug, VS Code | Đã triển khai | Bốn profile chạy qua Maven CLI, [hướng dẫn IDE](docs/HUONG_DAN_NETBEANS_CHI_TIET.md) |
| HTTPS bằng chứng thư tự ký | Đã kiểm chứng thực tế | Client riêng xác minh hostname và trust, HTTP 200 qua TLS 1.3 trên localhost:8443. [Ảnh HTTPS](docs/images/demo/17-giao-dien-https.png) dùng ngoại lệ SPKI trong hồ sơ tạm |
| mTLS, kiểm tra trust, hostname, discovery HTTPS | Đã kiểm thử tự động | [SecurityLifecycleTest](src/test/java/vn/doan/laptrinhmang/SecurityLifecycleTest.java). Ảnh HTTPS không xác nhận mTLS |
| F6 ba phiên, Debug trong IDE, LAN vật lý, máy chiếu, mất điện | Chưa kiểm chứng | Cần thao tác thật. Không suy ra từ CLI hay restart JVM |
| Hồ sơ báo cáo | Đã cập nhật V6 | Đã kiểm tra hai PDF, cần tập nói và thử máy chiếu |
| Giai đoạn 14 · HTTPS/TLS/mTLS | Đã đối chiếu một phần | [Kết quả và giới hạn](docs/progress/PROMPT_14_THUC_NGHIEM_TLS.md). Đã xác minh hash HTTPS. Tại mốc 14 chưa có bản thu riêng. |
| Giai đoạn 15 · Thu TLS | Đã kiểm chứng thực tế | [Hai đối chứng client và truyền tệp](docs/progress/PROMPT_15_CAPTURE_TLS.md) trên loopback. |

## Prompt 15 · Kết quả capture TLS trên loopback

[Nhật ký và đối chứng](docs/progress/PROMPT_15_CAPTURE_TLS.md) · [Ba lượt truyền](docs/wireshark/tls15_summary.csv) · [18 cặp Hello](docs/wireshark/tls15_handshakes.csv) · [Hướng dẫn chụp sáu ảnh](docs/wireshark/HUONG_DAN_CAPTURE_TLS.md)

- 2.658 frame TCP trong ba tệp mới, tách biệt số liệu giai đoạn 13. Cả 18 ServerHello chọn TLS 1.3 và TLS_AES_256_GCM_SHA384. HTTP hiện 8 GET, không đọc được URI trong hai bản thu mã hóa.
- Nguồn mTLS đóng kết nối trước phản hồi HTTP khi thiếu chứng thư. Client có chứng thư tin cậy nhận HTTP 200. Kết luận dựa trên đối chứng tại client. Không giải mã phần xác thực của TLS.
- HTTP, HTTPS và mTLS đều chuyển đủ 5 khối, cùng 4.194.323 byte và SHA-256 trùng nguồn. Mẫu lần này khác mẫu giai đoạn 14. Chưa đo LAN vật lý hoặc chụp giao diện Wireshark.

## Prompt 14 · Đối chiếu HTTPS và mTLS

Ngày 15/12/2026, đối chiếu lại dữ liệu kiểm thử đã lưu. Tệp gửi qua HTTPS và tệp nhận đều dài 4.194.323 byte, gồm 5 khối. SHA-256 của hai bản cùng bằng `004994eab80fd84cf5a4566da37c05802258887156be8a2989c621ff8a2c2d23`.

- Kiểm thử trước đó xác nhận B nhận tệp từ A qua HTTPS, sau đó A lấy lại khối 0 từ B qua mTLS và kiểm hash. B từ chối client thiếu chứng thư hoặc có chứng thư không được tin cậy.
- TLS 1.3 và HTTP 200 là kết quả của phiên kiểm tra dashboard riêng. Không suy ra phiên bản TLS của mọi kết nối từ ảnh này.
- Ở giai đoạn 14 chưa có bản thu TLS riêng để đối chiếu ClientHello, ServerHello hay luồng mã hóa. [Nhật ký 14](docs/progress/PROMPT_14_THUC_NGHIEM_TLS.md) nêu phạm vi kết luận. Đợt đồng bộ chỉ kiểm tra lại bằng chứng, không chạy thêm phiên mạng.

## Build và kết quả mạng

Lần clean package gần nhất ở giai đoạn 12 dùng Maven 3.9.6 tích hợp NetBeans, JDK 22, release 21, bản build cách ly. **BUILD SUCCESS · 342 assertion**. Không tính các phép đo ngoài bộ test vào con số này. Xem [các execution phase test](pom.xml). Surefire có thể in 0 test vì các lớp kiểm thử chạy qua exec-maven-plugin.

| Integration | NetworkExtension | SecurityLifecycle | TransferOptimization | Deployment | Observability | AcceptanceRegression |
|---:|---:|---:|---:|---:|---:|---:|
|35|55|47|66|59|20|60|

[Thực nghiệm Wireshark](docs/wireshark/README.md) dùng Npcap 1.89 và TShark/Dumpcap 5.0.0. Tệp 12 MiB chia 12 khối. Hai lượt chính đều khớp SHA-256 toàn tệp.

| Lượt | Cấu hình | Kết quả |
|---|---|---|
| U · UDP | 19381–19382 | 6 frame, 2 nguồn duy nhất |
| M · bình thường | 19481–19482, rarest-first, 1536 KiB/s | 559 TCP, 46 HTTP. Stream 0 bắt tay 52,7 µs. A/B mỗi nguồn 6 khối, 8,969 s hoạt động |
| F · ngắt nguồn | 19481–19482, round-robin, 384 KiB/s | 800 TCP, 44 HTTP. A/B cấp 2 và 10 khối. WAITING ở 6/12, khôi phục 7/12 sau restart, tải 5 khối còn lại. 47,671 s hoạt động |

[Thống kê 5 tệp](docs/wireshark/captures.csv) gồm 2.700 frame. Bộ U/M/F chọn 1.365 frame, không ghi nhận rơi khi thu. Bản 04 lượt đầu rơi 74 gói nên được đo lại. HTTP là tập con của TCP. Kho công khai chỉ có bảng đã lọc và hash, không thể tái phân tích byte gốc chỉ từ GitHub. [Phân tích theo frame](docs/wireshark/PHAN_TICH_TCP_UDP_HTTP.md).

## Tài liệu và việc cần làm

- [Word V3](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/BAO_CAO_GIUA_KY_V3.docx) có ảnh demo, XML đã kiểm tra. Giữ lại để tra cứu.
- [PowerPoint V3](https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh/blob/1343c07c527430594aefc9dd927a18c78f128c11/docs/slides/BAO_CAO_GIUA_KY_V3.pptx) gồm 22 slide, đã đối chiếu bản render khi cập nhật ghi chú. [HTML offline](docs/slides/BAO_CAO_GIUA_KY_V3.html). Cả Word và slide có trước đợt thu gói mới.
- 13 sơ đồ SVG (bản tại máy) · [Học mã nguồn](docs/HOC_SOURCE_CODE_TU_DAU.md) · [Giải thích mã](docs/GIAI_THICH_SOURCE_CODE.md) · [45 câu phản biện](docs/CAU_HOI_PHAN_BIEN.md) · [15 câu trọng tâm](docs/15_CAU_HOI_QUAN_TRONG_NHAT.md).
- [Phân vai đề xuất](docs/PHAN_CHIA_THUYET_TRINH_4_THANH_VIEN.md) và [lời thoại](docs/LOI_THUYET_TRINH_CHI_TIET_22_SLIDE.md) cần nhóm xác nhận. Chạy [checklist](docs/CHECKLIST_THUC_HANH_TRUOC_BAO_CAO.md), [chụp 11 minh chứng](docs/wireshark/HUONG_DAN_CHUP_MINH_CHUNG.md), thử [LAN ba máy](docs/HUONG_DAN_LAN_BA_MAY_WINDOWS.md).

## Câu hỏi dành cho người đánh giá độc lập

1. Đối chiếu chunks.csv với http.csv theo request, response và stream. Cả hai nguồn có thực sự trả đủ nội dung cho 12 khối không? Bước nào cần xem PCAP gốc?
2. So sánh journal.csv (UTC) với timeline.csv (UTC+7). Tách retry ứng dụng, đổi nguồn và TCP retransmission. Có đủ chứng cứ nói R không tải lại khối đã lưu trong lượt F không?
3. Xem giới hạn của phép thử mất nguồn, cách kiểm tra manifest và độ tin cậy của chứng thư. Những kết luận nào cần thử thêm trước khi trình bày?
4. Đối chiếu slide V6 với yêu cầu và mã hiện tại. Ghi rõ tệp, mục, bằng chứng và mức ưu tiên cho từng điểm chưa nhất quán.

## Lịch sử triển khai

Trước giai đoạn 10 đã có ứng dụng, kiểm thử, bản demo, báo cáo V3 và tài liệu ôn tập. Các nhật ký sau tổng hợp từ kết quả đã thực hiện ngày 15/12/2026.

- [10 · Kiểm tra môi trường Windows](docs/progress/PROMPT_10_KIEM_TRA_MOI_TRUONG.md)
- [11 · Cài Wireshark và Npcap](docs/progress/PROMPT_11_CAI_DAT_WIRESHARK.md)
- [12 · Cấu hình NetBeans và chuẩn bị demo](docs/progress/PROMPT_12_CAU_HINH_NETBEANS.md)
- [13 · Thực nghiệm mạng trên loopback](docs/progress/PROMPT_13_THUC_NGHIEM_MANG.md)
- [14 · Đối chiếu HTTPS, TLS và mTLS — chưa xác minh bằng capture](docs/progress/PROMPT_14_THUC_NGHIEM_TLS.md)
- [15 · Thu và phân tích TLS, đối chứng mTLS](docs/progress/PROMPT_15_CAPTURE_TLS.md)
- [16 · Kiểm tra 17 khung hình Wireshark](docs/progress/PROMPT_16_WIRESHARK_SCREENSHOTS.md)
- [17 · Chạy và phục hồi trong môi trường riêng](docs/progress/PROMPT_17_NETBEANS_DEMO.md)
- [18 · Rà soát theo đề tài](docs/progress/PROMPT_18_PROJECT_REVIEW.md)
- [19 · Báo cáo Word V4](docs/progress/PROMPT_19_WORD_REPORT.md)
- [20 · PowerPoint V4](docs/progress/PROMPT_20_POWERPOINT.md)
- [21 · Ôn tập và phản biện](docs/progress/PROMPT_21_DEFENSE.md)
- [22 · Kiểm chứng ảnh Wireshark](docs/progress/PROMPT_22_WIRESHARK_IMAGES.md)
- [23 · Hồ sơ V5](docs/progress/PROMPT_23_REPORT_V5.md)
- [24 · Phân công và hồ sơ V6](docs/progress/PROMPT_24_PHAN_CONG.md)
- [25 · Thiết kế V7 HUTECH](docs/progress/PROMPT_25_HUTECH_DESIGN.md)
- [26 · Hoàn thiện V8 và thử demo](docs/progress/PROMPT_26_HUTECH_V8.md)
- [27 · Khôi phục thống kê nguồn](docs/progress/PROMPT_27_KHAC_PHUC_RESTART.md)
- [28 · NetBeans và demo trực tiếp](docs/progress/PROMPT_28_NETBEANS_DEMO.md)
- 29 · Dọn dung lượng dự án (bản tại máy)
- [30 · Sửa profile Maven khi chạy F6](docs/progress/PROMPT_30_NETBEANS_F6.md)
- [31 · Minh chứng F6 và báo cáo V9](docs/progress/PROMPT_31_NETBEANS_F6_V9.md)


## CK02 · 18/12/2026

Đã triển khai định danh bền, Discovery v2 tương thích v1 và danh bạ quản trị. Hồi quy 411/411, 20 ca CK02 và thực nghiệm ba node loopback. Chờ nghiệm thu F6 và LAN vật lý. [Chi tiết CK02](docs/progress/PROMPT_CK02_DANH_BA.md).

## CK03 · Nền tảng đang triển khai

Đã sao lưu CK02 và thêm lớp lưu dấu vân tay khóa công khai. Build CLI thành công. Chức năng ghép nối và kiểm soát quyền chưa hoàn tất, chưa kiểm thử hồi quy CK03. [Tiến độ thực tế](docs/progress/PROMPT_CK03_GHEP_NOI.md).

## Hợp nhất cuối kỳ · 18/12/2026

Phát triển duy nhất tại D:\DoAnLapTrinhMang, feature/final-project. Đã bảo toàn phần CK03 dang dở. Clean build và hồi quy 411/411 cùng 20 ca CK02 đạt; thử ba JVM loopback, chưa xác minh F6 hoặc LAN vật lý lần này. [Báo cáo hợp nhất](CUOI_KY/CK03/BAO_CAO_HOP_NHAT.md).

## CK03 · 18/12/2026

Đã tích hợp ghép nối mTLS, mã đối chiếu, quyền theo khóa chứng thư, UI và thu hồi. Đạt 411 phép cũ, 20 ca CK02 và 22 check Java CK03, thực nghiệm ba JVM loopback có SHA-256 và recovery. Chưa nghiệm thu F6 hoặc LAN vật lý. Worktree cũ giữ vì còn node chạy. Chi tiết tại CUOI_KY/CK03/BAO_CAO_CK03.md (tính từ gốc project).

## Dọn dung lượng ổ D · 18/12/2026

Đã dọn kho test/cache trùng, tạo backup phần thay đổi CK03, giữ worktree Final dirty. Source và tài liệu được đối chiếu nguyên vẹn; clean build, 411 kiểm tra cũ, 20 ca CK02 và 22 kiểm tra CK03 đạt. [Báo cáo](BAO_CAO_DON_DEP_O_D.md).

## Tối ưu dung lượng lần 2 · 18/12/2026

Worktree Final cũ đã gỡ bằng Git không force sau khi bảo toàn đủ nội dung. Đã dọn runtime/cache/output và backup trùng; 450 kiểm tra Java đạt, 203 hash bảo vệ khớp. [Báo cáo](BAO_CAO_TOI_UU_DUNG_LUONG_LAN_TRANSFER.md).

## Lưu phiên bản CK01–CK03 · 18/12/2026

Một project/worktree tại D:\DoAnLapTrinhMang, feature/final-project. Rà soát đạt 450 assertion Java, ba ca tích hợp CK02 và thực nghiệm CK03 ba JVM mTLS/Chrome. 453 là cách cộng hai loại đơn vị kiểm tra cũ. Nội dung công khai theo allowlist; dữ liệu riêng giữ cục bộ. Main và tag giữa kỳ giữ nguyên. [Báo cáo và danh sách tệp](docs/progress/PROMPT_CK03_RASOAT_GITHUB.md).

## Yêu cầu giao thức xuyên suốt cuối kỳ · CK03.2

CK04–CK08 phải bảo toàn UDP Discovery, TCP/bắt tay ba bước, HTTP Request/Response, HTTPS/TLS 1.3/mTLS, SHA-256, Manifest/Availability Bitmap, round-robin/rarest-first, đa luồng và checkpoint/retry/failover/recovery cùng khả năng phân tích Wireshark. J-PAKE chỉ xác thực ghép nối ban đầu. Duy trì HTTP học tập trên môi trường thử cô lập với dữ liệu mẫu và chế độ bảo mật bắt buộc HTTPS/mTLS, không tự hạ cấp HTTP. Mỗi kết quả thực nghiệm phải có minh chứng thật.


## CK03.2 hoàn tất triển khai và kiểm thử loopback — 18/12/2026

477 assertions Java + 3 tích hợp CK02 + 51 kiểm tra Portable PASS. J-PAKE chuẩn, danh tính riêng tự tạo, quota/lock/replay bền vững, thu hồi hai chiều/offline và kiểm pin/quyền backend; secure mode không downgrade. Tệp 128 MiB 128/128, phục hồi 20, nguồn A6/B122, SHA-256 khớp. Capture thực có UDP/HTTP/TCP/TLS1.3. Một ZIP Temurin21 sạch được kiểm CRC/SHA và chạy từ đường dẫn có dấu. Chưa xác minh LAN vật lý/F6 GUI; không commit/push, không CK04.

Bảo toàn đầy đủ các giao thức/chức năng giữa kỳ cho CK04–CK08; HTTP học tập cô lập tách khỏi HTTPS/mTLS bảo mật. Xem [báo cáo CK03.2](CUOI_KY/CK03_2/BAO_CAO_CK03_2.md), [kiến trúc](CUOI_KY/CK03_2/KIEN_TRUC_VA_BAO_MAT.md), [kế hoạch](CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN.md).


## CK04 — Hàng đợi, SQLite và lịch sử — 18/12/2026

Đã triển khai TransferStore/TransferQueue/TransferApi, migration v1–v3, queue 1–4 tệp, priority/aging, WAITING nhường slot, pause/cancel/recovery bền vững, xử lý tên an toàn và history/CSV/JSON. Giữ checkpoint/SHA-256 và quyền CK03.2, không hạ cấp HTTP.

Maven package cuối 526 assertions Java PASS (477+49); CK02 tích hợp 3; core 66; UI 9; mTLS/runtime 8; 51 tương thích CK03.2 tại các bước tích hợp. SQL sau clear: 64 COMPLETED, 1 CANCELLED chủ đích; 64 hash độc lập khớp. Đã sửa race snapshot/history khi clear. [Phạm vi từng lượt và số liệu](CUOI_KY/CK04/KET_QUA_KIEM_THU.md).

F6 GUI/LAN vật lý vẫn tạm hoãn, chưa nghiệm thu. Không commit/push, không sửa main/tag/FINAL_V4/ZIP giữa kỳ, không đóng Portable hoặc Office/ZIP CK04. Dọn fixture/runtime thử, D khoảng 11.44 GiB trống. [Báo cáo](CUOI_KY/CK04/BAO_CAO_CK04.md) · [Kế hoạch V2](CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN_V2.md). Chưa CK05; nền tảng source sẵn sàng để tiếp tục khi được yêu cầu.


<!-- CK05 CURRENT -->
## CK05 — 18/12/2026
Đã tích hợp Adaptive/EWMA, source pool và limiter streaming, hiệu năng/history UI; Maven583 assertions, CK02 ba nhóm, core66, UI22, mTLS8, tương thích51, TLS nguồn trở lại5; benchmark150/150 trên đúng JAR cuối. [Báo cáo](CUOI_KY/CK05/BAO_CAO_CK05.md) · [Tiến độ](docs/progress/PROMPT_CK05_ADAPTIVE_BENCHMARK.md). F6 GUI/LAN vật lý tạm hoãn; CK06 chưa triển khai. Không commit/push; D còn11.32GiB.


## CK05.1 — kiểm tra lưu mốc, 18/12/2026
Clean build583 assertions PASS; smoke15/15 trên3 JVM mTLS, SQLite/queue/history, Adaptive/restart/SHA-256 và revoke. Không sửa Java/HTML, không benchmark150 mới. JAR clean build và fingerprint class khác artifact CK05, HTML trùng byte; phạm vi số đo cũ giữ theo hash cũ. Đã chuẩn bị source/test/script/launcher/docs cho checkpoint trên feature/final-project; main/tag giữa kỳ giữ nguyên, CK06 chưa triển khai. [Báo cáo](CUOI_KY/CK05_1/BAO_CAO_CK05_1.md).


## CK07.3.2 • 19/12/2026
Đã tích hợp bố cục Sắp xếp lại vào 11 trang, 5 nhóm. Hồi quy Java 653 + 10, ma trận 352/352, chọn nhanh 20/20. Loopback mTLS, phục hồi 10/16 khối và SHA-256 đạt. Chờ duyệt thực tế, tạm dừng CK08. Không đổi Portable hoặc Word. [Kiểm thử](CUOI_KY/CK07_3_2_UI_OFFICIAL/KET_QUA_KIEM_THU.md)

## CK07.3.3 • 19/12/2026 • Tinh chỉnh và kiểm tra ổn định
Đã tách đường truyền từng nguồn, giữ lựa chọn theo hash và giới hạn danh sách. Java 653 + 10, UI 352/352, chọn nhanh 20/20, 12 bài Lab và 20 chương. Loopback 900,166 giây, 290/290 mẫu SSE, SHA khớp. Còn 6 điều khiển chưa đủ bằng chứng và 1 hộp thoại native bị chặn. UDP 30/30 chưa tái hiện lỗi lịch sử. Chờ duyệt, chưa làm CK07.3.4 hoặc CK08.
[Kiểm thử](CUOI_KY/CK07_3_3_UI_STABILIZATION/KET_QUA_KIEM_THU.md)

## CK07.3.4 · 20/12/2026 · Mô phỏng mạng

Đã tích hợp frontend và build. 653 + 10 Java, 352/352 UI, 20/20 phiên nhanh, 67 bước Lab, 20 chương tự động, ổn định 900,544 s với thời gian ghi giới hạn. **Trước FIX, chưa nghiệm thu** do Replay lớn trả 502 tại gateway 8 MiB. Chưa đổi Java, chưa thử F6 GUI hoặc LAN vật lý. [Kiểm thử](CUOI_KY/CK07_3_4_NETWORK_ANIMATION/KET_QUA_KIEM_THU.md) · [Giới hạn](CUOI_KY/CK07_3_4_NETWORK_ANIMATION/LOI_DA_SUA_VA_CON_TON_TAI.md).

## CK07.3.4-FIX · 20/12/2026 · Đóng lỗi Replay 502 trên một máy

Phân trang cho giao diện, chuyển tiếp có giới hạn riêng cho GET Replay cũ. Đã xác minh 20.000 frame, 32 MiB dữ liệu sự kiện, 64 MiB bị từ chối 413. Phiên thật 1.632 frame khớp SQLite. Soak 902,156 s, 288/288 SSE, 653 + 10 Java, 352 UI, 67 bước, 20 chương. Còn kiểm tra trực tiếp desktop và LAN vật lý. [Kết quả](CUOI_KY/CK07_3_4_NETWORK_ANIMATION/KET_QUA_KIEM_THU.md) · [Giới hạn](CUOI_KY/CK07_3_4_NETWORK_ANIMATION/LOI_DA_SUA_VA_CON_TON_TAI.md).


## CK07.3.5-FINAL ngày 20/12/2026

Hoàn tất các lượt kiểm thử tự động một laptop của Launcher. Java 653 assertions, fault injection 10, UI 352/352, chọn phiên 20/20, 67 bước Protocol Lab, 20 chương Guided Demo và soak 902,965 giây đạt. Truyền 16/128/256 MiB và recovery qua Launcher có hash hợp lệ. Desktop native và DPI Windows thực còn BLOCKED do helper chưa kết nối. Giao diện chờ người dùng duyệt. Chưa chuyển CK07.3.6. [Nhật ký chi tiết](CUOI_KY/CK07_3_5_LAUNCHER/KET_QUA_KIEM_THU.md).


## CK07.3.5-FINAL.2 ngày 20/12/2026

Đã xử lý 30 điểm giao diện theo số đo HTML và kiểm tra desktop Windows thật bằng Java Robot. Sửa active cũ gây báo ready sớm và Enter trên nút. Các lượt hồi quy mới đạt 653 Java assertions, 10 storage checks, 352 UI, 20 chọn phiên, 67 bước Protocol Lab, 20 Guided Demo và Replay lớn. Native 99 assertions, 10 vòng chuyển 3→2→0, 30 tổ hợp layout/DPI mô phỏng và 20 vòng lifecycle trên source cuối đạt. Soak 901,889 giây dùng cùng logic giám sát, các patch Enter/bố cục nhỏ được kiểm tra riêng với delta được lưu. Truyền 16/128/256 MiB và recovery có hash A/B/R khớp. Đã lưu ảnh Launcher cạnh Dashboard cùng phiên. Một trace Robot cũ chưa xác định nguyên nhân được giữ để theo dõi. Chưa nghiệm thu DPI Windows vật lý khác 100%, LAN vật lý hoặc NetBeans F6 GUI. [Nhật ký](CUOI_KY/CK07_3_5_LAUNCHER/KET_QUA_KIEM_THU.md). Chưa chuyển CK07.3.6.


Bổ sung FINAL.2: runtime sao chép vật lý trong đường dẫn Unicode đã tái hiện lỗi java.dll trực tiếp; bootstrap khởi động, GUI và restart HTTP 200 khi không có Java trong PATH. Sandbox đã dọn, D còn 15.38 GiB. Chi tiết: `CUOI_KY/CK07_3_5_LAUNCHER/evidence/final2/physical-runtime.json`. Không commit/push.

## CK07.3.6 — 20/12/2026 — Tổng kiểm thử trên một laptop

Đã hoàn tất các lượt chạy và lưu hồ sơ kỹ thuật tại [CUOI_KY/CK07_3_6_SYSTEM_VALIDATION/01_TONG_KET_KIEM_THU.md](CUOI_KY/CK07_3_6_SYSTEM_VALIDATION/01_TONG_KET_KIEM_THU.md). Clean Maven offline Java21 cuối đạt663 assertions (653 cũ +10 mới), fault injection ổ đĩa10/10;352 tổ hợp viewport,2112 tổ hợp Chrome zoom thật,20 lượt chọn phiên,12 Lab/67 bước và20 chương Guided. Truyền nhiều định dạng, biên0 byte đến1 GiB, ba thuật toán, failover/recovery và hash độc lập; Replay32 MiB/20000 frame và biên8 MiB đã kiểm tra. Soak source cuối 1802.716s,575 mẫu; không cộng với soak trước sửa.

Sửa lỗi đã xác nhận tại LocalAdminGateway: bảo toàn Sec-Fetch-Site và kiểm tra Origin API trước khi rewrite; có test trước/sau. Không thay cơ chế mật mã hay nghiệp vụ truyền tệp. Giữ các thay đổi chưa commit từ trước; không đổi main/tag/HEAD. Một helper Robot chỉ thêm trace, không thay thao tác hoặc timeout.

Benchmark mới60 cặp có warm-up, đảo thứ tự;132 lượt kể cả warm-up, hash đúng, droppedDelta0. Replay có chi phí: trung vị chênh lệch từng cặp wall khoảng+17,6%, biến thiên lớn; không kết luận zero overhead. Lượt benchmark đầu có fixture cũ bị retention xóa đúng, đã sửa harness và tiếp tục phần còn thiếu.

**Chưa đủ điều kiện đề xuất chuyển CK07.3.7 vô điều kiện:** còn một lần restart Unicode thất bại chưa đủ log phân loại, hai lần clean build lỗi UDP ngắt quãng, một click Robot không nhận ActionEvent; các lượt sau đạt không được coi là đã sửa nguyên nhân. Chi tiết và FAIL lịch sử ở [danh sách lỗi](CUOI_KY/CK07_3_6_SYSTEM_VALIDATION/11_LOI_DA_SUA_VA_CON_TON_TAI.md). F6 GUI, LAN vật lý, Windows DPI ngoài100% và association hệ điều hành chưa nghiệm thu, chuyển checklist CK07.4; không tuyên bố mọi điều khiển đều được chứng minh chỉ nhờ inventory.

Bộ thử mới: `target/CK0736 Launcher/START_TEST.bat`, A32231/B32232/R32233, runtime đi kèm; `STOP_TEST.bat` dừng đúng node do bộ thử quản lý. Không tạo ZIP/Portable phát hành, không sửa Office/FINAL, không quay video, không commit/push. Sandbox tổng hợp đã dọn sau lưu receipt, giữ bộ thử và minh chứng. Ổ D đầu lượt 15.38 GiB, cuối khoảng15.31 GiB; không tuyên bố chênh lệch toàn ổ là dung lượng xóa riêng của cleanup. Receipt dọn cuối ghi rõ giới hạn đếm của lượt dọn đầu bị dừng ở assertion dấu phân cách đường dẫn.


## CK07.3.6-FIX — 20/12/2026 — SẴN SÀNG CÓ ĐIỀU KIỆN

Đã chạy lại clean Maven offline663 assertions, storage10 và thêm8 assertions JavaScript. Sửa tối thiểu engine.js: tránh hai lần vẽ canvas trong một tick; browser thực360→180 draw/180 tick, giữ20000 Replay frame. JAR chỉ khác engine.js; Gateway CK736-S01 và các regression giữ nguyên byte. Hồi quy web352 viewport, chọn phiên20, Lab12/67, Guided20 và Replay32 MiB/HTTP502 có receipt mới.

Unicode100 vòng phân nhóm: {'PASS': 100}; UDP100: {'PASS': 100}, có thêm API auto-scan/restart; Robot: {'PASS': 30}. Không tự đóng nguyên nhân ba lỗi lịch sử chưa được chứng minh.18 FAIL gốc giữ nguyên trạng thái và bổ sung retest cụ thể. GDI/USER đo hữu hạn; chưa khẳng định không leak dài hạn.

Benchmark main128 MiB20 cặp mỗi phiên bản: trung vị phần trăm wall theo cặp trước4.21%, sau7.85%; có warm-up và đảo ON/OFF, giữ mẫu bất lợi. Không so trực tiếp với17,6%64 MiB cũ. Soak source cuối1802.537s, không cộng các lượt cũ. Runtime cố định và loopback cho ordinary tests, ngoại lệ Unicode có kiểm soát; không sửa Firewall, không bấm Allow hoặc cấp Public.

Ổ D trước 15.306 GiB, sau dọn9.514 GiB. Sandbox của lượt đã dọn theo receipt, giữ JAR/bộ thử. Không commit/push, không ZIP/Portable phát hành, Office hoặc video; không chuyển CK07.3.7. [Nhật ký](CUOI_KY/CK07_3_6_FIX/01_TONG_KET_FIX.md), [giới hạn](CUOI_KY/CK07_3_6_FIX/09_LOI_VA_GIOI_HAN_CON_LAI.md), [chạy thử](CUOI_KY/CK07_3_6_FIX/10_DANH_GIA_SAN_SANG_PORTABLE.md).

Soak: 1 console/exception event ch?a ph?n lo?i do thi?u stack g?c; 20/20 reload b? sung PASS, kh?ng c? l?i m?i. Ch?a ch?ng minh nguy?n nh?n s? ki?n c?.


## CK07.3.6-CLEANUP — 20/12/2026

Đã kiểm toán và dọn 59 file nhóm A: fixture benchmark tổng hợp kiểm chứng byte/SHA, cache Chromium test và 16 manifest giả lập ObservabilityTest. Project loại trùng hardlink 7.220 → 6.685 GiB; ổ D 9.491 → 10.026 GiB ở mốc đo. Xóa 0.544 GiB dữ liệu không cộng đôi hardlink; NTFS AllocationSize sau dọn 6.709 GiB, chưa đo AllocationSize trước dọn.

Giữ nguyên source, mọi thay đổi cục bộ, HEAD/main/tag, hồ sơ, ZIP, bộ nghiệm thu CK0736 với runtime/JAR/START_TEST/STOP_TEST. Giữ Receiver/checkpoint/SQLite/identity của sandbox tạm dừng, chỉ bỏ fixture nguồn có thể tái tạo và cache đã chứng minh. 14385 file bảo vệ khớp SHA, JAR CRC/resource và Java 21 modules đạt; không chạy lại benchmark/soak/GUI và không sửa logic. Chênh lệch trống 5,790 GiB trước đây chưa đối soát đầy đủ, không quy hết cho project. Nhóm C giữ chờ duyệt. [Kiểm toán](CUOI_KY/CK07_3_6_CLEANUP/KIEM_TOAN_DUNG_LUONG.md), [đã dọn](CUOI_KY/CK07_3_6_CLEANUP/DANH_SACH_DA_DON.csv), [giữ/C](CUOI_KY/CK07_3_6_CLEANUP/DANH_SACH_GIU_LAI.md), [checklist Portable](CUOI_KY/CK07_3_6_CLEANUP/CHECKLIST_TRUOC_PORTABLE.md). Chưa triển khai CK07.3.7, không commit/push, ZIP, Office hay video.


## CK07.3.6-NETBEANS — 20/12/2026

Đã đổi Run Project F6 sang DesktopMain → shared Launcher Swing qua bootstrap chung. Mapping cũ chạy Main với RunSourceA/HTTP8081/data-netbeans-A;15/15 assets đang phục vụ8081 khớp source, không có bằng chứng giao diện cũ. Giữ mode HTTP học tập chủ động riêng; không đổi backend/frontend/bảo mật hoặc giao diện đã duyệt.

Đã sửa Unicode argv/classpath Cp1252 bằng alias ASCII đã kiểm tra đích/owner, race copy guide khi nhiều Run, và vòng đời bootstrap/UI/supervisor development. JDK phát triển do Maven truyền, không phụ thuộc runtime/JAR checkpoint cũ, không copy runtime. 675 assertions Java=663 cũ+12 mới, storage10, Engine8;352 layout,20 selection,12 Lab/67 bước,20 Guided;10 Run/cancel Maven JDK22,8 Run đồng thời chỉ1 UI/0 auto node,74 checks component/20 cửa sổ/10 vòng node,7 đường dẫn+2 Maven source-layout,100 UDP. Soak source cuối1800.057s/576 mẫu,0 console error,peak1 SSE;16/128/256MiB hash A/B/R đúng. Không cộng đơn vị. Có FAIL/harness/BLOCKED lịch sử trong ma trận, giữ retest riêng.

NetBeans F6 GUI/Debug/native Robot/native Chrome zoom/FileChooser/Explorer chưa nghiệm thu vì desktop tool native pipe không khả dụng; LAN vật lý NOT RUN. Không dùng CLI/component render thay GUI acceptance. Cần người dùng dừng lượt HTTP cũ nếu còn giữ8081, đóng/mở lại project và F6 xác nhận Launcher; xem[hướng dẫn hiện hành](CUOI_KY/CK07_3_6_NETBEANS/HUONG_DAN_NETBEANS_F6.md),[kết quả kỹ thuật](CUOI_KY/CK07_3_6_NETBEANS/KET_QUA_KIEM_THU.md),[ma trận](CUOI_KY/CK07_3_6_NETBEANS/MA_TRAN_KIEM_THU.csv),[ảnh](CUOI_KY/CK07_3_6_NETBEANS/images/00_TONG_HOP.png).

Đã dọn sandbox test kết thúc, giữ build/JAR/fixture source/receipt; D đầu10.020GiB, cuối khoảng9.905GiB, min quan sát qua samples5.618GiB (không đồng nghĩa đo liên tục từng thời điểm). Node người dùng13104/Maven16948/NetBeans18460 giữ nguyên tại lần xác minh. Main/tag/HEAD giữ, không stage/commit/push, không Portable/ZIP/Office/video. Chưa chuyển CK07.3.7; sẵn sàng có điều kiện sau xác nhận F6 GUI.


## CK07.3.6-RECOVERY-FINAL — cập nhật 20/12/2026

Đã hoàn tất phần tự động khả thi trên một laptop: 681 assertions Java (675+6), Launcher 74, Web 352/352, 10 kịch bản UI, 2 sự cố, 5 vòng đời tin cậy và audit cuối PASS. Giữ CLI 10/10, Unicode 7/7 và các minh chứng hợp lệ; Lab 12 bài/67 bước, Guided 20 chương. Không cứu hộ lại từ đầu.

Đã tái hiện timeout Replay ở nhánh ghi TLS virtual thread trên JDK21 Windows; pool platform giới hạn riêng cho Replay nguyên khối đã qua boundary 8–32 MiB, 20.000 frame và hồi quy phân quyền/giới hạn. Đã sửa trang nhật ký dùng snapshot SSE thiếu sự kiện làm mất vị trí cuộn; sửa thêm focus/POST của harness. Ba tệp source/test thay đổi có hash trước/sau; backup gốc vẫn 108/108, working tree 105 giữ nguyên + 3 sửa có phép.

Soak mới 1.802,728 giây/576 mẫu, 0 lỗi JavaScript, peak1 SSE. 128 MiB Round-robin A58/B70;256 MiB Adaptive A128/B128;16 MiB Rarest-first A8/B8; hash độc lập A/B/R đúng. Benchmark 132 phép đo hợp lệ,20 cặp+2 warm-up/nhóm,0 droppedDelta; Recording chênh median theo cặp +7,4% nhưng biến thiên lớn, không zero overhead. Lịch sử gián đoạn benchmark được giữ, không cộng dồn soak.

Mọi QA temp/profile/fixture/java.io.tmpdir ở D, heap giới hạn và nhóm chạy tuần tự. Đã dọn sandbox hoàn tất, không còn tiến trình QA thuộc root này; D cuối khoảng8,83GiB, min quan sát trong soak7,527GiB. Giữ build/công cụ và evidence cần thiết. NetBeans F6 GUI **BLOCKED** vì native pipe os error2; LAN vật lý **NOT RUN**. Không dùng CLI thay GUI acceptance.

Git index/branch/HEAD/main/tag giữ nguyên; **87 staged deletions cũ chưa tự xử lý**. Chưa commit/push,Portable/ZIP,Office/slide/video hoặc CK07.3.7. Chi tiết, hash, backup, giới hạn và cách tiếp tục: [checkpoint hiện hành](CUOI_KY/CK07_3_6_RECOVERY_FINAL/CK0736_RECOVERY_FINAL_PROGRESS.md),[receipt tổng hợp](CUOI_KY/CK07_3_6_RECOVERY_FINAL/evidence/validation-final.json).


## CK07.3.6-GIT — nguồn tái tạo, 21/12/2026

87 staged deletions đã xử lý theo đường dẫn sau backup:85baseline+2bản sửa hợp lệ,0thiếu; không ghi đè source. Main/tag giữa kỳ giữ nguyên. Source108tệp so với RECOVERY-FINAL không đổi; bổ sung đầy đủ nguồn Launcher/test/script ngoài baseline.

Đã clean build từ staged Git tree ngoài project:681assertions;Engine8/storage10/Launcher74,7UnicodeDevRoot,Web352,Protocol12/67,Guided20,Replay32MiB/20.000frame và20catalog độc lập PASS. Không dùng target/JAR/khóa/database cũ. Đồng bộ build.ps1 với Maven; có verify_source_tree.py và hướng dẫn F6 công khai. Giữ FAIL giới hạn2CPU của fixture TLS chung JVM; CPU thực PASS,không tăngtimeout. Lượt catalog tức thời FAIL thiếu response được giữ lịch sử; harness nay quan sát healthonline trướcassert,không sửa sản phẩm.

Các thay đổi tài liệu giữa kỳ cũ được giữ ngoài commit source. Không nghiệp vụ mới/Portable/ZIP/Office/video/CK07.3.7. Native F6 người dùng báo chạy thành công, chưa có quan sát GUI tự động; LAN vật lý chưa nghiệm thu lại. Chi tiết tái tạo và giới hạn: [ghi chú Git](docs/progress/PROMPT_CK07_3_6_GIT.md). Trạng thái commit/remote thực tế phải kiểm Git log và receipt checkpoint, không dùng mô tả dự kiến thay bằng chứng push.


## CK07.3.6-FINAL-FIX — Kết quả QA cuối

- Ngày: 2026-12-21T23:33:32+07:00; **CONDITIONALLY READY**, chưa chuyển CK07.3.7.
- Bốn lỗi sản phẩm đã sửa/retest; Java 1.096 kiểm tra, disk 10, Engine 8; Web 352/352, layout CDP 2.112/2.112, Lab 12/67, Guided 20.
- Replay 20/20; benchmark 360 lượt hợp lệ, 45 E cũ giữ riêng do thiếu chứng cứ timing; soak mới 1802.897 giây và ba tệp đúng SHA-256.
- Native F6 GUI/FileDialog/Explorer/DPI còn BLOCKED-NATIVE; chưa kiểm ACL thật. Không coi CLI/CDP là nghiệm thu native.
- Không commit/push/Portable/Office/video; giữ thay đổi ngoài phạm vi.
- [Báo cáo](CUOI_KY/CK07_3_6_FINAL_FIX/BAO_CAO_FINAL_FIX.md) · [Progress](docs/progress/PROMPT_CK07_3_6_FINAL_FIX.md) · [Checkpoint](CUOI_KY/CK07_3_6_FINAL_FIX/CHECKPOINT.md).



<!-- CK0736-FINAL-VERIFY-PUBLIC -->
## CK07.3.6-FINAL-VERIFY — 22/12/2026

- Sửa phát hiện nguồn HTTPS rỗng, phân loại lỗi đường dẫn/tệp khóa, snapshot Replay phiên ngắn, nhãn benchmark và thông báo quyền truy cập. Giữ thuật toán, giao thức và xác thực.
- Clean Maven: 1.079 assertions + 17 ca DeviceRegistry; Disk 10, Engine 8, Web 352, layout/zoom mô phỏng 2.112; Lab 12/67, Guided 20, Replay 20 và fixture 32 MiB/20.000 sự kiện đều PASS.
- Launcher 45 admin + 94 lifecycle checks, 30 chu kỳ CLI; Unicode 7/7 đúng 74 class hiện hành; ACL/khóa Windows 27 kiểm tra PASS. F6 GUI/FileDialog/Explorer/DPI Windows native: BLOCKED-NATIVE.
- Benchmark: 315 non-E giữ lại theo audit + 45 E mới = 360 hợp lệ; có đủ chứng cứ nguồn trở lại/đóng góp, 63 nhóm và 147 kiểm tra biểu đồ. Profile HTTP loopback có forwarder Java, giới hạn E 1/8/16 MiB/s; không suy ra LAN vật lý hoặc Adaptive luôn nhanh hơn.
- Soak mới 1801.340329 giây, 576 mẫu, 0 lỗi JS/Console, SSE peak 1. Tệp 16/128/256 MiB hoàn tất, hash A/B/R độc lập khớp; checkpoint trước dừng 32, sau phục hồi 33, cuối 128 (A60/B68).
- Backup nguyên bản 283/283 và 15 video giữ hash. Raw/ảnh/DB/khóa/backup/checkpoint riêng không đưa lên Git. Chưa tạo Portable, ZIP, video, hồ sơ Office hoặc CK07.3.7.
- Commit source 8bedb87 đã push/fetch khớp remote; clone trực tiếp GitHub target trống đã clean build, Launcher, UI và A/B/R mTLS/tệp 4 MiB/hash PASS, 74 class khớp bản đo. CONDITIONALLY READY do native GUI còn chờ; commit ghi nhận chỉ đổi tài liệu. Chi tiết: [tiến độ kỹ thuật](docs/progress/PROMPT_CK07_3_6_FINAL_VERIFY.md).
<!-- /CK0736-FINAL-VERIFY-PUBLIC -->


<!-- CK0736-VIDEO-REFRESH -->
## CK07.3.6-VIDEO-REFRESH — 22/12/2026

Đã xuất bốn video quay lại, tổng hợp 13 phần dài 485 giây và hai mẫu giọng Việt neural kèm hai preview. Replay 16/16 khối, A8/B8, hash khớp, không khoảng trống; benchmark đối chiếu 360 lượt/45 lượt E. Source, 15 video cũ và Git index giữ nguyên.

FileDialog/Explorer native chưa xác minh do desktop pipe không khả dụng; dùng phương án đường dẫn/Chrome đã cho phép. Có hai giọng NamMinh và HoaiMy, chưa có giọng nam thứ hai độc lập và chưa khẳng định giọng miền Nam. Chờ người dùng duyệt giọng; chưa làm voice toàn bộ video. Không commit/push, không sửa Office hoặc Portable.

[Tiến độ kỹ thuật](docs/progress/PROMPT_CK07_3_6_VIDEO_REFRESH.md) · [Video và MP3](DEMO_VIDEO_NHOM_6/CK07.3.6-VIDEO-REFRESH/README_REFRESH.md).


<!-- CK0736-VOICE-V2 -->
## CK07.3.6-VOICE-V2 — 22/12/2026

Đã hoàn tất hai mẫu giọng V2 local và preview khoảng30giây theo yêu cầu bổ sung. Giữ nguyên audio/script đầu vào, source và video. Dữ liệu giọng, mô hình, venv và cấu hình chỉ lưu riêng tại D:/VOICE_NHOM_6, không đưa vào Git. Đã xử lý tương thích DLL CPU bằng build lại cùng phiên bản cho AVX2. Kiểm tra tự động PASS; chờ người dùng nghe duyệt, chưa tạo voice toàn bộ video. Không commit/push.

[Tiến độ kỹ thuật](docs/progress/PROMPT_CK07_3_6_VOICE_V2.md).


## CK07.4-VIDEO-VOICE-FINAL — 22/12/2026

Đã xuất hai videoV2 dài485giây,13audio riêng,MP3/WAV,126phụ đề và kịch bản. Giải mã/CFR/âm lượng/hash đạt kỹ thuật; đã kiểm tra khung hình và sửa lệch Live RECOVERY. **Chờ nghe duyệt phát âm/ngữ điệu; ASR còn nhận nhầm.** Không sửa source, commit/push, Portable/ZIP/Office. [Tiến độ](docs/progress/PROMPT_CK07_4_VIDEO_VOICE_FINAL.md) · [Bàn giao](DEMO_VIDEO_NHOM_6/CK07.4-VIDEO-VOICE-FINAL/BAN_GIAO.md).


## CK08.3-REPORT-REBUILD — 22/12/2026

Đã hoàn thiện Word/PDF chính 59 trang (từ 129), 40 hình/cụm, 24 bảng và 23 tài liệu tham khảo; đủ 11 chức năng, 12 Lab/67 bước và 20 chương Guided. Có ma trận Excel, CSV benchmark 360 lượt/63 nhóm và phụ lục mã nguồn đầy đủ riêng 218 trang. Đã cập nhật field bằng Word, render/kiểm tra bố cục và bảo toàn hash source/video/bản gốc; không sửa sản phẩm hoặc Git index, không commit/push. Còn thông tin cá nhân cần điền, nghiệm thu native/LAN và xác nhận hình thức in phụ lục; không coi là đã hoàn tất những mục đó.

[Tiến độ kỹ thuật](docs/progress/PROMPT_CK08_3_REPORT_REBUILD.md) · [Bàn giao/kiểm tra](CUOI_KY/CK08_3_REPORT_REBUILD/05_KIEM_TRA/KET_QUA_KIEM_TRA_DINH_DANG.md) · [Checkpoint](CUOI_KY/CK08_3_REPORT_REBUILD/05_KIEM_TRA/CHECKPOINT.md).

## CK08-FINAL — 22/12/2026

Hoàn thiện đúng bản 59 trang thành Word/PDF 63 trang, 47 hình, 27 bảng nội dung và 23 nguồn; bìa theo mẫu NHÓM5 nhưng nội dung Nhóm 6/CMP180, đủ thông tin thành viên đã xác minh. Đã đối chiếu từng hình 73/73 và bảng 39/39 bản 129, bổ sung bảy hình/ba bảng cần thiết; ma trận FINAL 11 sheet, thumbnail và backup bản trước sửa. Phụ lục nguồn 218 trang giữ riêng, 60 hash nguồn khớp. Word cập nhật field, PDF render và kiểm tra bố cục; benchmark 360 lượt/63 nhóm tính đối chiếu lại, không chạy đo mới. Source 97 hash, Git index/main/tag và hai video voice bảo toàn; không commit/push. Còn giảng viên/năm học/ngày ký/chữ ký, xác nhận cách đóng phụ lục và nghiệm thu native/LAN hiện tại. Dừng chờ duyệt CK08-FINAL.

[Tiến độ](docs/progress/PROMPT_CK08_FINAL_BAO_CAO.md) · [Bàn giao](CUOI_KY/CK08_FINAL_BAO_CAO_NHOM_6/04_KET_QUA_RA_SOAT_FINAL.md) · [Checkpoint](CUOI_KY/CK08_FINAL_BAO_CAO_NHOM_6/_kiem_tra/CHECKPOINT.md).

## CK09 — PowerPoint cuối kỳ (22/12/2026)

Đã tạo bài theo template HUTECH gốc: 30 slide chính + 5 Hidden, 35 Notes; dự kiến nói 14 phút 15 giây, video có sẵn 8 phút 05 giây mở riêng. Có 17 ảnh giao diện hiện hành đủ 11 chức năng, 11 slide sơ đồ native và 1 chart native/workbook với 9 trung vị E-return đối chiếu raw 360 lượt/63 nhóm. Đã mở/lưu/render bằng PowerPoint COM, xem toàn bộ slide, xuất PDF 35 trang, 35 PNG và thumbnail 6 trang; Excel đối chiếu 8 sheet. 26 kiểm tra bàn giao PASS, không phải kiểm thử sản phẩm mới.

97 hash source/cấu hình, template/hồ sơ và video gốc bảo toàn; Git index/main/tag/HEAD không đổi. Không sửa báo cáo CK08-FINAL, source hoặc video; không commit/push/ZIP/Portable. Tên giảng viên để trống; chưa nghiệm thu máy chiếu/Presenter View/Edit Data GUI hoặc F6/LAN vật lý mới. D còn khoảng 9,239 GiB. Dừng CK09 chờ duyệt, chưa chuyển CK10.

[Tiến độ](docs/progress/PROMPT_CK09_POWERPOINT_CUOI_KY.md) · [Bàn giao/QC](CUOI_KY/CK09_POWERPOINT_CUOI_KY_NHOM_6/06_KET_QUA_KIEM_TRA_POWERPOINT.md) · [PowerPoint](CUOI_KY/CK09_POWERPOINT_CUOI_KY_NHOM_6/01_LAN_TRANSFER_PRO_NHOM_6_FINAL.pptx).

## CK09-FINAL — PowerPoint FINAL V2 (22/12/2026)

Đã tinh chỉnh trực tiếp bản CK09 và sao lưu nguyên vẹn: giữ 30 chính + 5 Hidden, 35 Notes, 17 ảnh nguồn, dự kiến nói 14:15 chưa tính video 8:05. Nâng sơ đồ kiến trúc/giao thức, tách restart R thành nhánh riêng khỏi Failover; phóng vùng ảnh UI, tăng chart/nhãn số, slide demo có Play/08:05; soak hiện ≈30 phút, 576 mẫu, 0 lỗi, số chính xác trong Notes. Có 27 hiệu ứng Fade theo bấm trên 7 slide; đã chạy 27/27 click trong windowed Slide Show PowerPoint COM; 35 chuyển cảnh Fade 0,4 giây, không tự chuyển.

Đã xem cả 35 slide, sửa chồng chữ/crop; PDF 35 trang, PNG 35 Full HD, thumbnail 6 trang, so sánh 16 trang. 30 kiểm tra tài liệu PASS; chart/workbook khớp raw benchmark có sẵn. Source/báo cáo/template/video/CK09 cũ và Git index/main/tag/HEAD giữ nguyên, không commit/push; không tạo ZIP/Portable/video hoặc chạy test truyền tệp mới. D còn khoảng 9,323 GiB. Tên giảng viên để trống; máy chiếu/Presenter View/Edit Data GUI cần nhóm tự thử, F6/LAN hiện hành chưa thay trạng thái. Dừng CK09-FINAL chờ duyệt.

[Tiến độ](docs/progress/PROMPT_CK09_FINAL_POWERPOINT.md) · [Bàn giao/QC](CUOI_KY/CK09_FINAL_POWERPOINT_NHOM_6/06_KET_QUA_KIEM_TRA_FINAL.md) · [PPTX V2](CUOI_KY/CK09_FINAL_POWERPOINT_NHOM_6/01_POWERPOINT_LAN_TRANSFER_PRO_NHOM_6_FINAL_V2.pptx).


## CK10-FINAL – Kịch bản và bộ phản biện (22/12/2026)

Đã soạn 9 Word/PDF (145 trang), 120 câu phản biện/12 chủ đề, 60 câu nhanh, 20 trích code, Excel phân công và 4 tài liệu cá nhân. Phân công Toàn 1–7, Huy 8–15, Tú 16–23, Vũ 24–30. A dự kiến 22:55, B 14:43 gồm video/chuyển phần; cần tập đo thực tế. Đã mở Word, xuất PDF, render/kiểm tra bố cục; ZIP CRC/hash đúng 20 tài liệu. 113 tệp đầu vào bảo vệ không đổi; không sửa source/PPT/report/video, không commit/push, chưa CK11. Không nghiệm thu lại F6 GUI hay LAN vật lý trong giai đoạn tài liệu.

[Chi tiết và giới hạn](docs/progress/PROMPT_CK10_FINAL_THUYET_TRINH_PHAN_BIEN.md) · [Bộ CK10](CUOI_KY/CK10_FINAL_THUYET_TRINH_PHAN_BIEN_NHOM_6/08_KET_QUA_KIEM_TRA_TAI_LIEU.md)


## CK10.3 – Hướng dẫn demo trực tiếp một laptop (22/12/2026)

Đã tạo 7 Word/PDF tổng 87 trang (chính 41, sổ tay 3, checklist 1), 50 tình huống, 34 mục xử lý sự cố, Excel 10 sheet, 21 ảnh và ZIP tài liệu 37 tệp/9,164 MiB đã kiểm CRC/hash. Source/cấu hình và hồ sơ cũ 127 hash nguyên vẹn; Git index/HEAD/main/tag không đổi.

Lượt nhẹ mới: 3 JVM loopback riêng, J-PAKE/mTLS, Unicode 4 KiB một nguồn; đa nguồn 16 MiB A4/B12, WAITING và RECOVERY 10/16, cuối 16/16/hash A/B/R khớp. Chrome headless mở UI/Lab/Guided, ảnh A/B thật; ghi phiên và mở Replay, chưa full play/seek. Npcap/dumpcap liệt kê được loopback, chưa capture mới. F6 GUI/FileDialog/Explorer/máy chiếu chưa xác minh native. Không chạy benchmark/soak/hồi quy lớn, không sửa source hay video; không commit/push. Đã dọn sandbox/DB/khóa test và dừng đúng tiến trình của lượt này; D còn9,833 GiB.

[Chi tiết](docs/progress/PROMPT_CK10_3_HUONG_DAN_DEMO_TRUC_TIEP.md) · [Bộ tài liệu và giới hạn](CUOI_KY/CK10_3_HUONG_DAN_DEMO_TRUC_TIEP_NHOM_6/10_KET_QUA_KIEM_TRA.md). Nhóm tự tập native và đo thời gian; dừng CK10.3 chờ duyệt, chưa CK11.

## CK10-CLEANUP — Kiểm toán dung lượng (22/12/2026)

Đã dọn 1,417 tệp dư thừa (2.113 GiB logic); NTFS project giảm khoảng 1.914 GiB, D còn 11.736 GiB tại mốc đo. 47,493 hash tệp giữ lại khớp; HEAD/index/main/tag/branch/worktree giữ nguyên. Biên dịch 35 Java chính, HTTP/UI 2 JVM loopback và tải nhỏ/hash, Launcher CLI check đều đạt; không phải F6 GUI/LAN vật lý mới. Giữ SQLite/checkpoint, demo, rescue backup, runtime cần thiết, các bản FINAL và 13 clip/giọng chính thức. Bản 59/129 gốc và PPT V1/assets còn phụ thuộc authoring nên giữ. 15 mục xem xét riêng; chưa xác định thêm dung lượng xóa an toàn. Không commit/push/Portable/video, dừng CK10-CLEANUP.

[Chi tiết](docs/progress/PROMPT_CK10_CLEANUP.md) · [Kiểm toán](CUOI_KY/CK10_CLEANUP/01_TONG_KET_DON_DẸP.md).


## CK10-CLEANUP-FINAL — Dọn chọn lọc (22/12/2026)

Đã dọn 3,433 tệp fixture cũ, 1,254 SQLite trong 112 sandbox được dọn chọn lọc; NTFS giảm thêm 2.190 GiB, tổng hai đợt khoảng 4.104 GiB, D còn 13.926 GiB tại mốc đo. Boundary nhiều kích thước và dense 20.000 frame được phân biệt, chỉ xóa dữ liệu nhân tạo có script tái tạo; giữ receipt/JSON/benchmark/source. 44,060 hash còn giữ khớp; Git HEAD/index/branch/main/tag không đổi. Smoke mới biên dịch 35 Java, HTTP/UI 2 JVM loopback, tải nhỏ/hash đạt; ba mẫu 16/128/256 MiB A/B/R vẫn hoàn tất/hash đúng. Giữ Launcher/data có lịch sử, NetBeans, TLS, recovery-final, runtime/model, FINAL và hai ZIP còn nội dung chưa khớp. Không sửa source, không Clean project, không commit/push/Portable/video; chưa CK11.

[Chi tiết](docs/progress/PROMPT_CK10_CLEANUP_FINAL.md) · [Báo cáo và CSV đợt 2](CUOI_KY/CK10_CLEANUP/07_KET_QUA_DON_CHON_LOC_DOT_2.md).


## CK10-SAFE-BUILD — Dữ liệu bền vững ngoài Clean (23/12/2026)

CONDITIONALLY READY. Đã chuyển F6 data sang app-state/desktop và bảo toàn 466 thành phần target không tái tạo ở local-state/legacy-target; runtime Temurin 21.0.13.1, rescue và dữ liệu cũ giữ riêng. Backup chọn lọc độc lập tại D:/LAN_TRANSFER_BACKUPS/CK10_SAFE_BUILD_20261223, 8.121 tệp/2,653 GiB và source-before; không sao toàn project.

Ba chu kỳ sandbox có dữ liệu và một Clean/Build gốc thật PASS. Maven Clean trở về default output với followSymLinks=false; NetBeans Clean/Build/Rebuild khai báo rõ clean/package/clean package, F6 vẫn DesktopMain/Launcher. Bổ sung guard persistent root/canonical junction, default Main chạy từ vùng Clean, legacy DB và working directory; build PowerShell dùng cache có checksum/-Offline. Source Launcher/RUN/guide giữ nguyên byte, đã tách hardlink để bảo vệ fixture.

Source cuối: 22 lớp Maven, 1.090 assertions +17 ca DeviceRegistry; Disk10, Engine8, ACL27, UI352, Lab12/67, Guided20, Replay, đa nguồn 2/16/128/256 MiB, WAITING/Recovery/hash và sáu Unicode + một cross-drive đều đạt. Giữ log bất lợi/harness errors đã xử lý; không tăng timeout. 12 SQLite integrity/ledger bảo toàn; 25.560 tệp bảo vệ và 8.121 backup đã đối chiếu, thêm audit media/Office/benchmark. Probe-only metadata/PKCS12 được ghi dấu vết và hoàn nguyên snapshot lạnh, khóa/tập trust không đổi.

F6 GUI native chưa nghiệm thu mới: Computer Use báo native pipe unavailable. CLI/Chrome loopback không thay thế GUI hoặc LAN vật lý. Hướng dẫn yêu cầu dừng node trước Clean và mở lại project/RunDefault. Sandbox mới đã dọn, giữ receipt/ảnh; không đổi Word/PDF/PPT/video, không Portable/ZIP, không commit/push hoặc index/refs.

[Hồ sơ và 18 câu trả lời](CUOI_KY/99_LUU_TRU_KY_THUAT/CK10_SAFE_BUILD/01_TONG_KET_SAFE_BUILD.md) · [F6](CUOI_KY/99_LUU_TRU_KY_THUAT/CK10_SAFE_BUILD/05_HUONG_DAN_NETBEANS.md) · [Nhật ký](docs/progress/PROMPT_CK10_SAFE_BUILD.md). Dung lượng cuối ghi trong final-state.json; mốc trước project lấy từ CK10-ORGANIZE, không giả số đo đầu lượt.


## CK10.3 FINAL ngày 23/12/2026

Trạng thái: **CONDITIONALLY READY**, chưa chuyển CK11. Bộ [hướng dẫn demo FINAL V2](CUOI_KY/06_HUONG_DAN_DEMO/CK10_3_FINAL_V2/10_TONG_KET_KIEM_THU.md) tách riêng, giữ nguyên CK10.3 gốc, CK08/CK09/CK10-FINAL, video và backup Safe-Build.

- Xác nhận và sửa lỗi Dashboard khi hơn 8 phiên: snapshot chỉ ưu tiên `running` làm WAITING/RECOVERY rơi khỏi danh sách. `DashboardState.visibleJobs` giữ ưu tiên việc chưa kết thúc và phiên mới; `LanNode` dùng hàm này, giữ giới hạn/allowlist/tổng số.
- Clean/Build CLI sau sửa: 1.096 assertions Java + 17 ca DeviceRegistry, thêm 6 assertions snapshot. Launcher 45 logic + 74 component; UI 660/660 tổ hợp viewport tương đương zoom, 12 Protocol Lab/67 bước, Guided 20 chương và chương 19 nạp 57 frame thật.
- Ba JVM loopback cổng riêng; tải 16/128/256 MiB, hai nguồn cùng đóng góp; failover hai chiều, WAITING tự thử lại, restart/checkpoint/khối hỏng/SHA-256; Replay play/pause/seek/speed/end/play-again và restart. SSE sau sửa: 60 mẫu trong 182,59 giây giữ đúng phiên khi lịch sử >8.
- Capture CLI riêng: TCP stream 24, frame 194/195/196 là SYN/SYN-ACK/ACK; UDP và TLS có thật. Không đồng nhất CLI với GUI hoặc loopback với LAN vật lý.
- Cấu hình demo 2/5/10 phút đo harness lần lượt 18,822 / 68,347 / 127,775 giây; không phải thời lượng thuyết trình người dùng. Chưa chạy lại 360 benchmark và không sửa kết quả cũ.
- 7 Word + 7 PDF, 69 trang, 50 tình huống đủ 9 trường, 41 sự cố, Excel nghiệm thu, ảnh mới và ZIP chỉ tài liệu. Sổ tay 2 trang, checklist 1 trang. Portal chuyển link demo sang V2.
- BLOCKED native: NetBeans F6, FileDialog, Explorer, DPI Windows; cần [nghiệm thu trực tiếp](CUOI_KY/06_HUONG_DAN_DEMO/CK10_3_FINAL_V2/13_CHECKLIST_NGHIEM_THU_THU_CONG.md). Wireshark GUI/LAN vật lý/thời lượng nói còn chưa xác minh.
- Đã dừng đúng tiến trình và dọn sandbox của lượt này sau lưu receipt; không động dữ liệu thật, không thay Firewall, không stage/commit/push; stat cache index bị git status làm mới, xem báo cáo sai lệch, không Portable. Chi tiết trong [nhật ký](docs/progress/PROMPT_CK10_3_FINAL.md).


## CK10-FINAL-VERIFY-GIT — 23/12/2026
- Clean package trong sandbox source hiện tại: 1.102 assertions Java và 17 kiểm tra DeviceRegistry đạt. Thêm 6 assertions cho WAITING/RECOVERY ở 8, 9 và 20 phiên.
- Ba JVM Launcher A/B/R trên loopback, mTLS: tệp 16/128/256 MiB hoàn thành, cả hai nguồn có đóng góp và SHA-256 độc lập khớp. Hai lượt 128 MiB phục hồi 58 khối sau restart R.
- 12 Protocol Lab/67 bước, 20 chương Guided Demo (chương 19 dùng archive thật 568 frame), Replay và 660 bố cục trình duyệt đạt. Không phải nghiệm thu LAN vật lý hoặc F6 native.
- Một lượt harness thất bại do lấy UI và backend ở hai thời điểm khác nhau khi retry; giữ log bất lợi, sửa phép quan sát đồng thời rồi chạy lại đạt, không tăng timeout.
- Bộ tài liệu riêng V3 có 7 Word/PDF (101 trang), 50 tình huống, 41 sự cố, đầy đủ 12 Lab và 20 chương; V2 giữ nguyên. Kịch bản 2 phút không ép failover/recovery.
- GUI F6, FileDialog, Explorer, DPI Windows và Wireshark GUI: BLOCKED do kênh desktop native không khả dụng; LAN vật lý: NOT RUN trong lượt này.
- Hướng dẫn build công khai: [docs/HUONG_DAN_BUILD_VA_DEMO.md](docs/HUONG_DAN_BUILD_VA_DEMO.md). Chỉ stage source/config/test/tài liệu kỹ thuật thuộc phạm vi; giữ ngoài commit các xóa Office cũ và dữ liệu riêng.
- Xác minh clone trực tiếp GitHub tại 8c767f5: clean package PASS (1.102 assertions + 17 DeviceRegistry), Launcher CLI, ba JVM mTLS, tải 8 MiB A=4/B=4 khối và SHA-256 độc lập khớp; SSE và 12 Lab mở được. Không sao chép source từ project gốc.


### Xác minh khôi phục từ GitHub — 23/12/2026
Clone trực tiếp nhánh feature/final-project tại `8c767f5f70b89628380a881d3fcc1fca8c5a0611`, không chép source từ project gốc. Dùng JDK 21 và Maven cache có sẵn: `mvn -o clean package` BUILD SUCCESS, 1.102 assertions Java + 17 kiểm tra danh bạ. Audit Safe Build 11/11; Launcher CLI, ba backend mới, ghép nối mTLS và truyền 8 MiB đều PASS (A=4/B=4 khối). SHA-256 độc lập: `56d5e8ce84ba7413942a15af38c12abb88170694604b734c219997a68725cc94`. Trình duyệt headless xác nhận SSE và 12 Lab. Đây là kiểm thử loopback/CLI, chưa thay thế nghiệm thu NetBeans F6 GUI hay LAN vật lý. Không tạo Portable; dữ liệu sandbox được dọn sau khi giữ receipt.


## CK11 Portable bootstrap
- Đã thử jpackage và xác định lỗi java.dll dưới đường dẫn Unicode; bootstrap mới dùng junction của RUN.ps1.
- ZIP thử qua Unicode: đa nguồn, failover, WAITING, recovery và SHA-256 PASS. GUI native và LAN vật lý chưa nghiệm thu. Chi tiết: [nhật ký](docs/progress/PROMPT_CK11_PORTABLE.md).

- ZIP Portable CK11 đã kiểm tra CRC, EXE/runtime trên Unicode và A/B/R mTLS trên loopback; truyền đa nguồn 8 MiB, failover/WAITING/Recovery 16 MiB và SHA-256 PASS. GUI native và LAN vật lý còn chưa nghiệm thu. Bộ Portable lưu local, không commit ZIP/runtime.


## CK11-VERIFY
- ZIP CRC và SHA-256 khớp; bốn hash manifest và 32 tài nguyên frontend khớp. Hai commit 9d5a838 → 82fe980 chỉ thay tài liệu.
- EXE bản giải nén mới khởi chạy runtime đi kèm; di chuyển sang đường dẫn Unicode và thử lại 2/2 lần PASS mức tiến trình.
- Desktop native pipe không khả dụng; thao tác GUI, LAN vật lý và các ca trực tiếp khác còn BLOCKED/NOT RUN. Không tính kết quả CLI trước thành PASS GUI.


## CK11-VERIFY-V2
- Portable từ ZIP: EXE/runtime kèm; CDP Web đã thử thao tác một phần 11 trang, 12 Lab/67 bước và 20 chương Guided Demo.
- 9/9 tổ hợp 16/128/256 MiB và ba thuật toán; hai file nguồn riêng, SHA-256 A/B/R khớp. Dashboard WAITING/RECOVERY khi 45 phiên, Replay và Live SSE lượt kiểm tra lại PASS.
- Soak receipt FAIL do ngưỡng trống dưới 2 GiB: tổng 1.178,773 giây gồm setup/stop, chưa đủ 20 phút; 20 hash đúng, 40 mẫu SSE tốt. Timeout Live đầu chưa xác định nguyên nhân, lượt sau PASS.
- 121 ca cũ: 104 PASS, 4 BLOCKED, 13 NOT RUN; thêm 39 ca, gồm hai FAIL lịch sử. GUI native và LAN vật lý chưa nghiệm thu; CONDITIONALLY READY.


## CK11-VERIFY-FINAL
- Phát hiện SQLite JDBC không nạp DLL khi TEMP chứa tiếng Việt; sửa bootstrap dùng alias ASCII đã kiểm tra đích và quyền, trỏ về thư mục tạm gốc. Không thay đổi Java nghiệp vụ.
- Maven clean verify offline đạt 1.102 assertions và 17 ca đánh số; giả lập lỗi ghi 10/10. ZIP ứng viên qua CRC/manifest, EXE, A/B/R, truyền đa nguồn, failover, WAITING, Recovery, SHA-256, Lab, Guided và Replay trên loopback.
- ZIP cũ: soak 1.200,485 giây thực đo, 20 hash đúng, 40/40 mẫu SSE. Live 20/20 lượt và kịch bản phục hồi đạt; nguyên nhân timeout lịch sử chưa đủ bằng chứng kết luận.
- Lưu hai lượt FAIL lịch sử; 11 trang còn thiếu kiểm thử sâu một số chức năng. GUI Windows native và LAN nhiều laptop chưa nghiệm thu; CONDITIONALLY READY.
- Sau restart Receiver, đã tái hiện tab dùng token cũ khiến Replay đọc thất bại trước khi SSE làm mới. Sửa API chỉ làm mới token cùng origin và thử lại GET tối đa một lần; POST không tự lặp. Kiểm thử token 5/5, ba lần restart và POST trái phép đều đạt trên ZIP ứng viên.
- Sau sửa token, Live đạt lại 20/20 lượt và failover/WAITING/Recovery trên ZIP ứng viên; thêm sáu thao tác UI với tệp thật đều đạt, gồm tải đa nguồn và bật/tắt chia sẻ. Các thao tác con còn lại chưa được coi là đạt.
- ZIP V2 chưa nghiệm thu toàn phần được build từ commit sửa Replay và lưu cục bộ; SHA-256 `6e46edcbf1988ddcf505626128a087b86ea7d6732a0d172eeb0c6a7a5cd1de99`. ZIP đã giải nén qua EXE, A/B/R, DLL, SHA-256, failover/recovery, Replay, Lab và Guided trên loopback.
- Sau đó đã kiểm tra thêm UDP, hàng đợi qua restart, lịch sử và thuật toán hiệu năng trên UI. Các tình huống UI còn thiếu, GUI Windows native và LAN vật lý vẫn cần nghiệm thu.

## CK11-VERIFY-FINAL — tiếp tục kiểm tra tệp nguồn (23/12/2026)

- Commit cục bộ `46c2297c42891aed76c367fe86579eaf56ac6cd1` sửa nguồn mất/không đọc được hoặc thay đổi metadata; UI hiển thị không khả dụng. Không quét hash toàn tệp mỗi request; SHA-256 từng khối vẫn kiểm tra khi cung cấp. Metadata không chứng minh được mọi thay đổi giữ nguyên kích thước, thời điểm sửa và định danh; chưa được coi là xác minh toàn vẹn toàn tệp trước quảng bá.
- Maven offline test: BUILD SUCCESS; DeploymentTest 68 assertions. Surefire báo 0 vì các bộ chính chạy qua exec plugin. ZIP ứng viên `CUOI_KY/08_PORTABLE/CK11_VERIFY_CANDIDATE_WORKING_TREE.zip`, SHA-256 `06f98767f03a57e0d22cc88c46d738234e8cf3672082b0fc9a796581ae139d62`, CRC đạt; JAR khớp target/lan-transfer.jar, chưa phải clean build từ commit.
- ZIP giải nén: 11 trang điều hướng, 12 Lab/67 bước, 20 Guided Demo, failover/WAITING/Recovery/SHA và Replay đạt trong phạm vi harness; không coi điều hướng là kiểm thử sâu từng trang. Ba thuật toán truyền 8 MiB với hai nguồn 4/4 khối, hash khớp. UI tệp mất/phục hồi đạt; UI cài đặt, queue, log đạt; trường hợp hai tệp trùng tên timeout ban đầu rồi retest PASS sau chờ UI rảnh; giữ cả hai log.
- Soak ZIP mới: 1200,921 giây, 20 lượt truyền hash đúng, 40 mẫu SSE; min C 10733146112 byte, min D 8012763136 byte. Đây là loopback tệp nhỏ và không chứng minh không rò rỉ hay nghiệm thu LAN. Bằng chứng `CUOI_KY/08_PORTABLE/VERIFY_FINAL/evidence/resume-soak/soak-receipt.json` và `.../resume-candidate/`.
- Ma trận 160 ca chưa cập nhật: ảnh chụp cũ 142 PASS, 2 FAIL lịch sử, 3 BLOCKED, 13 NOT RUN. Chưa hoàn tất toàn bộ UI chuyên sâu, clean build, kiểm tra GUI NetBeans/LAN vật lý hoặc hồ sơ. Chưa push; origin/main lưu cục bộ ở `8e0178c99073c7fb9947625965fdb7920dfe7d0a`. ZIP chỉ là ứng viên, chưa công nhận chính thức.
- Không xóa sandbox mới vì còn các hộp thoại Windows Firewall trỏ tới runtime của sandbox; không bấm cho phép, không thay đổi Firewall hoặc dừng tiến trình Windows. Giữ 29 thay đổi tracked cũ. Tiếp tục: xử lý ca còn thiếu, xác minh clean build/ZIP từ commit, cập nhật ma trận và hồ sơ trung thực, sau đó push nếu đủ điều kiện.

## CK11-VERIFY-FINAL — giới hạn dung lượng khi soak ZIP UI mới nhất

- Commit local mới nhất `c7ab5768d4f7ada0975f9497b832b5f8896e089f`, main ahead 2; origin/main lưu cục bộ `8e0178c99073c7fb9947625965fdb7920dfe7d0a`; index rỗng, chưa push. Hai commit nguồn `46c2297` và `c7ab576`. Giữ 29 thay đổi tracked cũ ngoài phạm vi.
- Clean verify sau sửa UI: BUILD SUCCESS, output build riêng, DeploymentTest 68 assertions. Đã dọn `.ck11-verify-pom.xml` tạm; không xóa target hoặc dữ liệu cũ. ZIP mới nhất `CUOI_KY/08_PORTABLE/CK11_VERIFY_CANDIDATE_UI_FIX.zip`, SHA-256 `8bd81098a61b11a9c8e7f477e160d79b6c329408f831543bb7c7fd9e8123c497`; JAR lấy từ clean build, CRC đạt.
- ZIP mới nhất: UI thử qua Chrome với tệp bị di chuyển và khôi phục PASS, không có JS exception: `evidence/ui-fix/ui-share-results.json`. Bản ZIP clean trước khi sửa UI đã qua failover, WAITING, Recovery, Replay và ba thuật toán nhưng không thể thay kết quả kiểm thử trên ZIP mới nhất.
- Soak ZIP mới nhất `evidence/ui-fix-soak/soak-receipt.json`: FAIL, 1096,548 giây liên tục, 19 lượt hash khớp, 37 mẫu SSE; tự dừng do dung lượng C xuống dưới ngưỡng 2 GiB. Không cộng dồn hay đánh dấu PASS; cần chạy lại đủ tối thiểu 1200 giây sau khi có đủ dung lượng an toàn. Bản clean trước đó đã PASS 1200,26 giây nhưng không phải ZIP mới nhất.
- Cuối lượt đo: C 2650730496 byte (khoảng 2,47 GiB), D 6425387008 byte (khoảng 5,98 GiB), RAM trống khoảng 2,61 GiB. Không tự đóng ứng dụng khác, không sửa Firewall hoặc xóa dữ liệu ngoài project. Các hộp thoại Windows Firewall vẫn trỏ tới sandbox: giữ sandbox, không tự đóng/chấp nhận hộp thoại.
- Còn lại: tạo đủ khoảng trống và chạy soak lại từ đầu; hồi quy failover, ba thuật toán, Live/Replay, 11 trang và ca mới trên đúng ZIP mới nhất; cập nhật ma trận 160 ca và hồ sơ; kiểm tra Windows/LAN vật lý theo điều kiện thực; đối chiếu GitHub, chỉ push sau khi đủ điều kiện. Chưa tuyên bố Portable chính thức và chưa push.

## CK11 tiếp tục ngày 25/12/2026 — dừng tác vụ nặng do ổ C dưới ngưỡng

- Lượt soak mới của ZIP `8bd81098a61b11a9c8e7f477e160d79b6c329408f831543bb7c7fd9e8123c497` trong sandbox ghép nối mới: FAIL/INTERRUPTED do ngưỡng dung lượng sau 1040,824 giây, 18 lượt hash khớp, 35 mẫu SSE; receipt `CUOI_KY/08_PORTABLE/VERIFY_FINAL/evidence/resume-20261225-fresh/soak-receipt.json`. Không cộng dồn hoặc đánh dấu đạt 20 phút. Lượt trước đó timeout do trùng ID và lượt fixture mới không lấy được manifest mTLS, giữ cả bằng chứng.
- Đã đối chiếu sandbox cũ: chứng thư tự cấp lại có cùng subject và public key nhưng bản chứng thư khác pin đã lưu; mTLS báo PKIX TrustAnchor is not a CA certificate. Sandbox mới ghép nối và truyền được. Đã tái hiện lỗi bằng kiểm thử mTLS thật trước sửa; sau sửa có 7 assertions PASS với hai chiều, thiết bị lạ và cùng subject khác khóa bị từ chối; `evidence/resume-20261225b/renewal-regression.json`. Không xuất mật khẩu hoặc khóa riêng.
- Bản sửa đang ở working tree: `src/main/java/vn/doan/laptrinhmang/AutoIdentity.java`, `pom.xml`, `src/test/java/vn/doan/laptrinhmang/AutoIdentityRenewalTest.java` (untracked). Bản sửa chỉ xét chứng thư tự ký cùng subject và khóa công khai đã tin cậy, còn hạn và chữ ký hợp lệ, sau đó sử dụng TrustManagerFactory PKIX; cache chứng thư đã nạp để tránh đọc truststore mỗi bắt tay. Mới kiểm thử tập trung; cần xem xét bảo mật, clean build, Maven regression, test cả các giới hạn và Portable. Mật khẩu fixture kiểm thử đã đổi sang sinh ngẫu nhiên sau lần test tập trung; cần chạy lại.
- Ổ C sau soak còn 423440384 byte (khoảng 0,39 GiB), D 5451141120 byte (khoảng 5,08 GiB), RAM khả dụng 1576353792 byte (khoảng 1,47 GiB). Windows PageFileUsage báo allocated 18855 MiB, current 4098 MiB; chưa đủ dữ kiện quy toàn bộ sự giảm C cho pagefile. Không thay đổi hệ thống, không dừng ứng dụng người dùng, không xóa dữ liệu cá nhân. Không chạy build/JVM nặng khi C dưới 2 GiB.
- Git main vẫn ahead 2: commit local `46c2297`, `c7ab576`, origin/main lưu cục bộ `8e0178c`; chưa push. ZIP ứng viên hiện tại chưa chứa bản sửa mTLS. Ma trận 160 ca và hồ sơ chưa cập nhật, giữ kết quả cũ và toàn bộ evidence.
- Tiếp tục khi ổ C đủ trống ổn định trên 2 GiB, có thêm đệm cho mức biến động thực tế: chạy lại test 7 assertions sau thay đổi fixture, clean Maven verify trong output riêng, kiểm tra bảo mật/hostname/thu hồi, đóng gói ZIP mới, kiểm thử thực tế và soak 20 phút từ đầu trên ZIP mới, cập nhật ma trận/hồ sơ và push chỉ sau khi đủ điều kiện. Không đóng gói lại hoặc push trong trạng thái chưa kiểm chứng.

## 26/12/2026 — xác minh trước khi đồng bộ GitHub

- Kiểm thử Maven `verify` offline dùng JDK 21 và output build riêng: BUILD SUCCESS; `DeploymentTest` 68 assertions và `AutoIdentityRenewalTest` 7 assertions. Surefire báo 0 do các bộ kiểm thử của dự án chạy qua exec plugin. Đã kiểm tra không làm sạch target hiện có.
- Bản sửa gia hạn chứng thư vẫn cần được đóng gói và nghiệm thu Portable; kết quả này không thay cho soak 20 phút hoặc kiểm thử LAN vật lý. Không đưa ZIP, runtime, database, khóa và dữ liệu cá nhân vào commit.

## 26/12/2026 — bối cảnh cho phiên ChatGPT mới

- Xem [bối cảnh dự án](docs/BOI_CANH_CHATGPT.md); README hướng dẫn clone `main`, tag giữa kỳ được giữ làm mốc lịch sử.
- Tài liệu không thay thế kiểm tra source, minh chứng và các tệp giữ tại máy. CK11 Portable chứa sửa mTLS chưa hoàn tất nghiệm thu.
