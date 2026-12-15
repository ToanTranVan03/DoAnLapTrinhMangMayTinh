# Prompt 32 Tổng kiểm thử trên một máy Windows

Ngày 15/12/2026. Mục tiêu là kiểm chứng khả năng truyền đa nguồn, phục hồi, toàn vẹn và giao thức trước buổi báo cáo ngày 17/12. Tiếp nối [F6](PROMPT_31_NETBEANS_F6_V9.md) và [bản sửa thống kê](PROMPT_27_KHAC_PHUC_RESTART.md).

## Triển khai và kết quả

- Đọc [trạng thái](../../PROJECT_STATUS.md), [hồ sơ](../../CHATGPT_REVIEW.md), luồng tải và [benchmark hiện có](../../benchmark-lan.ps1). Benchmark nhận hai nguồn nên thêm [trình điều khiển nhiều JVM](../../multi-node.py) và [lệnh PowerShell](../../multi-node.ps1). Dùng lại API, build.ps1 và bản sao setup-tls.ps1. Không sửa Java, NetBeans, Word V7 hay slide V9.
- Kiểm tra tài nguyên và cổng. Không có node 8081–8083 đang lắng nghe. Giữ nguyên JVM của VS Code. Không cài phần mềm, đổi mạng, Firewall hoặc Defender. Mỗi kho và log tách riêng. Giới hạn 128 MiB heap mỗi JVM. Dữ liệu phiên thử được loại bỏ sau khi lấy CSV.
- [Báo cáo](../BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) và bản DOCX/PDF cùng tên tại máy, 6 trang đã xem lại qua bản kết xuất. [Ma trận](../MA_TRAN_NHIEU_NODE.csv) có 8 cấu hình. T08 đạt 5 nguồn × 5 nhận, 25 kết nối TCP quan sát đồng thời, 40 MiB trong 1,6627 giây. [Kết quả](../KET_QUA_KIEM_THU_NHIEU_NODE.csv) gồm 43 tệp của 25 ca và một tệp HTTPS. SHA-256 đúng 44/44. Đạt 25, lỗi 0, bỏ qua 0 trong T01–T25.
- [Phục hồi](../PHUC_HOI_NHIEU_NODE.csv) ghi bảy lần mở lại không làm hỏng dữ liệu và hai lần trên bản sao bị can thiệp. T19 không tái hiện thiếu thống kê. T20/T21 có 9 lượt đóng góp cho 8 khối hiện có vì tải lại đúng một khối. Không thay đổi bộ đếm hay suy đoán nguồn.
- [Thứ tự yêu cầu](../SO_SANH_THUAT_TOAN.csv) và [thống kê](../THONG_KE_THUAT_TOAN.csv) lưu 18 lượt chính cùng 6 lượt thăm dò trong bảng chi tiết. Ba lượt thăm dò trượt điều kiện dừng đúng 2 khối. Đã thay cả nhóm so sánh dừng nguồn bằng 6 lượt cùng mốc 4. Không xóa số liệu bất lợi. SHA-256 đúng 24/24.
- [Giao thức](../GIAO_THUC_NHIEU_NODE.csv) và [khung gói](../KHUNG_GOI_NHIEU_NODE.csv) lấy từ cổng thử. UDP unicast kiểm tra nonce và mã phiên. Không có mật khẩu kho cũ trong môi trường nên dùng hai danh tính tạm. TLS 1.3 được đo ở phiên thăm dò, HTTPS giữa các JVM xác minh SHA-256 độc lập. Đã dọn capture và khóa thử.
- Cập nhật [tài liệu kiểm thử](../KET_QUA_KIEM_THU.md), hai tài liệu quản lý ở gốc, 5 hình trong docs/images/nhieu-node, [hướng dẫn](../HUONG_DAN_DEMO_NHIEU_NODE.md) và [đánh giá](../DANH_GIA_SAN_SANG_BAO_CAO.md).

## Sự cố trong quá trình đo

Lượt đầu qua trình chuyển tiếp Java để lại hai JVM con giữ log. Đối chiếu PID cha, đường dẫn JAR và thư mục thử trước khi dừng đúng hai tiến trình này. Chuyển sang java.exe của JDK và đo lại ma trận. Lượt hồi quy đầu bị PowerShell ngắt lúc bộ thử đọc thống kê cố ý làm hỏng. Chạy lại từ đầu thu mã thoát 0 và đủ 35 + 55 + 47 + 66 + 59 + 20 + 70 = 352 phép. Hai lượt hồi quy cộng dồn tạo khoảng 552 MiB trong target cô lập, vượt mục tiêu tạm 500 MiB. Đã dọn dữ liệu phát sinh.

JAR ở gốc ban đầu thiếu. So hash từng tệp src với bản đã xây dựng riêng trước khi bổ sung JAR vào target. SHA-256 JAR C0B51F2B25E53D01758E982826BE13E2FDB817EC94584CDFBD6EE32D930E6A3B. Đã chạy quick bằng chính script bàn giao, 3 JVM, A/B = 4/4, 1,503 giây, đúng hash. Không còn JVM thử sau khi kết thúc.

## Giới hạn và bước tiếp

Đây là CLI qua loopback. Không thử GUI lần nữa. WSL2 đang dừng, không truy vấn được Hyper-V và không có máy thứ hai. Phần mạng ảo tùy chọn bỏ qua ngoài 25 ca. Chưa đo CPU, RAM theo từng phiên hoặc thông lượng LAN. Cần kiểm tra máy chiếu, bấm giờ và thử LAN khi có điều kiện. Không có sửa lỗi Java nên kiểm thử hồi quy riêng cho thay đổi Java không áp dụng.
