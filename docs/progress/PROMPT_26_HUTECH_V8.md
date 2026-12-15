# 26 · Hoàn thiện V8 HUTECH và tập thuyết trình

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Đánh giá](../../CHATGPT_REVIEW.md)

## Mục tiêu và đầu ra

Giữ 28 slide và nhận diện HUTECH, ưu tiên đọc trường gói tin khi chiếu, giảm chuyển người và kiểm tra demo. Giữ mẫu và các phiên bản trước. Đối chiếu SHA-256 ba sản phẩm V7 với [nhật ký V7](PROMPT_25_HUTECH_DESIGN.md) đều khớp. Không sửa Java hoặc cấu hình IDE.

- Thay phân cấp bìa, phân công 25% mỗi người, Gantt, ảnh Web và sơ đồ UDP, GET và dữ liệu trả về. Phóng to vùng gói tin trong ảnh gốc, tách cột để đọc, làm rõ khối giữ lại, khối thiếu và phiên bản TLS. Giữ biểu đồ nguồn có dữ liệu nhúng, bảng Gantt, hình và chữ sửa được.
- Kịch bản Word và PDF gồm 15 trang chia bốn phần, có thuật ngữ, cách đọc, chỉ hình, hướng dẫn bấm, điểm ghi nhớ và câu chuyển. Toàn nói 1–9 và 28, Huy 10–15, Tú 16–21, Vũ 22–27. Vũ giải thích trong khi Toàn điều khiển demo. Thời lượng dự kiến mỗi người 180 giây. Đếm đơn vị cách nhau bởi khoảng trắng của lời thoại và câu chuyển lần lượt là 383, 376, 372, 384. Đây là cách cân bằng sơ bộ, chưa bấm giờ giọng nói thật.
- Git chỉ gồm [demo](../KICH_BAN_DEMO_V8.md), [checklist](../CHECKLIST_TRUOC_BAO_CAO_V8.md), nhật ký này, PROJECT_STATUS.md và CHATGPT_REVIEW.md. Không công khai tệp Office, PDF, ảnh tổng hợp, mẫu hoặc dữ liệu thử.

## Kiểm tra bằng công cụ

1. PowerPoint mở và xuất 28 trang PDF, 28 PNG 1440 × 810. PDF slide dùng Arial và Arial Bold. Không thấy khung văn bản vượt kích thước hơn 1 pt qua PowerPoint COM hoặc đối tượng cấp slide vượt biên. Kiểm tra trùng ID và liên kết hoạt ảnh, không thấy lỗi. PowerPoint đọc hai giá trị 6 và 6 trên biểu đồ slide 17.
2. Đối chiếu từng byte của 23 tệp PNG nhúng với [ảnh nguồn](../images/wireshark-v5/), khớp 23/23, gồm 17 minh chứng và ảnh UDP 01a. Dữ liệu nền thương hiệu khớp mẫu. Đối chiếu đủ 28 ghi chú với kịch bản, bao gồm lời nói, chỉ hình, điều khiển và chuyển ý. Word mở và xuất PDF 15 trang.
3. Đọc 28 chuyển cảnh 0,4 giây, không tự chuyển theo giờ. PowerPoint nhận 8 Fade 0,4 giây, gồm hai hình đầu, cuối và sáu khối slide 10. Lần trình chiếu đầu có bước nhảy bất thường, lần đổi kích thước cửa sổ bị COM từ chối. Kiểm tra lại bằng cửa sổ trình chiếu riêng giới hạn slide 10–11, không đổi kích thước. Từ chỉ số 0, sáu lần Next lần lượt đến 1–6, lần thứ bảy sang 11. Thứ tự đối tượng là tìm nguồn, lấy ID và manifest, hỏi bitmap, tải khối, băm khối, ghép và băm lại.
4. So [Word V6](../BAO_CAO_GIUA_KY_V6.docx), [khối M](../wireshark/chunks.csv), [timeline F](../wireshark/timeline.csv) và [bảng TLS](../wireshark/tls15_summary.csv). Bitmap /w8= cho FF 0F, 12 bit bật. Khối 0 lượt M trải trên 26 đoạn TCP. M chia 6/6 tại 1536 KiB/s trong 8,969 giây. F chia 2/10 tại 384 KiB/s trong 47,671 giây, giữ 7 và tải tiếp 5. Các lượt khác điều kiện nên không suy ra thứ hạng thuật toán.
5. Đối chiếu [nhật ký TLS](PROMPT_15_CAPTURE_TLS.md) và kết quả client đã lưu. Thiếu chứng thư cho RemoteDisconnected, có chứng thư hợp lệ cho HTTP 200 và ID khớp. ServerHello và RST riêng lẻ không chứng minh kết quả xác thực. TLS 1.3 được chọn qua 0x0304, 0x0303 ở trường tương thích. Phiên Java mTLS 5 khối là lượt riêng.

## Quan sát và chỉnh bố cục

Xem ảnh tổng hợp các slide và từng trang của hai bản PDF ở dạng thu nhỏ. Phóng to bìa và vùng demo. Thay hai ảnh giao diện khác mốc ở slide 26 bằng ba vùng của cùng một ảnh, để số khối và dữ liệu theo nguồn khớp. Chỉnh cột gói tin bị cắt ngang và xuất lại. Không thấy chồng chữ ở bản kiểm tra. Một số đường dẫn dài chỉ hiện phần cần giải thích, cần mở PNG gốc khi xem thêm trường.

## Thực nghiệm V8 riêng trên loopback

Cổng TCP và UDP 8081–8083 có tiến trình dùng. Giữ nguyên, chạy [demo.ps1](../../demo.ps1) trên 19881–19883. Java mặc định trong PowerShell báo 22.0.2. Script chọn Java theo môi trường. Không khẳng định chính xác JVM con từ lệnh kiểm tra Java mặc định.

| Lượt 128 MiB | Quan sát | Kết luận trong phạm vi kiểm tra |
|---|---|---|
| SmokeTest | UDP tìm hai nguồn, A/B mỗi bên 64 khối. SHA-256 khớp. Dọn khối tạm và mở lại A, R khi đã hoàn tất. | PASS. Bộ đếm khoảng 3,016 giây bao gồm tải, xác minh và mở lại, không phải thời gian truyền thuần. |
| Ngắt nguồn và mở lại R | Dùng CLI và API cục bộ tự động, round-robin 1024 KiB/s. A/B từ 2/2 lên 2/7 sau khi tắt A. Tắt B, R vào WAITING ở 9 khối, retry tăng 13 → 21. B trở lại, tiến độ lên 10. Mở lại R cùng kho được PAUSED với 10 khối. | Bật A, tiếp tục, COMPLETED 128/128. Băm độc lập trên đĩa và kiểm tra bằng Get-FileHash đều khớp. Đã kết thúc bằng Q, không còn cổng thử lắng nghe. |

**Giới hạn thống kê sau gián đoạn.** Sau khi mở lại R, số khối đã kiểm tra là 10 nhưng tổng theo nguồn lúc đó chỉ 9. Cuối phiên ghi 61 + 66 = 127, thiếu lịch sử một khối, 25 yêu cầu lỗi và bộ đếm retry cuối 24, thấp hơn mốc 27 quan sát trước khi dừng R. Giá trị lưu là `historyCoverage=checkpoint-gap`. [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) xác minh khối trên đĩa riêng với việc khôi phục thống kê. Không tự bù bộ đếm, không gán khối cho nguồn. Đã thêm hướng dẫn so hash và nêu giới hạn khi demo. Chưa sửa cơ chế ghi thống kê vì ngoài phạm vi tài liệu.

## Phần cần tự kiểm tra

Chưa xác nhận F6 trong NetBeans, thao tác trực tiếp trên Web trong lần thử này, máy chiếu, thời lượng người thật hoặc LAN vật lý. Cần tập thử ở cuối phòng, bấm giờ và kiểm tra bảng đóng góp khi ngắt giữa đợt. Không có dữ liệu mới về hiệu năng LAN. Các bước tiếp theo ở [checklist](../CHECKLIST_TRUOC_BAO_CAO_V8.md).

## Tệp cục bộ và SHA-256

- `docs/KICH_BAN_THUYET_TRINH_V8.docx` · `d4f66ccb055a24daae3e0b41ccd94c93f37dd5f9983a3481031f3a950ecb95b8`
- `docs/KICH_BAN_THUYET_TRINH_V8.pdf` · `6dcf8e24721952950739d62ecd6429115b1ccf51c83c494574157f25d691bfe4`
- `docs/slides/BAO_CAO_GIUA_KY_V8_HUTECH.pdf` · `09093af8b424ebc1162171fc9de8facb38020149e679d245647989a289c977ad`
- `docs/slides/BAO_CAO_GIUA_KY_V8_HUTECH.pptx` · `c80c5dcc1087689d37bd1a0936ba01425929c2cd80053446a97d47d45ec5accd`
- `docs/slides/TONG_QUAN_28_SLIDE_V8.png` · `e0fd3f2aa80c656f85ca4e14ce0d2286ba52c6f3bc2cbaa32cd8a0d2c20b3174`
