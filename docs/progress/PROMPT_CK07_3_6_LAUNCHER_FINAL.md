# CK07.3.6-LAUNCHER-FINAL — hoàn thiện Launcher

Ngày 21/12/2026. LAN Transfer Pro – Nhóm 6 – HUTECH. Nhánh `feature/final-project`.

## Mục tiêu và phạm vi

Bổ sung mở trang quản trị hàng loạt, sửa thông báo lỗi sai, giảm cập nhật layout thừa và xử lý lỗi TLS khi JVM có ít carrier. Giữ entry point NetBeans, giao thức, xác thực, dữ liệu và thay đổi ngoài phạm vi. Không đóng gói Portable, không sửa hồ sơ giữa kỳ, không sản xuất video.

## Thay đổi thực tế

- [Launcher.java](../../tools/portable-final/Launcher.java): nút **Mở tất cả trang quản trị** cạnh nút chạy A/B/R; chỉ nhận vai trò A, B, R thuộc Launcher, đã sẵn sàng, không có lỗi và không đang chuyển trạng thái. URL lấy từ cấu hình cổng thực tế, giới hạn localhost, không ghép token hoặc mở cổng TLS/ghép nối/LAB.
- Mở theo thứ tự A → B → R trên worker riêng ngoài Swing EDT. Chống trùng theo vai trò trong cùng đợt và khoảng debounce; giữ nút mở riêng, tiếp tục vai trò khác khi một lần mở thất bại, gom thông báo lỗi.
- Phân biệt thông tin bình thường, cảnh báo cổng bận và lỗi thật. Trước đây handler chi tiết luôn truyền icon lỗi dù nội dung không có lỗi. Không xóa lỗi dừng thật để làm đẹp giao diện.
- Chỉ cập nhật icon/style khi fingerprint trạng thái đổi; dành sẵn chiều rộng vùng nút phụ; kiểm tra generation khi áp dụng kết quả poll. Khóa UI theo root và vòng đời worker ngăn khởi tạo view trùng trong cùng tiến trình.
- [LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java): `HttpsServer` thực hiện handshake trước handler. Trên JDK21, các stack `SSLStreams.doHandshake`/socket read có thể ghim virtual carrier; bản cũ thất bại khi `ActiveProcessorCount=1/2`. HTTPS dùng platform executor tạo lười, tối đa 16–64 worker, không có hàng đợi socket vô hạn; HTTP học tập và tác vụ virtual khác giữ nguyên. Executor được dừng cùng node. Không đổi thuật toán mật mã, trust, Origin, CSP hoặc quyền truy cập.
- [DesktopEntryPointTest.java](../../src/test/java/vn/doan/laptrinhmang/DesktopEntryPointTest.java) biên dịch trong fixture source tối thiểu, tránh ghi đè lớp Launcher đang được IDE sử dụng.

## Kiểm chứng

| Nhóm | Trạng thái tại lần cập nhật này | Phạm vi |
|---|---|---|
| Clean Maven package | PASS, 693 assertions Java | 681 cũ + 12 kiểm tra carrier TLS mới; không lấy Surefire 0 làm tổng |
| CPU trước sửa | 1/2 thất bại; 4/native đạt | Cùng SecurityLifecycleTest; không phải affinity CPU vật lý |
| CPU sau sửa | PASS 24/24 lượt | 1/2/4/native × 3 lần × 2 bộ: SecurityLifecycleTest và TlsCarrierRegressionTest |
| Nút mở quản trị | PASS 45 assertions / 35 tình huống chính | Bộ chọn vai trò, URL, mock browser, lỗi, chống trùng, slow opener/EDT; không phải OS browser GUI |
| Launcher cũ | PASS 74/74 | Component Swing ẩn, 20 vòng đóng/mở, 10 chu kỳ node và xác nhận hủy dừng |
| Maven tương đương F6 | PASS 10/10 | Bootstrap thật, kiểm tra không tự bật node, khóa UI trùng và hủy đúng tiến trình; chưa phải NetBeans GUI |
| Unicode | PASS 7/7 | Source/classpath/cwd có dấu và khoảng trắng, cùng JDK cố định; định danh bền vững và instance đổi sau restart |
| Bố cục Launcher | PASS 30 tổ hợp | 6 độ phân giải × 5 mức scale mô phỏng; component render, chưa phải native DPI |
| Web | PASS 352/352 | 11 trang, sáng/tối và các kích thước/zoom của harness hiện hành |
| Protocol Lab / Guided | PASS 12 bài/67 bước và 20 chương | Quan sát trên Chrome headless riêng |
| Replay / gateway | PASS | 8 MiB ±1 byte, 32 MiB, 20.000 frame, restart, seek và kiểm tra xác thực; 64 MiB trả 413 đúng giới hạn |
| Lỗi ổ đĩa / Engine | PASS 10/10 và 8/8 | Fault injection trong sandbox |
| Tích hợp Launcher | PASS | Ba JVM loopback, mở trang chung/riêng, cổng bận, lỗi khởi động thật, 16 MiB đa nguồn và Recovery, SHA-256 A/B/R |
| Soak mới | PASS, 1803.55 giây / 246 mẫu | 16/128/256 MiB, SHA-256 A/B/R khớp; hai nguồn cùng đóng góp; không cộng lượt FAIL cũ |
| NetBeans F6 GUI / OS browser | BLOCKED | Native computer-use không kết nối được; không dùng CLI để kết luận GUI đã nghiệm thu |
| LAN nhiều máy vật lý | NOT RUN | Không có nhiều thiết bị trong môi trường kiểm thử này |

Các receipt, ảnh và checkpoint đầy đủ được giữ riêng ở `CUOI_KY/CK07_3_6_LAUNCHER_FINAL/`, không đưa dữ liệu runtime lên Git. Build/test dùng thư mục tạm ổ D và runtime JDK21 cố định. Sandbox được tách dữ liệu, SQLite, PID và cổng; các fixture A/B có thể dùng hardlink bất biến để tiết kiệm dung lượng. SHA được đọc lại qua từng đường dẫn A/B và tệp R nhận qua mạng.

## Lịch sử bất lợi và giới hạn

- Không sử dụng các ảnh render đen ban đầu làm minh chứng giao diện; harness đã chuyển sang vẽ vùng nội dung component và layout trước khi chụp. Ảnh gốc và provenance được giữ cục bộ.
- Lượt tích hợp gặp timeout Replay khi 7 tab Receiver cùng giữ SSE. Backend đã COMPLETED; đóng 6 tab thử dư làm cùng yêu cầu nạp được 193 frame. Đây là giới hạn nhiều kết nối/tab cùng origin; không sửa dữ liệu, không tăng timeout để che lỗi. Soak giữ một tab mỗi vai trò, có thực thi nút mở chung/riêng rồi chỉ đóng tab dư thuộc Chrome test riêng.
- Một lượt FAIL khác do reader Windows chặn atomic rename JSON của harness. Đổi IPC sang ghi JSON, reader chỉ thử lại khi đọc dở; giữ nguyên timeout nghiệp vụ. Lượt chạy lại đạt; lỗi lịch sử được bảo toàn.
- Lượt soak đầu không đạt WAITING vì harness bấm primary A khi A đang dừng: nút lúc đó là **Khởi động A**, nên A đã chạy lại. Log lệnh xác nhận STOP_A → OPEN_A → 3/3, sau STOP_B vẫn còn A/R. Đã sửa guard của lệnh OPEN trong test và chỉ chọn vai trò ready; không đổi sản phẩm hoặc tăng timeout. Lượt mới tính giờ riêng, không cộng lượt FAIL.
- Trong lượt soak mới, hạn tốc độ test được điều chỉnh qua API 512 → 256 → 128 KiB/s để giữ khoảng quan sát restart trên host chậm; kịch bản sau đó dùng Adaptive/1024 KiB/s. Đây là kiểm tra ổn định có hạn tốc độ, không phải benchmark thông lượng hoặc bằng chứng zero overhead.
- Mã thoát Maven khác 0 trong các bước hủy bootstrap có chủ đích được giữ trong log; điều kiện PASS là đã mở đúng một Launcher, không tự bật node, rồi thu hồi đúng child. Không dùng các mã hủy này để gọi một build thất bại là BUILD SUCCESS.
- Source harness cũ có 20 vòng đóng/mở và 10 chu kỳ A/B/R, đủ giải thích các cửa sổ tương ứng trong kiểm thử. Chưa có bằng chứng để quy mọi lần Launcher xuất hiện trên máy người dùng cho harness. Các lượt tự động hiện chạy component ẩn.
- Không tái hiện/quan sát trực tiếp hiện tượng giật trên desktop người dùng. Giảm cập nhật layout thừa có căn cứ từ source; số liệu EDT trong soak chỉ phản ánh component test, không thay thế cảm nhận native Windows.
- Trình duyệt mặc định quyết định tab/cửa sổ mới hay dùng lại; Launcher không đọc hoặc điều khiển tab cá nhân. Nên giữ một tab mỗi node.

## Mở lại và nghiệm thu trực tiếp

Xem [hướng dẫn F6 hiện hành](../HUONG_DAN_NETBEANS_HIEN_HANH.md). Clean and Build → RunDefault → F6 → chọn Loopback khi thử một laptop → **Chạy A / B / R trên máy này** → chờ sẵn sàng → **Mở tất cả trang quản trị**. Kiểm tra thêm mở riêng, mở thư mục tệp nhận, hướng dẫn offline qua ứng dụng mặc định và native DPI trên máy thật.

## Tái tạo và bước tiếp

Sau Maven build, dùng [harness source tree](../../scripts/verify_source_tree.py) cho smoke/full. Các script `ck0736_launcher_final.py`, `ck0736_launcher_checks.py`, `ck0736_launcher_session.py` điều phối kiểm thử riêng của checkpoint, xem docstring và đường dẫn output trong source. Cần Windows, JDK21, Maven/NetBeans Maven, Chrome, Node và dependency QA trong `scripts/requirements-ck07.txt`.

Chưa triển khai CK07.3.7. Phần tự động trên một laptop đạt; chuyển giai đoạn có điều kiện nghiệm thu trực tiếp F6 GUI, ứng dụng mặc định và DPI trên máy người dùng. LAN vật lý tiếp tục nghiệm thu riêng. Kết quả commit/push và fresh clone sau thời điểm commit được lưu tại checkpoint cục bộ; không dùng kiểm thử loopback để kết luận LAN vật lý.


## Số liệu soak cuối

- Thời gian thực tế: **1.803,55 giây**, 246 mẫu; một lượt liên tục sau sửa harness. Không cộng lượt thất bại.
- 128 MiB: A=49, B=79; 256 MiB: A=128, B=128; 16 MiB: A=8, B=8. Tổng khối nguồn bằng số khối hoàn thành; SHA-256 được đọc độc lập A/B/R và khớp cả ba tệp.
- Receiver restart: 122/128 khối phục hồi; thống kê A=46, B=76 giữ nguyên qua restart, sau đó nhận thêm sáu khối và hoàn thành.
- EDT round-trip của harness: median 1,105 ms, p95 2,233 ms, max 30,772 ms. Đây là component ẩn, không phải phép đo giật hình native Windows.
- RSS Launcher tối đa 188,34 MiB; Receiver tối đa 187,23 MiB. Console error counter 0; frame Launcher luôn 1 trong các mẫu; không còn JVM test dư khi kết thúc.
- Giai đoạn truyền ba tệp hoàn thành trước khi hết soak; phần còn lại duy trì Dashboard/SSE, mở quản trị, chuyển trang và Replay. Không gọi đây là truyền dữ liệu liên tục suốt 30 phút hoặc bằng chứng không có rò rỉ dài hạn.
- Giữ backup nguyên bản 108/108 hash. Dọn chỉ sandbox của checkpoint sau khi đối chiếu bằng chứng; source/config không đổi do thao tác dọn. Không sửa main/tag, FINAL hoặc Portable.

## Tệp thuộc checkpoint

- [.gitignore](../../.gitignore)
- [README.md](../../README.md)
- [PROJECT_STATUS.md](../../PROJECT_STATUS.md)
- [build.ps1](../../build.ps1)
- [pom.xml](../../pom.xml)
- [docs/HUONG_DAN_NETBEANS_HIEN_HANH.md](../../docs/HUONG_DAN_NETBEANS_HIEN_HANH.md)
- [docs/progress/PROMPT_CK07_3_6_LAUNCHER_FINAL.md](../../docs/progress/PROMPT_CK07_3_6_LAUNCHER_FINAL.md)
- [scripts/ck0736_launcher_final.py](../../scripts/ck0736_launcher_final.py)
- [scripts/ck0736_launcher_checks.py](../../scripts/ck0736_launcher_checks.py)
- [scripts/ck0736_launcher_session.py](../../scripts/ck0736_launcher_session.py)
- [scripts/verify_source_tree.py](../../scripts/verify_source_tree.py)
- [src/main/java/vn/doan/laptrinhmang/LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java)
- [src/test/java/vn/doan/laptrinhmang/DesktopEntryPointTest.java](../../src/test/java/vn/doan/laptrinhmang/DesktopEntryPointTest.java)
- [src/test/java/vn/doan/laptrinhmang/TlsCarrierRegressionTest.java](../../src/test/java/vn/doan/laptrinhmang/TlsCarrierRegressionTest.java)
- [tools/portable-final/Launcher.java](../../tools/portable-final/Launcher.java)
- [tools/portable-final/tests/ComponentLifecycle.java](../../tools/portable-final/tests/ComponentLifecycle.java)
- [tools/portable-final/tests/LauncherAdminTest.java](../../tools/portable-final/tests/LauncherAdminTest.java)
- [tools/portable-final/tests/LauncherRenderTest.java](../../tools/portable-final/tests/LauncherRenderTest.java)
- [tools/portable-final/tests/LauncherSessionTest.java](../../tools/portable-final/tests/LauncherSessionTest.java)
