# Trạng thái đồ án LAN Transfer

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
