# Kế hoạch phát triển cuối kỳ

Nhóm 6 · Trưởng nhóm Trần Văn Toàn · 8 tuần · Sản phẩm dự kiến **LAN Transfer Pro**.

Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.

## Tuần 1 · Bảo toàn mốc giữa kỳ

Toàn điều phối kiến trúc và khôi phục bản sao. Huy lập sơ đồ API và Discovery. Tú đối chiếu lịch tải và recovery. Vũ chuẩn hóa checklist, Gantt và kết quả chạy thử.

- **Nghiệm thu.** Khôi phục cây nguồn độc lập, mọi SHA-256 đúng, 8 bộ đạt 411 điều kiện. Có hồ sơ thiết kế sản phẩm và rủi ro.
- **Trình diễn.** Giới thiệu bản khôi phục, sơ đồ hiện tại và quyết định giữ nền Java.
- **Minh chứng.** Manifest SHA-256, log CLI, báo cáo tuần 1.
- **Rủi ro và dự phòng.** Sai phiên bản local → đối chiếu commit, tệp chưa theo dõi và bản khôi phục trước khi build.

## Tuần 2 · Danh bạ và trạng thái thiết bị

Huy thiết kế định danh thiết bị bền vững, bản tin UDP tương thích, lastSeen và TTL. Toàn duyệt phạm vi thông tin công bố. Tú viết kiểm thử đồng hồ giả. Vũ hiển thị tên, địa chỉ và thời điểm quan sát.

- **Nghiệm thu.** Hai tiến trình khác nhau trên cùng máy nhận diện đúng. Khởi động lại giữ ID thiết bị. Mất heartbeat quá ngưỡng chuyển sang hết hạn. Thấy lại thì phục hồi trạng thái.
- **Trình diễn.** Khởi động hai nút, dừng một, quan sát hết hạn rồi chạy lại. Vẫn nhập địa chỉ thủ công được.
- **Minh chứng.** Đặc tả phiên bản, test TTL, ảnh danh bạ và log thay đổi trạng thái.
- **Rủi ro và dự phòng.** Wi-Fi chặn broadcast → dùng địa chỉ nhập tay. Hết hạn chỉ phản ánh quan sát.

## Tuần 3 · Ghép nối và quyền chia sẻ

Toàn phụ trách xác thực và quyền theo thiết bị. Huy thiết kế thông điệp yêu cầu. Tú kiểm thử hết hạn, từ chối và tiếp tục phiên hợp lệ. Vũ tạo hộp xác nhận và danh sách quyền.

- **Nghiệm thu.** Thiết bị mới phải được duyệt trước khi lấy tệp hạn chế. Từ chối, thu hồi, hết hạn mã và khởi động lại đều có kiểm thử. Quản trị chỉ ở máy sở tại.
- **Trình diễn.** Chấp nhận một máy, từ chối máy khác, thu hồi quyền đã cấp.
- **Minh chứng.** Ma trận quyền, kết quả cho phép/từ chối, nhật ký đã loại thông tin riêng.
- **Rủi ro và dự phòng.** Nhầm chế độ tương thích với quyền truy cập → tách hồ sơ chia sẻ cũ và chế độ ghép nối.

## Tuần 4 · Hàng đợi nhiều tệp, thư mục và lịch sử

Tú phụ trách hàng đợi có giới hạn, hủy và tiếp tục. Huy định nghĩa danh sách mục trong thư mục. Vũ triển khai SQLite với phiên bản lược đồ. Toàn duyệt chuẩn hóa đường dẫn và chính sách trùng tên.

- **Nghiệm thu.** Thử thư mục nhiều cấp, tên tiếng Việt, trùng tên, mục rỗng và khởi động lại lúc chờ. Mọi tệp hoàn tất khớp hash. Chặn đường dẫn vượt thư mục nhận.
- **Trình diễn.** Đưa hai thư mục có tên tệp trùng vào hàng đợi, khởi động lại và mở lịch sử.
- **Minh chứng.** Bảng ca thử, dữ liệu tổng hợp, log migration và hash đầu ra.
- **Rủi ro và dự phòng.** Khóa DB hoặc gián đoạn → giao dịch ngắn, thử lại có giới hạn, giữ checkpoint hiện tại làm căn cứ khôi phục.

## Tuần 5 · Lập lịch thích ứng

Tú định nghĩa phép đo tốc độ khối, thời gian đáp ứng và tỷ lệ lỗi theo nguồn. Huy thu số liệu yêu cầu. Vũ vẽ bảng so sánh. Toàn duyệt điều kiện bật và quay về lịch cũ.

- **Nghiệm thu.** Cùng tệp, giới hạn tốc độ, thứ tự sự cố và số lượt cho ba lịch. Ít nhất ba lượt mỗi cấu hình. Ghi trung vị, phạm vi, retry và hash; giữ cả lượt lỗi.
- **Trình diễn.** So sánh nguồn cân bằng, một nguồn chậm và nguồn tạm dừng. Cho xem lý do chọn nguồn.
- **Minh chứng.** CSV cấu hình, kết quả từng lượt, đồ thị và tiêu chí quay lui.
- **Rủi ro và dự phòng.** Ít mẫu hoặc đổi lịch liên tục → khởi động luân phiên, làm mượt số đo, giới hạn tần suất đổi.

## Tuần 6 · Dashboard theo sự kiện

Vũ phụ trách giao diện và bản đồ mạng. Huy phát sự kiện trạng thái. Tú giới hạn tần suất tiến độ, Toàn tích hợp SSE với API quản trị.

- **Nghiệm thu.** Mất luồng sự kiện rồi kết nối lại hiển thị đúng snapshot. Không nhân đôi job hay cộng lặp số khối. Kiểm tra sáng, tối, 1366×768.
- **Trình diễn.** Hiện thiết bị hết hạn, hàng đợi và tiến độ tải trên một màn hình.
- **Minh chứng.** Ảnh trước/sau, test mất kết nối, đo tải cập nhật so với polling.
- **Rủi ro và dự phòng.** SSE gián đoạn → nạp snapshot và dùng polling hiện tại.

## Tuần 7 · Thực nghiệm LAN và kiểm tra bảo mật

Huy phối hợp A, B, R trên các máy riêng. Tú chạy benchmark và thử phục hồi. Toàn kiểm tra ghép nối, thu hồi và TLS. Vũ đối chiếu lỗi với hồ sơ nghiệm thu.

- **Nghiệm thu.** Ghi số máy thật, IP đã ẩn khi chia sẻ, phiên bản, lịch ngắt và băm độc lập ở máy nhận. Chạy bộ hồi quy và lưu kết quả cả khi thất bại.
- **Trình diễn.** Dừng từng nguồn, khởi động lại R, phục hồi trên mạng thật và đối chiếu quyền.
- **Minh chứng.** Nhật ký thử, ảnh sạch, CSV và biên bản thiết bị.
- **Rủi ro và dự phòng.** Thiếu máy thứ ba → chạy hai máy và ghi rõ phạm vi; bố trí lượt ba máy bổ sung.

## Tuần 8 · Đóng gói và bảo vệ

Toàn chốt phiên bản và gói Windows. Huy viết hướng dẫn LAN. Tú chốt số đo, giới hạn và phục hồi. Vũ hoàn thiện Word, PowerPoint và video, cả nhóm tổng duyệt.

- **Nghiệm thu.** Giải nén trên máy Windows x64 thử riêng, chạy không cần IDE, mở hộp thoại chọn tệp, kiểm SHA-256, rà soát dữ liệu riêng và khôi phục bản phát hành.
- **Trình diễn.** Chạy gói sạch, demo sự cố và phân công trả lời câu hỏi.
- **Minh chứng.** Manifest phát hành, báo cáo, slide, video, checklist ký xác nhận.
- **Rủi ro và dự phòng.** Thiếu runtime hoặc thời gian → dùng portable có runtime đã kiểm chứng, ưu tiên tính năng qua cổng nghiệm thu.

## Video mô phỏng cuối kỳ

| Tuần | Sản phẩm cần chuẩn bị |
|---|---|
| 1 | Ý tưởng, kịch bản và bản thử giọng |
| 2 | Storyboard thiết bị và UDP Discovery |
| 3 | Hoạt cảnh yêu cầu ghép nối và xác nhận |
| 4 | Mô phỏng chia khối, kiểm tra, ghép tệp |
| 5 | Mô phỏng chọn nguồn và lập lịch thích ứng |
| 6 | Quay thao tác trên sản phẩm thực tế |
| 7 | Thu thuyết minh tiếng Việt, dựng phim, đồng bộ phụ đề |
| 8 | Xuất Full HD 1920×1080, 30 FPS và kiểm tra trình chiếu |

Storyboard tuần 2: mở trên ba node cùng mạng, cho gói truy vấn mang nonce chạy từ R đến A/B, vẽ hai phản hồi quay về, rồi chuyển sang màn hình danh bạ thật. Gắn nhãn “Mô phỏng” cho hoạt cảnh và “Thực nghiệm” cho cảnh quay ứng dụng. Thông tin ghép nối và lập lịch thích ứng thuộc kế hoạch tuần sau.

**Kịch bản thử giọng khoảng 30 giây**

“Khi mở danh bạ, máy nhận gửi một yêu cầu tìm thiết bị trong mạng LAN. Mỗi nguồn trả lời bằng một mã dành riêng cho lượt tìm này. Trên màn hình, hai nguồn có thể cùng địa chỉ IP nhưng vẫn được phân biệt nhờ định danh riêng. Nếu một nguồn im lặng, thời điểm quan sát cuối giúp người dùng biết thông tin đã cũ. Khi nguồn khởi động lại, máy nhận có thể nhận ra thiết bị quen thuộc và ghi nhận phiên chạy mới.”


## Điều kiện bảo toàn giao thức từ CK03.2 đến CK08

Mỗi giai đoạn CK04–CK08 phải giữ UDP Discovery, TCP và bắt tay ba bước, HTTP Request/Response, HTTPS/TLS 1.3/mTLS, SHA-256, Manifest/Availability Bitmap, Round-robin/Rarest-first, đa luồng, Checkpoint/Retry/Failover/Recovery và khả năng phân tích Wireshark. Không xóa chức năng giữa kỳ vì có chức năng mới.

Duy trì hai chế độ độc lập: (1) HTTP học tập trong môi trường cô lập, dữ liệu mẫu và kho riêng; (2) ghép nối rồi truyền tệp bằng HTTPS/mTLS, không tự hạ cấp HTTP. J-PAKE chỉ xác thực ghép nối ban đầu, không thay giao thức truyền tệp. Mọi kết luận thực nghiệm phải có minh chứng thật; phân biệt loopback với LAN vật lý. Xem [kiến trúc](../02_KIEN_TRUC/KIEN_TRUC_DE_XUAT.md).


## Cập nhật V2 — CK03.2 và CK04, 18/12/2026

Bản V2 được lập từ kế hoạch hiện có; trước CK04 repository chưa có tệp mang tên V2. Giữ nội dung phân công và kế hoạch tám tuần làm định hướng, không coi đó là lịch sử đóng góp cá nhân.

- CK01–CK03.2: đã triển khai; F6 GUI và LAN vật lý còn tạm hoãn.
- CK04: đã tích hợp SQLite/migration, queue và history; đã chốt phạm vi loopback: Maven 526 assertions, core 66 và CSV 64 tệp hash khớp. Xem [hồ sơ CK04](../CK04/KIEN_TRUC_SQLITE.md).
- Tại thời điểm chốt CK04, CK05–CK08 chưa triển khai thêm; trạng thái CK05 mới nhất xem phần cập nhật cuối tài liệu. Không bỏ các giao thức/chức năng giữa kỳ để làm chức năng nâng cao.
- CK04 không đóng gói Portable mới, không tạo Word/PDF/PPTX/ZIP minh chứng. Chỉ thử runtime hiện có bằng build mới trong thư mục tạm.
- Nội dung thư mục nhiều cấp của kế hoạch ban đầu là định hướng cần đối chiếu phạm vi tiếp theo; Prompt CK04 hiện tại triển khai hàng đợi nhiều tệp và xử lý tên đích, không tuyên bố đã có API truyền cây thư mục.
- Mọi animation/video phải gắn nhãn mô phỏng, tách cảnh thực nghiệm và số liệu thật. [Gợi ý video CK04](../CK04/GIOI_HAN_VA_VIDEO.md).


<!-- CK05 CURRENT -->
## CK05 — cập nhật 18/12/2026
Đã hoàn thiện phạm vi Adaptive, cân bằng tải, limiter, UI phân tích và benchmark B01–B10. [Kiểm chứng](../CK05/BAO_CAO_CK05.md). CK06–CK08 chưa triển khai. Tiếp tục bảo toàn UDP/TCP/HTTP học tập/HTTPS TLS1.3 mTLS/J-PAKE/SHA-256/bitmap/đa luồng/recovery/Wireshark; không coi loopback là LAN vật lý.
