# Kiểm thử và giới hạn CK07

Cập nhật 19/12/2026. Đây là tổng hợp công khai; raw receipt, Excel, ảnh riêng, lịch sử truyền và capture giữ ngoài Git. Các số dưới đây là kết quả theo từng loại, không cộng thành “tổng test” chung.

## CK07.1 đã có

Mốc trước CK07.3:646 assertions Java; 20/20 lượt chọn phiên UI sau sửa race; soak1.801,815 giây / 88 phiên hash đúng; 88 tổ hợp UI, 25 tình huống sự cố có TestID riêng; MP3 sóng sin vàMP4 được phép dùng đã truyền/hash/decode. Ma trận cục bộ171 bản ghi gồm167 PASS, 1 FAIL lịch sử, 2 BLOCKED, 1 INTERRUPTED. Không cộng thời gian lượt soak gián đoạn28 phút 58 giây vào lượt đạt. Không coi số dòng ma trận là số thí nghiệm độc lập.

UI theo dõi terminal events trước snapshot kế tiếp để không chọn nhầm phiên đã hoàn tất. Giữ auto-follow và thao tác người dùng ghim phiên, reset theo epoch. Regression mock và runner browser sử dụng JAR hiện hành, không cần ck071-ui-fix.jar riêng.

## CK07.2 đã có

105 lượt chính thức:7 điều kiện ×3 thuật toán ×5,3 warm-up riêng, xáo trộn seed20261218. File8 MiB, chunk1 MiB, 4 workers; B07 bốn file~2MiB. Nguồn Python HTTP điều khiển theo handler, receiver JVM mới từng lượt. B05/B06mô hình503, không phải mất điện/mất sóng thật. Throughput/goodput là byte ứng dụng/wall, không phải byte trên dây.

23 lượt tải JVM thật:20 ô1S/1R, 2S/1R, 3S/1R, 3S/2R, 5S/5R×queue1–4, mỗi ô n=1; 3 bổ sung5S/5R. Giới hạn1 MiB/s/R, -Xmx128m/JVM. Tất cảhash đúng. Jain đo tiến độ chuẩn hóa tại mẫu giữa, không phải fairness băng thông lâu dài. Heap là trước/sau, RSS lấy mẫu, không bảo đảm bắt mọi đỉnh.

Bảo mật tích hợp12 checks đạt và282 assertions chọn lọc. mTLS có đối chứng chấp nhận chứng thư tin cậy rồi từ chối thiếu cert, API/SSE/Replay/Origin/revoke kiểm chức năng. Không phải kiểm toán bảo mật toàn diện. Metadata SQLite chưa mã hóa ứng dụng, ACL offline chưa kiểm toán. Quét log exact-match bí mật test dài không chứng minh không có mọi loại bí mật.

Chi phí median tỷ lệ theo cặp:HTTP/mTLS+35,56%; Dashboard+24,81%; Animation−1,96% (n=5 cặp/nhóm). Recording+3,32% là n=20 cặp lịch sử CK06_FINAL, 32 MiB/activeMillis, khác wall time mới. Không gộp mẫu hoặc kết luận zero overhead/Adaptive luôn nhanh nhất.

Số bất lợi giữ nguyên:readerSSE 1 byte làm wall15,99 s so với8,09 s ở1024 byte, backendactive quanh7 s, n=1 trước/sau. Đây là tối ưu harness. Lượt đầu CPU/RSS đo Oracle launcher bị loại khỏi thống kê JVM chính thức, sau đó đo lại đủ105 lượt. Sự cố stat SHM và import của harness có log lịch sử riêng.

## CK07.3 đã có

Cleanbuild653 assertions (646cũ+7PortablePathTest). ZIP cuối có 29 checks tích hợp +18 runtime/entrypoint đạt; JRE phân phối chạy lại168 assertions chọn lọc. Tệp128 MiB/128khối, nguồn A6/B122, phục hồi 14 khối từ ổ đĩa, 0 khối chưa rõ nguồn, SHA-256 A/B/R khớp. Khối phục hồi là tập con lịch sử, không cộng 14 vào 128.

Ba bản giải nén sạch tại đường dẫn có dấu/khoảng trắng tạo ID/SPKI khác nhau. Thử thêm một bản chạy ba role ở 8081–8083, nhấp START tương đương gọi BAT qua cmd không nhân đôi, STOP chỉ dừng node được quản lý. Không khẳng định đã thao tác nhấp đúp Windows bằng GUI.

Lỗi mở thư mục qua root junction từng trả500:parent lexical được so với expected canonical. TransferApi.receivedFolder chuẩn hóa hai phía, giữ guard containment/regularfile/symlink. Hồi quy7 assertions vàAPI mở thư mục từ ZIP đạt. Không đổi các thuật toán/giao thức truyền.

## Kiểm tra lại khi lưu Git CK07-FINAL

Xuất 151 file source/build/harness từ Git index vào một sandbox; clean build653 assertionsđạt. Thực hiện regression chọn phiên mock, một lượt browser độc lập gồm hai phiên nhanh vàhash, ENOSPC10 assertions. Không chạy lại105benchmark/soak30phút/media.

Kiểm tra `--stage-only` từ source được chọn với runtime đầu vào tường minh, compilelauncher, giấyphép, manifest và môi trường runtime đạt; không tạoZIP mới. Đối chiếu102 class/web và3 class launcher với ZIP đang giữ khớp. Ban đầu 19 resource chỉ khác LF/CRLF vì raw export bỏ qua Git checkout filter; đã sửa export dùng filter, không sửa source sản phẩm để ép so khớp. Không coi hash bao góiJAR phụ thuộc timestamp là định danh logic.

## Chờ nghiệm thu

CK07.4:LAN 2–3 laptop, F6 GUI, Wireshark và quan sát launcher/FileDialog trực tiếp. Helper Windows không kết nối ở CK07.3 nên chọn/hủy hộp thoại bằng GUI vẫn BLOCKED. Chưa thử tài khoảnWindows có tên Unicode, AppLocker hoặc ACL offline. Mức sẵn sàng:đủ lưu mốc và tiếp tục nghiệm thu; chưa chốt CK08 hoặc sẵn sàng triển khai sản xuất.
