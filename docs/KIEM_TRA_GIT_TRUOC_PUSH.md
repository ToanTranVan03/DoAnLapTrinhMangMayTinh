# Kiểm tra repository trước khi công khai

Ngày 15/12/2026. Người sở hữu đã cho phép commit và push lên nhánh main của ToanTranVan03/DoAnLapTrinhMangMayTinh. Không force push, không thay đổi quyền truy cập và không tạo repository mới.

## Lịch sử và thay đổi

Trước khi chuẩn bị: local main và origin/main cùng ở 5c73da0, ahead/behind 0/0. Giữ toàn bộ thay đổi thuộc đồ án đã có, không reset hay ghi đè dữ liệu người dùng. Có các sửa lỗi phục hồi, thống kê và quan sát mạng từ giai đoạn nghiệm thu; đợt hoàn thiện repository chỉ sửa README, chỉ mục tài liệu và quy tắc ignore.

## Kiểm tra bảo mật và nội dung

- Rà 127 file ứng viên, gồm file đã theo dõi từ trước, Word/PowerPoint XML và metadata ảnh.
- Không phát hiện mẫu private key, token GitHub/OpenAI hoặc AWS access key; không có tệp ứng viên trên 10 MiB. Không phát hiện đường dẫn C:/Users hoặc .codex; ảnh PNG không có metadata bổ sung.
- Không có keystore, khóa riêng, .env, audio gốc, JAR/class hay runtime data trong tập file ứng viên.
- .gitignore loại target, .build, .tls, dữ liệu demo/runtime, khóa/kho chứng thư, .env, log, audio và file tạm. Không xóa dữ liệu cá nhân.
- Ảnh minh chứng được xem trực quan: chỉ UI đồ án, địa chỉ loopback/LAN cục bộ và đường dẫn kho đồ án; không có credential. Các file Office có tác giả Nhóm 1 hoặc metadata bộ xuất, không có đường dẫn tài khoản Windows.
- Liên kết Markdown nội bộ và ảnh HTML không thiếu đích. 12 liên kết tài liệu ngoài trả HTTP 200; ba URL demo cục bộ được kiểm tra riêng khi node hoạt động.
- Rà theo mẫu không phải bảo đảm phát hiện mọi loại bí mật. Các giá trị trong fixture là dữ liệu kiểm thử, không phải credential triển khai.

## Kiểm chứng khả năng tái lập

| Phép kiểm tra | Kết quả |
|---|---|
| JDK | 21 |
| Maven clean package tại project | BUILD SUCCESS, 342 assertion / 7 bộ |
| Maven clean package tại bản sao chỉ có file ứng viên | BUILD SUCCESS, 342 assertion / 7 bộ |
| JAR từ bản sao | Khởi động được, UI HTTP 200 |
| API quản trị thiếu token | HTTP 403 |
| JavaScript trong UI bản sao | Không ghi nhận pageerror |
| NetBeans | Maven POM/nbactions cấu hình Main; Maven build đạt |
| VS Code | Hai launch configuration đúng Main, dùng đường dẫn tương đối |
| IDE tương tác mới trên máy khác | Chưa thử trực tiếp; không suy từ build thành đã thao tác IDE |

Kết quả demo 128 MiB, TLS và failover trước đó xem [kiểm tra sản phẩm](KET_QUA_KIEM_TRA_SAN_PHAM_VA_DEMO.md). Word chưa kiểm tra phân trang trực quan do thiếu Word/LibreOffice. LAN nhiều máy, Wireshark và máy chiếu còn cần xác minh.

## Toàn bộ file thay đổi trước commit

M là file sửa, ?? là file mới. Các thư mục dữ liệu bị ignore không có trong danh sách.

~~~text
 M .gitignore
 M README.md
 M build.ps1
 M docs/BAO_CAO_GIUA_KY.md
 M docs/BO_SUNG_MANG_PHAN_TAN.md
 M docs/DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md
 M docs/DO_LAN_VA_QUAN_LY_CHIA_SE.md
 M docs/KET_QUA_KIEM_THU.md
 M docs/KE_HOACH_NHOM.md
 M docs/KICH_BAN_DEMO.md
 M docs/MINH_CHUNG_THUC_NGHIEM.md
 M docs/PHIEU_KIEM_THU_LAN.md
 M docs/THIET_KE.md
 M docs/TOI_UU_VA_MINH_CHUNG.md
 M docs/TRIEN_KHAI_TIEP.md
 M docs/YEU_CAU_GIUA_KY.md
 M docs/slides/README.md
 M pom.xml
 M src/main/java/vn/doan/laptrinhmang/BandwidthLimiter.java
 M src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java
 M src/main/java/vn/doan/laptrinhmang/DownloadJob.java
 M src/main/java/vn/doan/laptrinhmang/LanNode.java
 M src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java
 M src/main/java/vn/doan/laptrinhmang/Wire.java
 M src/main/resources/web/index.html
 M src/test/java/vn/doan/laptrinhmang/NetworkExtensionTest.java
?? demo-control.ps1
?? docs/15_CAU_HOI_QUAN_TRONG_NHAT.md
?? docs/BAO_CAO_GIUA_KY_V3.docx
?? docs/CAU_HOI_PHAN_BIEN.md
?? docs/DANH_GIA_22_SLIDE_V3.md
?? docs/DANH_GIA_HIEN_TRANG.md
?? docs/DOI_CHIEU_GIAO_THUC_VA_CODE.md
?? docs/GIAI_THICH_SOURCE_CODE.md
?? docs/HUONG_DAN_DEMO_TUNG_BUOC.md
?? docs/HUONG_DAN_LAN_BA_MAY_WINDOWS.md
?? docs/HUONG_DAN_WIRESHARK.md
?? docs/KET_QUA_BENCHMARK_LOOPBACK_V3.json
?? docs/KET_QUA_BENCHMARK_NGHIEM_THU.json
?? docs/KET_QUA_KIEM_TRA_SAN_PHAM_VA_DEMO.md
?? docs/KIEM_TRA_GIT_TRUOC_PUSH.md
?? docs/KIEN_THUC_LAP_TRINH_MANG.md
?? docs/MINH_CHUNG_DEMO_SAN_PHAM.json
?? docs/MINH_CHUNG_E2E_NGHIEM_THU.json
?? docs/NGHIEM_THU_DO_AN_GIUA_KY.md
?? docs/README.md
?? docs/SO_DO_HE_THONG.md
?? docs/TONG_KET_HOAN_THIEN_GIUA_KY.md
?? docs/diagrams/01.svg
?? docs/diagrams/02.svg
?? docs/diagrams/03.svg
?? docs/diagrams/04.svg
?? docs/diagrams/05.svg
?? docs/diagrams/06.svg
?? docs/diagrams/07.svg
?? docs/diagrams/08.svg
?? docs/diagrams/09.svg
?? docs/diagrams/10.svg
?? docs/diagrams/11.svg
?? docs/diagrams/12.svg
?? docs/diagrams/13.svg
?? docs/diagrams/README.md
?? docs/images/demo/01-tong-quan-node-r-1366.png
?? docs/images/demo/01b-tong-quan-1920.png
?? docs/images/demo/02-dashboard-mang.png
?? docs/images/demo/03-cong-bo-tep-node-a.png
?? docs/images/demo/03a-tep-da-cong-bo.png
?? docs/images/demo/03b-cong-bo-tep-node-b.png
?? docs/images/demo/04-tim-node-udp.png
?? docs/images/demo/04a-ket-qua-udp.png
?? docs/images/demo/05-danh-sach-nguon.png
?? docs/images/demo/06-danh-sach-tep.png
?? docs/images/demo/07-dang-tai-hai-nguon.png
?? docs/images/demo/07b-dang-tai-1920.png
?? docs/images/demo/08-truc-quan-chunk.png
?? docs/images/demo/09-dong-gop-tung-nguon.png
?? docs/images/demo/10-nhat-ky-mang.png
?? docs/images/demo/11-mat-nguon-a-chuyen-b.png
?? docs/images/demo/12-mat-hai-nguon-waiting.png
?? docs/images/demo/13-nguon-b-hoat-dong-lai.png
?? docs/images/demo/14-restart-may-nhan-phuc-hoi.png
?? docs/images/demo/15-hoan-thanh-sha256.png
?? docs/images/demo/16-chia-se-lai-tu-r.png
?? docs/images/demo/16b-node-r-da-phuc-vu-lai.png
?? docs/images/demo/17-giao-dien-https.png
?? docs/images/demo/README.md
?? docs/images/ui-network-demo.png
?? docs/slides/BAO_CAO_GIUA_KY_V3.html
?? docs/slides/BAO_CAO_GIUA_KY_V3.pptx
?? docs/slides/KICH_BAN_THUYET_TRINH_V3.md
?? docs/slides/NOI_DUNG_SLIDE_V3.md
?? docs/slides/archive/V3_truoc_nghiem_thu/BAO_CAO_GIUA_KY_V3.html
?? docs/slides/archive/V3_truoc_nghiem_thu/BAO_CAO_GIUA_KY_V3.pptx
?? docs/slides/archive/V3_truoc_nghiem_thu/KICH_BAN_THUYET_TRINH_V3.md
?? docs/slides/archive/V3_truoc_nghiem_thu/NOI_DUNG_SLIDE_V3.md
?? docs/slides/archive/V3_truoc_nghiem_thu/README.md
?? src/test/java/vn/doan/laptrinhmang/AcceptanceRegressionTest.java
?? src/test/java/vn/doan/laptrinhmang/ObservabilityTest.java

~~~

Đây là biên bản trước commit. Trạng thái commit và remote sau phát hành xem lịch sử GitHub, không diễn giải snapshot trên là trạng thái sau push.
