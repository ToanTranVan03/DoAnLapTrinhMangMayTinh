# Prompt 28 · NetBeans và demo trực tiếp

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Hồ sơ đánh giá](../../CHATGPT_REVIEW.md) · [Bản sửa trước](../BAO_CAO_KHAC_PHUC_RESTART.md)

## Mục tiêu và tệp thay đổi

Cập nhật JAR để trình diễn khôi phục nguồn, kiểm tra cấu hình Run và chuẩn bị tài liệu thực hành. Bổ sung [F6](../HUONG_DAN_NETBEANS_F6.md), [một laptop](../HUONG_DAN_DEMO_1_LAPTOP.md), [LAN](../HUONG_DAN_DEMO_LAN_NHIEU_MAY.md), [xử lý sự cố](../XU_LY_SU_CO_KHI_BAO_CAO.md), [phiếu nhanh](../PHIEU_NHANH_DEMO.md) và nhật ký này. Cập nhật hai hồ sơ đầu trang. Không cần đổi Java, cấu hình Maven, script, Word V6 hay PowerPoint V8.

## Môi trường và bản dựng

Ba JVM dùng JAR ở 8081–8083 và một lượt debug dùng target/classes ở 8084. Đã xác minh đường dẫn và cổng trước khi dừng đúng bốn tiến trình được phép. Giữ JVM dịch vụ Java của VS Code. Không thay đổi Firewall, Defender hoặc cấu hình cá nhân.

- Java mặc định 22.0.2. Dùng JAVA_HOME tạm thời trỏ tới JDK 21.0.9 khi chạy [build.ps1](../../build.ps1) với -Test trên bản sao và ở gốc. Cả hai kết thúc mã 0. Nguồn và tài nguyên trùng từng byte, hai JAR có cùng 29 mục và nội dung giải nén giống nhau. Manifest trỏ tới [Main](../../src/main/java/vn/doan/laptrinhmang/Main.java), DownloadJob.class có pendingPeer.
- SHA-256 của target/lan-transfer.jar tại gốc trong lượt này là `87418CF3EB76A158B4EE8154D3FF429AEE8EC7E2D8A8D7C0AD72AE5D51C1B348`. Đóng gói lại có thể đổi dấu thời gian trong ZIP.
- Đạt 352/352 kiểm tra mỗi lượt. Integration 35, NetworkExtension 55, SecurityLifecycle 47, TransferOptimization 66, Deployment 59, Observability 20, AcceptanceRegression 70. Tại gốc, kiểm tra dữ liệu hỏng phát cảnh báo broken. Ca nguồn A cố ý trả dữ liệu lỗi báo FAIL sau 1,005 s (0/0), AB PASS sau 0,058 s (0/3). Bộ kiểm tra xác nhận xử lý đúng hai trường hợp.
- NetBeans 22 cài tại Program Files, netbeans.conf chỉ JDK 22. mvn không nằm trên PATH. Dùng java/maven/bin/mvn.cmd của IDE (3.9.6), ngoại tuyến với JDK 22, biên dịch 13 nguồn release 21. Đọc action run từ [nbactions.xml](../../nbactions.xml) và kích hoạt từng profile của [pom.xml](../../pom.xml) trong bản sao. Cả bốn JVM chạy đồng thời, HTTP 200 ở 8080–8083, đúng Data riêng, A và B trả cùng id. Đã thử [prepare-netbeans-demo.ps1](../../prepare-netbeans-demo.ps1) trên bản sao mới.
- Kho F6 ở gốc giữ nguyên. Hai mẫu 134 217 728 byte có cùng SHA-256 `ce2c108f9fd7162b95cc6ba1f8c18ad74fab5273d9d7d1b7dde00bb309a4e998`. R có hai URL, round-robin, 1024 KiB/s và chưa có phiên tải.

## Quan sát CLI và HTTP trên loopback

Chạy `.\demo.ps1 -SizeMiB 128 -FirstPort 8081` tại gốc. [Script](../../demo.ps1) xác nhận hai nguồn qua UDP và danh mục. Tải trang Web, điều khiển bằng API và các phím script qua đầu vào chuẩn. Mỗi node có kho riêng. Giới hạn tổng 1024 KiB/s.

| Mốc | A | B | Tổng | Retry |
|---|---:|---:|---:|---:|
| Đang tải | 2 | 2 | 4 | 0 |
| A tắt | 2 | 7 | 9 | 4 |
| B cũng tắt, WAITING | 2 | 7 | 9 | 13 → 21 |
| B bật, tải tự tiếp tục | 2 | 8 | 10 | 27 |
| R mở lại, PAUSED | 2 | 8 | 10 | 27 |
| A bật, resume, COMPLETED | 60 | 68 | 128 | 30 |

Sau khi dừng R có 10 tệp khối, checkpoint ghi 2 và 8. Cuối phiên có 27 yêu cầu lỗi trong kịch bản chủ động ngắt nguồn. 128/128 khối khớp manifest, 0 khối thiếu nguồn, historyCoverage=complete, 134 217 728 byte. SHA-256 mẫu và đầu ra cùng bằng `896fe857be65caf0fa91109505179b630debff44308fd9062ba55b380f8b6df9`. Xác nhận lại bằng cả hai đoạn PowerShell trong tài liệu. Đã thoát Q, dừng các lượt Maven thử riêng, kiểm tra không còn TCP lắng nghe hoặc UDP giữ 8080–8084. Không đưa JAR, dữ liệu phiên hoặc bản ghi thô vào Git.

## Hạn chế và việc cần làm tại máy

Kết nối điều khiển giao diện Windows báo lỗi native pipe (OS error 2) sau khi thử lại. Chưa xác nhận mở dự án, phím F6, nút Stop hoặc thao tác trình duyệt bằng chuột. Cần chạy checklist F6 và tập với máy chiếu. Cần thử riêng hai mô hình LAN thật, ghi rõ kết quả UDP và HTTP vào [phiếu LAN](../PHIEU_KIEM_THU_LAN.md). Chênh lệch retry có thể xảy ra như Prompt 27 dù lần này giữ nguyên qua restart.
