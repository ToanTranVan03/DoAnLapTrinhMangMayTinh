# CK04 — Hàng đợi, SQLite và lịch sử

Ngày 18/12/2026. Mục tiêu triển khai queue/history thực, giữ bảo mật và giao thức giữa kỳ trên project duy nhất, feature/final-project.

Đã tách TransferStore/TransferQueue/TransferApi; JDBC/migration v1–v3, queue có ưu tiên/aging/cap 1–4, checkpoint SHA-256, file conflict an toàn và UI history/CSV/JSON. [Tệp thay đổi](../../CUOI_KY/CK04/DANH_SACH_THAY_DOI.md), [kiến trúc](../../CUOI_KY/CK04/KIEN_TRUC_SQLITE.md).

Maven cuối 526 assertions PASS, ba tích hợp CK02; core66/UI9/mTLS8; 51 tương thích trong quá trình tích hợp. CSV64 tệp hoàn tất hash độc lập khớp, một mục hủy chủ đích. Không cộng các đơn vị thành tổng giả. [Kiểm thử, thất bại và số liệu](../../CUOI_KY/CK04/KET_QUA_KIEM_THU.md).

Đã phát hiện/sửa race clear trước tick snapshot: final history + DELETE queue cùng transaction. Giữ log Maven chọn cổng TCP/UDP lỗi, sửa test helper và chạy lại, không bỏ test. Sửa script stale token/chọn nhầm phiên crash; kiểm lại thực tế. Hạn chế snapshot log/limiter và timestamp cũ được ghi rõ.

Đã dọn 6.89 GiB fixture tích lũy/runtime/khóa thử; D khoảng 11.44 GiB trống. Không full backup/worktree/ZIP/Portable/Office mới, không thay phiên giữa kỳ. Không commit/push; thay đổi cục bộ trước CK04 giữ nguyên.

CLI/browser/loopback đã kiểm; F6 GUI và LAN vật lý chưa xác minh, đang tạm hoãn. Phần cần tự kiểm tra xem [hướng dẫn](../../CUOI_KY/CK04/HUONG_DAN_DEMO_NETBEANS.md). Không áp dụng: gửi bài, phát hành, CK05. Bước tiếp có thể CK05 sau yêu cầu mới, tiếp tục giữ hai chế độ/giao thức kế thừa.
