# CK04 — Hàng đợi truyền tệp, SQLite và lịch sử

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Project duy nhất D:/DoAnLapTrinhMang; branch feature/final-project. Mục tiêu hoàn thiện queue/history, kế thừa CK03.2 và giao thức giữa kỳ.

## Đã triển khai

- SQLite JDBC 3.55.0.0, DB riêng mỗi root; schema migration 1→2→3, transaction, PreparedStatement, WAL/FULL, busy retry giới hạn và quick_check. Không lưu payload/khóa/mã/token, không xóa DB khi lỗi.
- TransferStore/TransferQueue/TransferApi tách khỏi LanNode. Hàng đợi bền vững, 1–4 tệp (mặc định 2), 1–4 tác vụ chunk/tệp, giới hạn tổng và từng phiên độc lập; ba mức ưu tiên, đưa đầu và aging.
- Chọn nhiều tệp, pause/resume/cancel riêng và hàng loạt, retry FAILED, bỏ mục hoàn tất. Nhấn nhiều lần không tạo job trùng; PAUSED/CANCELLED không tự tiếp tục. WAITING nhường slot.
- Restart đối chiếu chunk/output bằng SHA-256, giữ checkpoint/journal cũ và thứ tự; đầu ra thiếu không bị coi COMPLETED. Lưu actual startedAt, không suy timestamp cũ.
- Gộp cùng nội dung, tách cùng tên khác nội dung bằng tiền tố SHA. Lưu tên khác, bỏ qua, thay thế xác nhận; chặn traversal/đích ngoài downloads/tên Windows/symlink. Không tự ghi đè dữ liệu.
- History tìm Unicode, lọc ngày cập nhật/trạng thái/nguồn, sort/pagination/detail/CSV/JSON; mở đúng thư mục cục bộ có token/Origin/Sec-Fetch-Site. Ẩn history khác xóa file.
- Giao diện sáng/tối, queue/history riêng, giữ dashboard/demo/logo Nhóm 6. Không có số liệu/trạng thái giả.

## Kiểm chứng

Maven package cuối **526 assertions Java PASS** (477 cũ + 49 mới); ba tích hợp CK02 PASS; core **66**, UI bổ sung **9**, mTLS/runtime **8**, tương thích CK03.2 **51** ở các bước tích hợp. Phân biệt từng lượt/bản build tại [báo cáo kiểm thử](KET_QUA_KIEM_THU.md). CSV hash độc lập **64 tệp hoàn tất khớp**; một phiên CANCELLED có chủ đích. Core 97.359 giây, DB 393216 byte, integrity=ok.

Đã sửa race lịch sử sau clear bằng transaction snapshot cuối + bỏ queue. Đã lưu log các thất bại Maven/chọn cổng và khắc phục test helper, không tắt xác thực hoặc bỏ test.

## Bảo toàn và hồ sơ

Không commit/push; HEAD/main/tag giữ nguyên. Không sửa FINAL_V4, ZIP giữa kỳ hoặc Portable CK03.2. ZIP CK03.2 vẫn SHA-256 355732fd484eeb6a23e40af5c248094f8e8a26c812b8884066f67c14493bd1e6. Sao lưu phần source tối thiểu trước CK04 tại .build/ck04-source-before; không full backup/worktree.

Giữ UDP, TCP, HTTP học tập cô lập, HTTPS/TLS 1.3/mTLS, J-PAKE, SHA-256, manifest/bitmap, Round-robin/Rarest-first, đa luồng, Retry/Failover/Checkpoint/Recovery và Wireshark. Không downgrade bảo mật. Khóa/pin/quyền CK03.2 vẫn ngoài DB metadata.

[ERD/kiến trúc](KIEN_TRUC_SQLITE.md) · [Trạng thái/luồng/recovery](TRANG_THAI_VA_PHUC_HOI.md) · [API](API_CK04.md) · [Hướng dẫn NetBeans/demo](HUONG_DAN_DEMO_NETBEANS.md) · [Tệp thay đổi](DANH_SACH_THAY_DOI.md) · [Ảnh](evidence/Tong_hop.png) · [JSON](evidence/results.json) · [CSV hash](evidence/sha256-files.csv).

Đã dọn khoảng 6.89 GiB dữ liệu thử tích lũy; D còn khoảng **11.44 GiB**. Giữ JAR/dependency phát triển và minh chứng kỹ thuật; runtime giải nén/khóa thử/DB thử đã dọn. Không tạo ZIP/Portable/Word/PDF/PowerPoint mới.

## Hạn chế và sẵn sàng CK05

F6 GUI và LAN vật lý còn tạm hoãn, không coi CLI/loopback là đã nghiệm thu. Chưa thử mất điện vật lý/aging tải liên tục dài ngày hoặc quan sát Explorer trong headless. Snapshot log không là audit toàn bộ request, limiter phiên có burst chunk. Xem [giới hạn](GIOI_HAN_VA_VIDEO.md).

Nền tảng source và regression sẵn sàng để bắt đầu CK05 khi được yêu cầu; chưa triển khai CK05. Không đồng nghĩa sản phẩm đã nghiệm thu đa laptop. Cần tiếp tục bảo toàn giao thức, quyền và các mốc LAN/F6 trong kế hoạch V2.
