# CK11 VERIFY FINAL

Ngày: 23/12/2026. Mục tiêu: nghiệm thu Portable và xử lý lỗi khởi động khi đường dẫn chứa tiếng Việt.

- Lỗi xác nhận: SQLite JDBC không nạp DLL khi `TEMP`/`TMP` chứa ký tự ngoài ASCII. Cùng bản Portable chạy được khi thư mục tạm dùng đường dẫn ASCII.
- Sửa [RUN.ps1](../../tools/portable-final/RUN.ps1): sử dụng alias ASCII đã kiểm tra quyền và đích để trỏ đến thư mục tạm gốc; chỉ thay môi trường tiến trình, không đổi cấu hình Windows. Thêm [kiểm thử Unicode TEMP](../../tools/portable-final/tests/PortableUnicodeTempSmoke.ps1).
- Kiểm thử: Maven clean verify offline đạt 1.102 assertions và 17 ca đánh số; fault injection 10/10. Thử ZIP ứng viên giải nén với TEMP và đường dẫn tiếng Việt: EXE, A/B/R, DLL, truyền tệp, restart, failover, WAITING, Recovery, SHA-256, 12 Lab/67 bước, 20 chương Guided và Replay đạt trên loopback.
- ZIP cũ: soak 1.200,485 giây thực đo, 20 tệp hash đúng và 40/40 mẫu SSE. Live 20/20 lượt và kịch bản failover/recovery đạt. Kết quả soak thuộc ZIP cũ; không suy diễn nguyên nhân timeout lịch sử.
- Giới hạn: kiểm thử sâu một số chức năng con của 11 trang chưa hoàn tất; GUI Windows native, DPI, FileDialog, Explorer và LAN nhiều máy chưa nghiệm thu. Minh chứng chi tiết lưu cục bộ trong CUOI_KY/08_PORTABLE/VERIFY_FINAL; không đưa log, ZIP, runtime, dữ liệu thử hoặc khóa lên Git.
- Bước tiếp: kiểm tra ZIP phát hành từ commit, hoàn tất các ca UI còn lại và nghiệm thu trực tiếp trên Windows/LAN trước khi kết luận sẵn sàng hoàn toàn.

- Khắc phục race Replay sau restart: [legacy.js](../../src/main/resources/web/assets/legacy.js) chỉ làm mới token cùng origin và thử lại GET một lần khi token thực sự đổi; không tự lặp POST. [Kiểm thử token](../../scripts/test_admin_token_retry.js) 5/5, ba lần restart với token cũ và kiểm tra POST trái phép đạt. Maven clean verify offline đã chạy lại thành công.
- Hồi quy sau sửa: Live 20/20 lượt cùng failover/WAITING/Recovery; sáu thao tác UI bổ sung đạt, gồm tải đa nguồn qua giao diện, bật/tắt chia sẻ, xử lý đường dẫn thiếu và kiểm tra nhật ký. Không coi đây là bao phủ toàn bộ 11 trang.
- ZIP V2 chưa nghiệm thu toàn phần được build từ commit sửa Replay; SHA-256 `6e46edcbf1988ddcf505626128a087b86ea7d6732a0d172eeb0c6a7a5cd1de99`. Sau giải nén: EXE/A/B/R, DLL, truyền đa nguồn, failover/recovery, Replay và token cũ đạt trên loopback; kiểm tra thêm UDP, hàng đợi qua restart, lịch sử và hiệu năng qua UI. Các tình huống UI chưa kiểm tra và LAN vật lý vẫn để mở.
