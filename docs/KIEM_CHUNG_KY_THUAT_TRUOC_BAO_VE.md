# Kiểm chứng kỹ thuật trước bảo vệ

Ngày 15/12/2026. Mục tiêu giải thích đúng source và minh chứng để tập báo cáo, không bổ sung chức năng hay đổi kiến trúc. Source ứng dụng và kiểm thử trong src không thay đổi so với commit b6f0a80.

## 1. Vì sao ảnh WAITING có 1,4 MiB/s

Không thể so một ảnh với giới hạn của một phiên khác. Bộ ảnh 128 MiB trước đây được chụp bằng script capture-ui.mjs riêng, đặt **2048 KiB/s và round-robin** trước khi tải. Khi đã chụp mất nguồn/phục hồi, script mới tăng lên **16384 KiB/s** để hoàn tất nhanh. demo-control.ps1 tạo bộ live riêng với **1024 KiB/s và round-robin**.

Ảnh 12-mat-hai-nguon-waiting.png hiển thị khoảng 24 MiB hợp lệ sau 16,6 giây, tức xấp xỉ 24/16,6=1,446 MiB/s, làm tròn một chữ số thành 1,4. Đây là **trung bình kể từ lần Start/Resume hiện tại**, gồm thời gian WAITING vì running vẫn true. Không phải ảnh đo tức thời, không phải bộ live cap 1024.

Provenance được đối chiếu với script chụp còn lưu trong .build/product-demo và minh chứng phiên 128 MiB; không suy ra cap từ một ảnh đơn lẻ. Đã ghi lại nguồn cấu hình vào JSON minh chứng và chú thích README/thư viện ảnh/Word/slide notes/HTML. Ảnh thật được giữ, không vẽ lại con số.

### Hai trường tốc độ trong DownloadJob.json

- bytesPerSecond = running ? floor(sessionBytes / max(0.001, số giây từ startedAt)) : 0. sessionBytes reset khi start; chỉ cộng sau nhận và kiểm khối hợp lệ.
- averageBytesPerSecond = floor(totalDownloadedBytes * 1000 / elapsedMillis), có lịch sử qua checkpoint. elapsedMillis gồm activeMillis đã lưu và thời gian đang chạy, cả WAITING; pause không tiếp tục tích thời gian.
- UI ghi “TB phiên” cho trường đang chạy; không dùng nó làm phép đo tốc độ card mạng từng giây.
- Một lần đổi cap giữa phiên không xóa các byte/thời gian đã tích lũy. Trung bình có thể còn phản ánh cấu hình cũ; không đối chiếu nó chỉ với cap cuối.

### Cơ chế limiter

TransferPolicy chuyển KiB/s thành byte/s bằng nhân 1024. Bucket chung cho mọi worker tải chunk của node, không phải một bucket mỗi nguồn. configure đặt tokens=0; acquire nạp theo System.nanoTime, capacity ít nhất 1, tối đa 16 KiB và bị giới hạn thêm theo khoảng 1/10 giây ở cap thấp. Các worker tiêu token dưới synchronized; thiếu thì timedWait tối đa 50 ms rồi kiểm pause/cancel/cấu hình.

Wire đọc buffer 16 KiB từ body rồi acquire trước khi ghi vào buffer kết quả. Chỉ /peer/chunk dùng limiter; metadata không dùng. Vì vậy đây là cap payload ở tầng ứng dụng, không phải bộ điều khiển mọi byte trên NIC. Có buffer socket/TLS, burst nhỏ và overhead. Khi đánh giá cần cửa sổ đủ dài và số payload thật, không dùng spike ngắn.

### Phép đo thật mới

Mẫu 10 MiB, cùng máy Windows, hai nguồn đầy đủ, receiver sạch mỗi lượt, round-robin. Mỗi cap **một lượt đo được lưu đầy đủ**, không phải trung bình nhiều lượt hay benchmark LAN. Hash toàn tệp kiểm bằng đọc file output độc lập với ID từ metadata.

| Cap KiB/s | Giới hạn danh nghĩa MiB/s | Wall time giây | Payload/Wall MiB/s | Trung bình ứng dụng MiB/s | Lỗi | Hash |
|---:|---:|---:|---:|---:|---:|---|
| 1024 | 1.0 | 10.677758 | 0.9365 | 0.9422 | 0 | khớp |
| 2048 | 2.0 | 5.462320 | 1.8307 | 1.8355 | 0 | khớp |
"
Wall time đo quanh download đến khi đã hoàn tất và dừng worker; activeMillis của job có ranh giới hơi khác nên hai tốc độ không cần trùng tuyệt đối. Kết quả dưới cap danh nghĩa, không có bằng chứng limiter hỏng trong hai lượt này. Không kết luận mọi tải/mọi môi trường đều không thể có lỗi.

## 2. Round-robin và rarest-first chính xác trong source

| Điểm | round-robin | rarest-first |
|---|---|---|
| Khởi tạo planner | fallback, nguồn đều unknown | refresh hỏi bitmap availability |
| Chọn khối | Giữ danh sách index còn thiếu tăng dần | order xếp copies đã biết ít trước, đồng hạng theo index |
| Nguồn ứng viên | Xoay toàn danh sách, có thể thử nguồn chưa giữ khối | Lọc nguồn biết có khối, xoay các nguồn phù hợp; unknown thử sau |
| Khi nguồn không rõ | Vẫn thử, body phải kiểm hash | Unknown không bị loại hoàn toàn; snapshot không phải bảo đảm dữ liệu |
| Mặc định project mới | Không | Có, cap=0 không giới hạn |
| demo-control Start | Có, cap=1024 | Không, trừ khi người dùng đổi và Lưu |

Cả hai dùng tối đa bốn khối mỗi đợt, retry/failover và kiểm hash như nhau. candidates xoay theo index+round; không hiểu tên round-robin như cam kết A/B phải đúng 50/50 hoặc chunk luôn hoàn tất xen kẽ. Policy đọc settings.properties nếu đã tồn tại, nên kho cũ có thể không dùng mặc định mới. Start của demo-control ghi lại round-robin/1024; còn StartR/RestartR chỉ mở kho đã lưu.

Đổi trên UI: chọn lịch → Lưu. Vòng run phát hiện thay đổi khi kiểm trước batch mới; request đang chạy không nhất thiết bị hủy ngay. Thay cấu hình là thời điểm áp dụng mới, không xóa lịch sử cũ.

### Dữ liệu thật với nguồn một phần

A lấy tệp từ B bằng luồng HTTP thật rồi pause; không tự điền availability giả. A thực tế giữ **0,1,2,3**, B giữ **0..9**. Hai receiver sạch dùng cap 4096 KiB/s, khác cấu hình tập 256 KiB/s bên dưới.

| Chế độ | Bốn request đầu (thứ tự ghi log) | Lỗi request toàn lượt | Thời gian giây | Hash |
|---|---|---:|---:|---|
| round-robin | [0, 1, 2, 3] | 3 | 2.940365 | khớp |
| rarest-first | [4, 5, 6, 7] | 0 | 2.981554 | khớp |
"
Round-robin có thử A cho một số khối A chưa có, nhận lỗi và thử B. Rarest-first biết 4..9 chỉ B giữ nên ưu tiên nhóm đó và không có lỗi request ở lượt này. Chỉ so **tập khối trong batch**, không khẳng định thứ tự thread luôn giống log này. Một batch có thể chứa cả khối hiếm còn lại lẫn khối phổ biến để đủ bốn task; thứ tự send/complete bên trong batch không tuần tự tuyệt đối.

Wall time rarest-first trong mẫu này không nhanh hơn round-robin. Đây là minh chứng khác nhau về lựa chọn và tránh request tới nguồn thiếu khối, không phải bằng chứng tăng tốc phổ quát. Nhật ký được lấy liên tục vì mỗi job chỉ giữ 25 sự kiện gần nhất; chỉ đọc log cuối có thể mất request đầu.

### Kịch bản để nhóm tự chứng minh

1. B công bố mẫu 10 MiB. Chạy node A một phần ở cổng trống (ví dụ 8093), data riêng. **Không công bố tệp đầy đủ trực tiếp ở node A này**.
2. A chỉ lưu URL B, round-robin, cap 1024; tải thật, pause khi có 4/10 khối, đợi worker dừng. Ghi chính xác các index có thật; nếu khác 0..3 thì dự đoán lại theo tập đó.
3. Tạo hai receiver khác data: R-round cổng 8091, R-rare cổng 8092. Mỗi node lưu A/B, cap luyện tập 256 KiB/s; chọn lịch tương ứng, bấm Lưu.
4. Bắt đầu từng receiver, xem log sớm trong batch đầu và chụp trước khi vòng 25 sự kiện làm mất dòng cũ. R-round bắt đầu theo index thiếu; R-rare ưu tiên phần B có nhưng A chưa có. Cuối cùng cả hai phải có hash đúng.
5. Để so lại, tạo data mới. **Không chỉ Xóa phiên** rồi dùng lại output cùng ID: tệp cuối được bảo vệ/giữ và có thể được nhận diện hoàn tất, khiến lượt sau không còn tải thật.
6. Không dùng ảnh hai nguồn đầy đủ để tuyên bố đã phân biệt hai lịch, vì khi đó độ hiếm bằng nhau.

Ví dụ terminal, mỗi lệnh ở một cửa sổ khác nhau; kiểm cổng trống trước:

~~~powershell
java -jar target/lan-transfer.jar --port 8093 --bind 127.0.0.1 --data demo-data/scheduler/A-partial
java -jar target/lan-transfer.jar --port 8091 --bind 127.0.0.1 --data demo-data/scheduler/R-round
java -jar target/lan-transfer.jar --port 8092 --bind 127.0.0.1 --data demo-data/scheduler/R-rare
~~~

## 3. Đối chiếu các định dạng tài liệu

| Mục | Source | README/Word/PPTX/HTML hiện hành |
|---|---|---|
| Mặc định | rarest-first, cap0 cho kho mới | Đã bổ sung/đối chiếu ghi chú; không nhầm với demo |
| Bộ live | demo-control ghi round-robin/1024 | Hướng dẫn và chú thích thống nhất |
| Ảnh cũ | script chụp đặt 2048, cuối tăng16384 | Giữ ảnh thật, ghi rõ nguồn cấu hình |
| Kiểm thử | 7 main, tổng 342 | Không cộng probe mới vào số assertion |
| Slide | Bộ V3 có22 | Giữ nguyên22, thêm notes 14/17; không sửa nội dung ảnh |
| Sơ đồ/câu hỏi | 13 SVG, 45 câu+15 trọng tâm | Không khôi phục số42 cũ |
| Tệp 10 MiB | 10 chunk1 MiB | Mô phỏng lý thuyết tách khỏi số đo thật |
| TLS | trust/hostname/mTLS có code và test | Ảnh HTTPS một chiều không chứng minh mTLS |
| LAN vật lý | Chưa có nghiệm thu mới | Không đổi loopback thành LAN thật |
| Word | Đọc text/ảnh nhúng được | Thêm ghi chú, XML hợp lệ; chưa xác nhận phân trang Office |

PPTX được đọc đủ text và speaker notes22 slide, so với HTML/kịch bản/source; cập nhật notes không đổi hình slide. Word đã đọc nội dung toàn tài liệu để rà thông tin kỹ thuật và đọc cấu trúc; không biến việc này thành kiểm trực quan từng trang. Renderer vẫn thiếu LibreOffice/Word. Không dựng lại kết quả hoặc hình để che giới hạn.

## 4. Minh chứng và cách học

- [JSON số đo và request thật](MINH_CHUNG_THUAT_TOAN_VA_TOC_DO.json).
- [Lời thuyết trình 22 slide](LOI_THUYET_TRINH_CHI_TIET_22_SLIDE.md).
- [Phân vai bốn thành viên](PHAN_CHIA_THUYET_TRINH_4_THANH_VIEN.md).
- [15 bài học source](HOC_SOURCE_CODE_TU_DAU.md).
- [Mô phỏng lý thuyết 10 MiB](MO_PHONG_TRUYEN_TEP_10_MIB.md).
- [Checklist thực hành](CHECKLIST_THUC_HANH_TRUOC_BAO_CAO.md).

Thứ tự đề xuất: bài 1–5 → bài 6–8 → mô phỏng → bài 9–13 → bài 14–15 → phân vai/lời nói → tập checklist. Sau đó luyện 15 câu trọng tâm và đổi vai hỏi đáp. Có thể chia năm buổi, không phải lịch bắt buộc: (1) kiến trúc/giao thức, (2) manifest/lịch, (3) song song/phục hồi/TLS, (4) demo và đo, (5) tập nhóm có bấm giờ.


## 5. Kiểm tra cuối bộ tài liệu

- Đủ 22 mục slide, 15 bài học và 30 câu tự kiểm tra có đáp án cụ thể.
- Khi soạn lần đầu đã kiểm tra 228 liên kết Markdown nội bộ trong README/docs; không có đích thiếu.
- Trích đoạn giáo trình khớp trực tiếp từng dòng source ở thời điểm soạn.
- PPTX giữ 22 slide; render và nhập lại cả 22 trang trước/sau không có khác biệt pixel. Serializer thay XML ở 8 trang nhưng hình hiển thị không đổi; chỉ speaker notes 14/17 được bổ sung.
- HTML offline chạy 22 trang, ảnh tải được, notes có cấu hình đúng và không có pageerror.
- Word XML hợp lệ; thử render báo thiếu LibreOffice soffice.exe. Chưa tuyên bố kiểm trực quan từng trang.
- Bốn trial mới đều nhận 10485760 byte, hash đọc file cuối khớp. Đây là probe riêng, không cập nhật tổng 342 assertion.
- git diff xác nhận src/pom/build/demo-control không đổi so với b6f0a80.
- Sau thử nghiệm, cả ba node live 8081/8082/8083 vẫn trả HTTP200. Các node probe đã đóng, dữ liệu thử nằm trong demo-data bị ignore.
