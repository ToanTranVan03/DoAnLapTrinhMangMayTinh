# CK03.2 — Ghép nối bảo mật và Portable

Ngày 18/12/2026. Mục tiêu: hoàn thiện ghép nối, thu hồi, tự tạo danh tính và bộ chạy Windows; giữ hai chế độ HTTP học tập và HTTPS/mTLS.

Đã triển khai J-PAKE Bouncy Castle, quota/lock/replay bền vững, thu hồi hai chiều/offline, kiểm pin/quyền backend và UI. Thay đổi Java, web, Maven/build, launcher và kiểm thử được liệt kê trong [báo cáo chi tiết](../../CUOI_KY/CK03_2/BAO_CAO_CK03_2.md).

Kiểm thử: 477 assertions Java PASS; 3 tích hợp CK02 PASS; 51 kiểm tra Portable PASS trên nhiều JVM loopback. Tệp 128 MiB hoàn tất128/128, phục hồi20, nguồn6/122, SHA-256 độc lập khớp. Capture thật có UDP/HTTP/TCP/TLS1.3. [JSON và ảnh](../../CUOI_KY/CK03_2/evidence/results.json), [kiến trúc](../../CUOI_KY/CK03_2/KIEN_TRUC_VA_BAO_MAT.md).

Vấn đề: runtime Unicode và Origin bị HttpURLConnection loại bỏ đã khắc phục bằng alias ACL riêng và HttpClient. Lỗi fixture/profile/chọn ảnh của kịch bản được sửa rồi chạy lại toàn bộ. Dọn 1.53 GiB dữ liệu thử; chỉ giữ một ZIP phát hành. Không commit/push, không đổi main/tài liệu giữa kỳ. Không áp dụng: gửi bài, benchmark lớn, CK04.

Chưa xác minh LAN vật lý/F6 GUI/kiểm toán bảo mật độc lập. Cần người dùng thử hai/ba laptop và NetBeans; xem [hướng dẫn](../../CUOI_KY/CK03_2/HUONG_DAN_SU_DUNG.md). Bước tiếp chưa triển khai CK04. Mọi CK04–CK08 phải bảo toàn giao thức giữa kỳ và minh chứng thật theo kế hoạch tám tuần.
