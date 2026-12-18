# CK04 — API quản trị

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Toàn bộ endpoint bên dưới chỉ qua giao diện cục bộ, Host hợp lệ và X-Lan-Token. POST yêu cầu Origin khớp scheme/Host. Trong secure mode, truy cập loopback gateway HTTP; gateway chuyển tới backend mTLS đã kiểm chứng thư. Không thêm endpoint quản trị cho peer LAN.

POST dùng application/x-www-form-urlencoded. id là SHA-256 chữ thường 64 ký tự. Không lưu token vào tài liệu/minh chứng.

| Phương thức và đường dẫn | Tham số / kết quả |
|---|---|
| GET /api/queue | items, total, active, pending, completed, bytesPerSecond, remainingBytes, maxConcurrent, databaseError |
| POST /api/queue/add | id; tùy chọn priority=0/1/2, workers=1..4, limitKiB=0..1048576; name chỉ là tên; conflict=skip/rename/replace, confirm=true khi thay thế |
| POST /api/queue/action | id, action=pause/resume/retry/cancel/configure/top/clear; configure nhận priority, workers, limitKiB, position |
| POST /api/queue/bulk | action=pause/resume/clear; resume chỉ các mục PAUSED/RECOVERY, không phục hồi CANCELLED |
| POST /api/queue/settings | maxConcurrent=1..4, mặc định 2 |
| GET /api/history | name, state, device, from, to, sort, order, page, limit |
| GET /api/history/detail | id; trả sources, events và receiver khi có dữ liệu |
| GET /api/history/export | Các bộ lọc như history; format=csv/json |
| POST /api/history/delete | id; chỉ ẩn bản ghi, không xóa tệp/chunk |
| POST /api/history/redownload | id; kiểm lại đầu ra; còn hợp lệ thì giữ, thiếu thì tiếp tục sau kiểm checkpoint/quyền |
| POST /api/history/open | id hoàn tất, thêm Sec-Fetch-Site: same-origin; chỉ mở thư mục downloads của node, không nhận đường dẫn/lệnh tùy ý |
| GET /api/database | integrity, schemaVersion, sqliteVersion từ JDBC và databaseBytes |

Phân trang page>=1, limit=1..100. sort allowlist name/size/createdAt/startedAt/updatedAt; order=asc hoặc mặc định desc. from/to là epoch millisecond, lọc updated_at; giao diện chuyển ngày địa phương tới đầu/cuối ngày. device lọc endpoint nguồn; không gán endpoint thành một danh tính mật mã đã xác minh. Tìm tên hỗ trợ Unicode NFC và không phân biệt hoa/thường bằng hàm SQLite do Java đăng ký.

Item hàng đợi giữ các trường tiến độ DownloadJob cùng state, priority, position, enqueuedAt, intent, workers, limitKiB, etaSeconds (-1 khi chưa đủ dữ liệu). Trường running có thể còn true ngắn hạn khi chờ worker dừng; số slot tính worker thực, không dựa riêng nhãn UI.

Legacy /api/download, /pause, /resume, /cancel và /status vẫn được tích hợp. /api/download cũ có ý nghĩa tiếp tục phiên hiện hữu; /api/queue/add mới idempotent và không tự tiếp tục mục chủ động tạm dừng/hủy. Đã hoàn tất thì không hủy; chỉ bỏ khỏi hàng đợi. /api/remove cũ dọn checkpoint theo danh sách cho phép và giữ đầu ra; khác /history/delete chỉ ẩn lịch sử.

Lỗi: 400 đầu vào/xung đột/cấu hình; 403 token/Origin/quản trị không hợp lệ; 500 I/O hoặc SQLite chưa sẵn sàng. DB busy có retry giới hạn; UI hiển thị databaseError và không khởi chạy tệp mới khi không lưu được. Worker đang chạy vẫn giữ checkpoint, dữ liệu DB được đối chiếu đĩa sau phục hồi.

CSV UTF-8 BOM, quote trường và chống công thức bắt đầu bằng =,+,-,@. JSON/CSV chỉ tải qua token quản trị, không tạo file xuất thừa trên máy chủ. Mở thư mục trên môi trường headless có thể báo không hỗ trợ; không thực thi file đã nhận. Xuất lịch sử giới hạn 100.000 dòng/lượt, nên lọc khoảng ngày khi lớn.
