# Báo cáo CK03.2 — Ghép nối tự động và Portable bảo mật

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày: 18/12/2026. Project duy nhất D:/DoAnLapTrinhMang; nhánh feature/final-project. Không commit/push; không sửa main, FINAL_V4, Portable V2 giữa kỳ hay ZIP nộp bài.

## Mục tiêu và kết quả triển khai

Kế thừa CK03, bổ sung J-PAKE chuẩn Bouncy Castle 1.87 (NIST_3072), tự tạo khóa/chứng thư riêng từng node, cấp tin cậy sau xác nhận khóa, HTTPS/mTLS không hạ cấp HTTP. Bổ sung hạn mức bền vững, mã 120 giây, 3 lần sai khóa 60 giây, chống phát lại, thu hồi hai chiều và hàng đợi offline. Backend kiểm pin và grant đối ứng trước dữ liệu. Giao diện có đếm ngược, lần thử, khóa, thu hồi xác nhận, lỗi đổi khóa; sáng/tối và hai độ phân giải.

Tệp chính thay đổi: Main.java, LanNode.java, PairingService.java, Wire.java, web/index.html, pom.xml, build.ps1; thêm AutoIdentity.java, LocalAdminGateway.java, PairingGuard.java, PakeService.java, PakeWire.java, TrustJournal.java, Pairing32Test.java, tools/portable/ và scripts/ck032_acceptance.py. Các đường dẫn Java nằm trong src/main/java/vn/doan/laptrinhmang. Không ghi đè thay đổi cục bộ ngoài phạm vi.

## Kiểm thử tự động và thực nghiệm

- build.ps1 -Test bản cuối: **477 assertions Java**, gồm 450 cũ và 27 mới; không bỏ qua thất bại. Maven test trước lượt gia cố cuối cũng BUILD SUCCESS với cùng 477 assertions; bản cuối xác minh bằng build.ps1.
- Ba tích hợp CK02 chạy lại: định danh restart, danh bạ UDP, truyền hai nguồn và phục hồi; nguồn 6/6 khối, phục hồi 1 khối, SHA-256 8d100fdf01bed6abcc6aa74b5d3ea04c2f8d74385d8ef36a88580047370d7907.
- Bản Portable cuối: **51 kiểm tra PASS** qua script, ít nhất ba JVM độc lập. UI A/B/R 23081/23082/23083, peer 33081–33083, bootstrap 43081–43083. Không phải LAN nhiều laptop.
- Thực sự chờ mã hết hạn 121 giây, kiểm sai mã, replay, khóa và restart; UUID giữ nguyên, instance thay đổi; ba chứng thư khác nhau. Thử cùng UUID với khóa mới bị từ chối, quyền cũ không bị ghi đè.
- MP4/PDF/PNG/ZIP mẫu hợp lệ, tên tiếng Việt và khoảng trắng: SHA-256 khớp. Chia sẻ tại vị trí nguồn, không có bản sao nguồn do chức năng công bố; các bản A/B do chính kịch bản thử tạo có chủ đích.
- Tệp mới 134217728 byte: **128/128 COMPLETED**, khôi phục **20** khối từ đĩa; nguồn A **6**, B **122**, tổng **128**. SHA-256 A/B/R: `d53e2743a497f8aaad4598ca95e5d819f190398fdf73e4e99cb6b757472dd282`. Bản đồ cuối hiển thị 108 khối mạng trong lần chạy mới và 20 khối từ đĩa; thống kê nguồn tích lũy vẫn 128. Ảnh thực tế ghi retry 74, failover 66 sau chủ động dừng nguồn, không che số liệu bất lợi.
- Cả hai nguồn dừng tạo WAITING; restart Receiver bảo toàn checkpoint, bật lại B tải tiếp. Thu hồi khi R offline lưu PENDING qua restart, hai chiều trả 403, đồng bộ khi online; generation thu hồi cũ không xóa grant mới.
- TLS thực tế **TLSv1.3**, kiểm chứng thư/hostname và client certificate. Không tắt xác thực. Bootstrap từ chối Origin trình duyệt; secure policy không thể chuyển unrestricted.
- CHECK_ENVIRONMENT.bat chạy thành công từ đường dẫn có dấu và khoảng trắng. START/STOP/STOP_ALL thử qua cùng RUN.ps1; STOP_ALL dừng đúng supervisor, JVM ngoài ứng dụng tiếp tục sống. Không can thiệp JVM VS Code đang chạy.
- Wireshark loopback: 32 gói UDP, 5 HTTP requests, 7 SYN, 7 SYN/ACK, 137 ACK không payload, 4 bản ghi hỗ trợ TLS 1.3. Đây là số gói toàn capture, không gọi tất cả ACK là bước 3 của cùng một phiên. HTTP mẫu riêng; secure peer vẫn mTLS. Capture gốc chỉ giữ cục bộ, không đưa Git.

## Portable phát hành cục bộ

[LAN_TRANSFER_PRO_NHOM_6_CK03_2_PORTABLE.zip](../../LAN_TRANSFER_PRO_NHOM_6_CK03_2_PORTABLE.zip): 55319042 byte (52.76 MiB), 332 entries, CRC PASS. SHA-256 `355732fd484eeb6a23e40af5c248094f8e8a26c812b8884066f67c14493bd1e6`. JAR trong ZIP khớp bản build cuối. Giải nén và chạy chính nội dung bản này; runtime Temurin 21.0.13.1+2, kèm java.desktop/keytool. Không chứa khóa/chứng thư riêng, kho dữ liệu, tệp truyền hay token có sẵn. Chỉ một ZIP Portable chính thức được tạo.

[Hướng dẫn 1/2/3 laptop](HUONG_DAN_SU_DUNG.md), [NetBeans](HUONG_DAN_NETBEANS.md), [kiến trúc/API/bảo mật](KIEN_TRUC_VA_BAO_MAT.md), [JSON thực nghiệm](evidence/results.json), [ảnh tổng hợp](evidence/Tong_hop.png), [SHA ZIP](PORTABLE_SHA256.txt). Ảnh 01–18 ghi sáng, tối, ghép nối, hết hạn, khóa, đa nguồn, WAITING, RECOVERY, hoàn tất và đổi khóa. Mã xác nhận đã che khi chụp. File 17 là PCAPNG thử riêng; không thay ảnh Wireshark giữa kỳ.

## Vấn đề, khắc phục và giới hạn

Runtime Windows không khởi động ổn định khi DLL nằm trong đường dẫn Unicode; dùng junction ASCII có ACL riêng và kiểm đích, không nhân bản runtime. keytool dùng cwd security với tên tệp tương đối. HttpURLConnection bỏ Origin nên gateway/launcher chuyển sang HttpClient. Kịch bản thử ban đầu tái sử dụng fixture và profile Chrome gây lỗi; sửa thư mục riêng mỗi lượt rồi chạy lại đầy đủ 51 kiểm tra thành công. Ảnh phục hồi từng chọn nhầm phiên nhỏ; đã sửa chọn đúng SHA tệp 128 MiB và chụp lại. Không kết luận các lượt thử thất bại đó là thành công.

Chưa xác minh LAN vật lý CK03.2, F6 GUI (native pipe của công cụ điều khiển không tồn tại), Windows tài khoản tiêu chuẩn trên máy thứ hai hoặc kiểm toán bảo mật độc lập. Không đánh đồng CLI với IDE. Cơ chế kiểm quyền đối ứng tăng request và đóng quyền khi chiều ngược lỗi; request chunk đã bắt đầu có thể hoàn tất trước thu hồi. Xem tài liệu bảo mật để biết hạn mức và dữ liệu khóa cục bộ. Không triển khai CK04.

## Dọn dẹp, Git và bước tiếp

Đã dừng đúng JVM thử, xóa khoảng 1.53 GiB fixture/kho khóa/runtime giải nén tạm trong target và junction thử đúng đích; giữ minh chứng, JAR và dependency cần phát triển. D còn khoảng **10.01 GiB** tại lúc ghi báo cáo. Không backup toàn project/worktree/ZIP mới. Thay đổi Git sẵn có ngoài CK03.2, kể cả xóa tài liệu cũ, giữ nguyên; không stage/commit/push. main và tag giữa kỳ không đổi.

Yêu cầu kế thừa UDP/TCP/HTTP/HTTPS/TLS1.3/mTLS/SHA-256/Manifest/Bitmap/Round-robin/Rarest-first/đa luồng/Checkpoint/Retry/Failover/Recovery/Wireshark đã ghi trong PROJECT_STATUS.md, kiến trúc và kế hoạch 8 tuần. CK04–CK08 phải duy trì cả HTTP học tập cô lập và truyền bảo mật không downgrade. Bước tiếp: người dùng gửi ZIP sạch cho hai/ba laptop, xác nhận F6 nếu dùng IDE, chụp LAN thật theo checklist; chưa tự phát triển CK04.
