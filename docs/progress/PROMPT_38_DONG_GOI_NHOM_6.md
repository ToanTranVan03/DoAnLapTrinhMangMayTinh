# 15/12/2026 · Kiểm tra và đóng gói Nhóm 6

Mục tiêu là giữ nguyên tài liệu duyệt, kiểm tra khả năng chạy lại và tách ba gói giảng viên, ôn tập, mã nguồn. Bản cục bộ nằm trong NOP_BAI_GIUA_KY_NHOM_6_FINAL. Báo cáo, checklist và danh sách xét duyệt Git ở 04_KIEM_TRA_VA_HUONG_DAN. Không công khai các gói.

**Nhóm 6 · 15/12/2026.** Trưởng nhóm Trần Văn Toàn điều phối demo. Bộ nộp tại máy dùng Word V9 và PowerPoint V11 HUTECH, 35 slide. Giao diện LAN Transfer có logo và biểu tượng A xanh dương, B tím, R xanh ngọc. [Chạy NetBeans](../HUONG_DAN_NETBEANS_F6.md)

Đã cập nhật [README](../../README.md), [trạng thái](../../PROJECT_STATUS.md), [đánh giá](../../CHATGPT_REVIEW.md), hướng dẫn F6 và [script demo](../../demo.ps1). [Giao diện](../../src/main/resources/web/index.html) và [máy chủ](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) giữ bản 37.2. Không có nhật ký 37.2 riêng trong docs/progress. Đối chiếu bằng mã và ảnh thử tại máy.

## Thực thi trên Windows

- NetBeans 22 đi kèm Maven 3.9.6, JDK 22.0.2, release 21. Cả RunDefault, RunSourceA, RunSourceB, RunReceiverR đều qua Maven process-classes ngoại tuyến với cache tại máy. Cổng 8080–8083 theo thứ tự, kho riêng. nbactions.xml dùng vn.doan.laptrinhmang.Main. F6 và ba biểu tượng đã được người dùng xác nhận trước đó. Chưa bấm F6 trên bản giải nén hay thử máy trắng chưa có plugin.
- Bản dựng riêng và hai bản giải nén cuối đều đạt 352/352 kiểm tra qua build.ps1 -Test. Bảy nhóm lần lượt 35, 55, 47, 66, 59, 20, 70. DeploymentTest chủ động tạo một lượt lỗi để kiểm tra ghi nhận thất bại.
- Lỗi khi thử nháp gồm UDP bind bị chiếm và demo.ps1 không đọc được cú pháp mới của khai báo TOKEN. Chưa xác định tiến trình gây xung đột. Chạy tuần tự và sửa duy nhất biểu thức đọc khai báo trong script. Bỏ bảng số slide V6 khỏi bản phân công đóng gói, dùng V11. Không sửa Java, HTML hay FINAL_V2.
- Hai lượt demo.ps1 -SmokeTest dùng 8 MiB do script tạo với cùng seed. ZIP source dùng 18081–18083, ZIP giảng viên dùng 18181–18183. Cả hai qua UDP, A cấp 4 khối và B cấp 4 khối, restart nguồn và R thành công. SHA-256 của mẫu, A, B và đầu ra R đều là `744b3ed2db5c838a3b2e4b68ebb1eae1793129f365532012d2208a05f4970620`. Đây là loopback, chưa thử LAN vật lý.
- Đối chiếu tài nguyên trong JAR với src/main/resources/web. Chrome giới hạn loopback trên JAR từ ZIP source hiển thị logo, tiêu đề Nhóm 6, chuyển được sang trình diễn 1366×768 khi chưa tải. Các PNG 16/32, ICO và SVG trên ba cổng đều HTTP 200. CSS và JS nhúng cục bộ. Không yêu cầu CDN để chạy giao diện.

## 15/12/2026 · Chốt phiên bản 38.1

Nhóm 6 đã xác nhận Trần Văn Toàn là trưởng nhóm. Giữ nguyên bảng Excel gốc và ba ZIP. Đã đối chiếu danh sách 24 tệp, kiểm tra diff, tài nguyên và SHA-256 của ba gói. Mã nguồn và script demo trùng với bản đóng gói. Không thay đổi nghiệp vụ hoặc chạy lại bài đo ở bước rà soát này. Trước khi trình bày cần thử máy chiếu, bấm slide 10 và bấm giờ.
