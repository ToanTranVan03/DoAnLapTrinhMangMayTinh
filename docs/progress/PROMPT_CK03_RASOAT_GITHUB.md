# Rà soát và lưu phiên bản CK01–CK03 · 18/12/2026

Project duy nhất D:\DoAnLapTrinhMang, branch feature/final-project. Worktree Final đã gỡ; main và tag local midterm-group6-v1 giữ f601af770b0eb4b214b64efda3448f784053cc38. Mục tiêu là lưu phần phát triển cần thiết và duy trì dữ liệu riêng tại máy.

## Đếm và chạy lại kiểm thử

| Chương trình Java | Phép kiểm tra |
|---|---:|
| IntegrationTest | 35 |
| NetworkExtensionTest | 55 |
| SecurityLifecycleTest | 47 |
| TransferOptimizationTest | 66 |
| DeploymentTest | 59 |
| ObservabilityTest | 20 |
| AcceptanceRegressionTest | 70 |
| FilePickerTest | 59 |
| DeviceRegistryTest | 17 |
| PairingTest | 22 |
| Tổng | 450 |

Build bằng build.ps1 -Test thoát 0. 450 phép Java đều đạt. Kịch bản CK02 thực thi thêm T18 (quản trị), T19 (bật/tắt dò) và T20 (truyền/phục hồi). Ba ca này cũng đạt trong lượt rà soát, hai nguồn mỗi bên 6/12 khối, checkpoint phục hồi 4 khối, SHA-256 c3b9158b88176f4e9346b3c554ffb883189adcdfb4563bff6ab3bbaa7f3e13ee.

453 trước đây là phép cộng 450 assertion Java với ba ca tích hợp CK02, có hai đơn vị khác nhau. 450 ở báo cáo dọn dung lượng chỉ đếm Java. Hai mươi ca CK02 gồm T01–T17 trong Java và T18–T20 trong script. Từ đây báo cáo riêng 450 phép Java, 3 ca tích hợp CK02 và thực nghiệm CK03, không dùng 453 làm số test Java.

CK03 chạy lại với ba JVM độc lập và mTLS, xác minh năm API dữ liệu bị từ chối trước ghép nối, được cấp sau ghép nối, rồi bị từ chối sau thu hồi. Chrome thao tác chấp nhận qua hộp thoại thật, chờ 121 giây và xác minh EXPIRED. Tải 12 MiB đủ 12 khối từ hai nguồn, checkpoint và SHA-256 hợp lệ. Kết quả lần này: {"ports": {"A": 63840, "B": 63841, "R": 63842}, "restoredChunks": 1, "state": "COMPLETED", "sha256": "3507409bb3a53f6978afe98c54de5dba111047e6d4e0500f9b983390010de69b"}.

Log, chứng thư/khóa thử và dữ liệu tạm nằm cục bộ trong target khi chạy. Giữ tổng hợp kỹ thuật trong tài liệu này rồi dọn kho thử. Không tạo bộ ảnh, ZIP, Portable hoặc worktree mới cho lần rà soát. Chrome headless dùng cầu nối loopback có chứng thư thử tới backend mTLS. Đây là một laptop, chưa xác minh LAN vật lý CK03 hoặc chọn chứng thư trực tiếp trong Chrome người dùng.

## Rà soát source và cấu hình

NodeIdentity ghi UUID/tên theo kho và tạo instance mới. DeviceRegistry xử lý phản hồi trùng, restart, cùng IP, xung đột và TTL; giới hạn 256 mục. PeerDiscovery giữ v1, thêm v2, kiểm nonce và endpoint từ datagram. PairingService gắn request/code với khóa và instance, hạn 120 giây, ba lần nhập sai, trạng thái đã xử lý giữ trong phiên. TrustedDevices lưu pin SPKI và policy bền. LanNode kiểm token/Origin ở quản trị và kiểm pin trên tất cả endpoint peer dữ liệu khi bật trusted-only. Kiểm thử bao phủ restart, đổi khóa và thu hồi. Khối đang gửi có thể hoàn tất trước request kế tiếp.

pom.xml giữ JDK release 21, UTF-8, main vn.doan.laptrinhmang.Main và các profile RunSourceA/B/ReceiverR tương ứng 8081/8082/8083, ba kho riêng. nbactions.xml parse hợp lệ và ánh xạ exec-maven-plugin. Bộ test Java dùng phương thức main, build.ps1 -Test là entry point thực thi đầy đủ. NetBeans F6 trực tiếp cần nhóm xác nhận trên máy.

## Kiểm soát nội dung công khai

.gitignore bổ sung Office/PDF, ZIP, media, Portable và thư mục minh chứng riêng. Chỉ chọn allowlist bên dưới. Thay đổi dọn tài liệu giữa kỳ, AGENTS.md, các báo cáo dọn dung lượng và dữ liệu riêng không thuộc commit này. Các tệp Office đã có trong lịch sử main tiếp tục giữ nguyên lịch sử; commit này không đưa thêm Office hoặc dữ liệu nhị phân.

Đã quét nội dung ứng viên cho PEM private key, token GitHub/cloud và các literal xác thực. TOKEN trong HTML là placeholder __TOKEN__, được backend điền lúc chạy. PairingTest kế thừa mật khẩu fixture công khai của SecurityLifecycleTest chỉ cho test; không chứa thông tin xác thực của người dùng. Script CK03 tạo mật khẩu thử ngẫu nhiên trong mỗi lần chạy. Dữ liệu khóa được sinh dưới target và không nằm trong allowlist.

## Hạn chế trước CK03.2

Ghép nối yêu cầu cấp phát chứng thư/truststore từ trước; chứng thư phải khớp IP/DNS. Registry đầy giữ bản ghi cũ. Giới hạn 64 request ghép nối trong mỗi phiên gồm cả yêu cầu đã xử lý, có thể bị peer có chứng thư làm đầy; chưa có quota riêng từng peer. I/O ghép nối giữ monitor dịch vụ trong thời gian timeout. Thu hồi hai chiều cần thực hiện trên hai máy. Chưa có CA tự động, quyền từng tệp, xác nhận F6 và kiểm thử LAN vật lý CK03. Xem CUOI_KY/CK03/BAO_MAT_VA_GIOI_HAN.md.

## Tệp thuộc commit

- .gitignore
- README.md
- PROJECT_STATUS.md
- build.ps1
- src/main/java/vn/doan/laptrinhmang/LanNode.java
- src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java
- src/main/java/vn/doan/laptrinhmang/NodeIdentity.java
- src/main/java/vn/doan/laptrinhmang/DeviceRegistry.java
- src/main/java/vn/doan/laptrinhmang/PairingService.java
- src/main/java/vn/doan/laptrinhmang/TrustedDevices.java
- src/main/resources/web/index.html
- src/test/java/vn/doan/laptrinhmang/DeviceRegistryTest.java
- src/test/java/vn/doan/laptrinhmang/PairingTest.java
- scripts/ck02_demo.py
- scripts/ck03_demo.py
- CUOI_KY/01_KE_HOACH/CHECKLIST_NGHIEM_THU.md
- CUOI_KY/01_KE_HOACH/DANH_SACH_TINH_NANG.md
- CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN.md
- CUOI_KY/01_KE_HOACH/PHAN_CONG_THANH_VIEN.md
- CUOI_KY/01_KE_HOACH/RISK_REGISTER.md
- CUOI_KY/02_KIEN_TRUC/DANH_BA_CK02.md
- CUOI_KY/02_KIEN_TRUC/DANH_GIA_SOURCE_HIEN_TAI.md
- CUOI_KY/02_KIEN_TRUC/KIEN_TRUC_DE_XUAT.md
- CUOI_KY/02_KIEN_TRUC/KIEN_TRUC_HIEN_TAI.md
- CUOI_KY/07_TAI_LIEU_KY_THUAT/CHAY_CK02.md
- CUOI_KY/07_TAI_LIEU_KY_THUAT/CONG_NGHE.md
- CUOI_KY/CK03/KIEN_TRUC_API.md
- CUOI_KY/CK03/BAO_MAT_VA_GIOI_HAN.md
- CUOI_KY/CK03/HUONG_DAN_DEMO.md
- CUOI_KY/CK03/BAO_CAO_CK03.md
- docs/progress/PROMPT_CK03_RASOAT_GITHUB.md
