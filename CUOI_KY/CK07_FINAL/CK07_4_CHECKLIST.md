# Checklist nghiệm thu CK07.4

Chuẩn bị bởi CK07.3, chưa thực hiện CK07.4. Mọi ô dưới đây đang **NOT RUN**, trừ khi thành viên ghi minh chứng thực tế sau này. Không chuyển kết quả loopback thành LAN vật lý.

| ID | Việc cần xác nhận trên thiết bị thật | Kết quả | Minh chứng cần lưu |
|---|---|---|---|
| N01 | ZIP sạch, SHA-256 đúng, giải nén đầy đủ | NOT RUN | Hash và phiên bản |
| N02 | Máy Windows x64 khác, tài khoản thường, không Java/Maven/IDE; chạy offline | NOT RUN | Cấu hình máy và ảnh mở ứng dụng |
| N03 | START.bat mở launcher rõ tiếng Việt, không cắt nút trên laptop | NOT RUN | Ảnh launcher, độ phân giải |
| N04 | Nhấp START nhiều lần, không mở trùng launcher/backend | NOT RUN | Cửa sổ và PID thực |
| N05 | Chọn đúng IPv4/card Wi-Fi/Ethernet, phân biệt VPN/card ảo | NOT RUN | Ảnh danh sách card đã lược thông tin riêng |
| N06 | A/B/R mỗi máy có ID/khóa riêng; restart giữ deviceId/đổi instanceId | NOT RUN | Thông tin công khai, không chụp khóa/mã |
| N07 | Ghép nối hai máy, đối chiếu mã, chấp nhận/từ chối/hết hạn | NOT RUN | Ảnh trạng thái, không lưu mã còn hiệu lực |
| N08 | Thu hồi tin cậy, mất kết nối rồi quay lại vẫn từ chối đúng | NOT RUN | Log trạng thái đã làm sạch |
| N09 | FileDialog thực: chọn/hủy/chọn lại, tên tiếng Việt và khoảng trắng | NOT RUN | Ảnh hộp thoại và tệp thử |
| N10 | Chọn không tự công bố, công bố MP4/PDF/PNG/ZIP được phép dùng | NOT RUN | Tên/kích thước/hash tệp thử |
| N11 | Hai laptop: A+B trên máy 1, R trên máy 2 | NOT RUN | Thiết bị, cổng và sơ đồ thật |
| N12 | Ba laptop: A/B/R tách ba máy | NOT RUN | Sơ đồ, vai trò/cổng thật |
| N13 | Hai nguồn cùng đóng góp cho tệp 128MiB | NOT RUN | Số khối/tỷ lệ nguồn thực |
| N14 | Dừng A: B tiếp tục; dừng B: WAITING | NOT RUN | Ảnh và mốc thời gian |
| N15 | Restart R: recovery đúng khối, không tải lại khối hợp lệ | NOT RUN | Checkpoint/hash khối và API |
| N16 | B trở lại, resume, COMPLETED, SHA-256 A/B/R khớp | NOT RUN | Hash độc lập và thống kê nguồn |
| N17 | STOP.bat giữ downloads/history/trust/checkpoint | NOT RUN | Trước/sau restart |
| N18 | History mở đúng thư mục, Explorer hiển thị tệp hoàn tất | NOT RUN | Ảnh thao tác thực |
| N19 | Queue, SQLite, Recording opt-in, Replay và sự kiện Live thật | NOT RUN | Ảnh API/UI nhất quán |
| N20 | Light/Dark, Guided20, ProtocolLab12, fullscreen trình diễn | NOT RUN | 1366×768 và1920×1080 |
| N21 | Firewall quyền tối thiểu, không công khai quản trị local | NOT RUN | Cấu hình được người dùng duyệt |
| N22 | NetBeans F6 GUI từ project chính: RunSourceA/B/ReceiverR | NOT RUN | IDE/JDK, ảnh kết quả F6 |

| N23 | Wireshark trên LAN thật: UDP/TCP/HTTP học tập và TLS/mTLS, không xuất khóa hay capture riêng lên Git | NOT RUN | Capture lưu riêng, ảnh đã làm sạch khi được phép |

Không có ô yêu cầu quay video hoặc tạo giọng đọc ở CK07.4. Video thuộc CK08. Cần ghi ngày, máy thật, vai trò, phiên bản, lỗi và giới hạn, không chỉ điền PASS.
