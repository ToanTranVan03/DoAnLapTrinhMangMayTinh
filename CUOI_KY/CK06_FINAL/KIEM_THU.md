# Kết quả kiểm thử CK06-FINAL
Ngày 18/12/2026. Clean Maven package thành công, **646 assertions Java** (636 cũ + 10 kiểm thử connection/rollback). Surefire không tự nhận các test main; số assertions được tính từ các chương trình kiểm thử cấu hình trong Maven.

| Bộ kiểm tra | Kết quả |
|---|---:|
| CK06.4 Live/Replay, 128 MiB, restart | 50 |
| Dashboard CK06.1 | 35 |
| Network/Protocol Lab CK06.2 | 58 |
| Guided chức năng và chuyển động trong ứng dụng | 36 |
| Animation unit / Protocol unit | 52 / 31 |
| SSE lifecycle / Fault / Tab lifecycle | 9 / 10 / 6 |
| Secure mTLS và Recording API | 20 |
| Restart bổ sung | 3 lượt |

Không cộng các nhóm trên thành số test độc lập vì phạm vi có giao nhau. Một lần chạy CK06.2 đầu tiên timeout trong bài tải nhanh 4 MiB khi chờ UI; chưa đủ dữ liệu xác định nguyên nhân. Chạy lại nguyên assertions đạt 58, toàn bộ phần còn lại đạt. Runner đã thêm thu thập trạng thái khi timeout; giữ log lần thất bại tại máy. Không che giấu lần chạy bất lợi.

Thực nghiệm HTTP loopback dùng A/B/R là ba JVM tham gia; hai JVM C/D khởi động nhưng không tham gia tải. Dừng A, sau đó B, quan sát WAITING; restart R, giữ checkpoint, khởi động B và tiếp tục: 128/128 khối, SHA-256 độc lập khớp. Replay giữ đúng hai danh tính nguồn logic, phân biệt instanceId sau restart; tổng thống kê khớp backend. Ảnh hoàn tất thực tế: [xem ảnh](../../docs/images/ck06/completed.png).

JAR dùng cho các bộ chức năng và benchmark tối ưu: `a11e1db1d8f43077f7eb8726fb037f9ed93ad364e834071ae9d780c230ea9dac`. Kiểm thử 1366×768 và 1920×1080, sáng/tối, fullscreen, hướng Request/Response, TCP chỉ ba thông điệp, ESTABLISHED là trạng thái. Không có nghiệm thu LAN vật lý hoặc NetBeans F6 GUI trong đợt này.

Không quay/xuất video, không giọng đọc/kịch bản video. Chỉ kiểm thử chuyển động trong ứng dụng và ảnh cần thiết. Video cũ giữ nguyên. Quy định tiếp tục áp dụng CK07; CK08 mới sản xuất video. Nhật ký, runtime SQLite và JSON thô nằm trong evidence local, không công khai.

Tái tạo: `mvn clean package`, cài dependency trong `scripts/requirements-ck06.txt`, rồi `python scripts/ck06_final_regression.py`. Cần JDK21+, Node20+, Chrome và Python; xem [hướng dẫn](HUONG_DAN_NETBEANS.md). Benchmark riêng theo [báo cáo hiệu năng](HIEU_NANG_RECORDING.md).
