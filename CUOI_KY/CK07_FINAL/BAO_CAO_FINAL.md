# Kiểm toán và lưu mốc CK07

Ngày 19/12/2026. LAN Transfer Pro – Nhóm 6 – HUTECH. Nhánh feature/final-project, baseline CK06-FINAL cb356465. Main và tag giữa kỳ giữ nguyên.

## Kết quả kỹ thuật

Đã chọn nguồn sửa race UI, hồi quy ENOSPC/khôi phục, benchmark/bảo mật/chịu tải, launcher và công cụ Portable. Chuẩn hóa Maven/JDK theo môi trường, runtime archive đầu vào và receipt acceptance từ metadata ZIP; repository không cần ZIP CK03.2 hoặc công cụ IDE riêng. Không thay chức năng sản phẩm ngoài phạm vi lưu mốc.

Xuất đúng Git index vào một sandbox, clean build đạt653assertions. Regression mock chọn phiên, một lượt browser độc lập gồm hai phiên nhanh/hash và ENOSPC10assertions đạt. Kiểm tra stage-only dựng bộ chạy và kiểm môi trường runtime đạt, không tạo ZIP. Không chạy lại105benchmark/soak30phút/media.

Đối chiếu102class/web và3classlauncher khớp Portable CK07.3 hiện có. Phát hiện bộ xuất raw index bỏ checkout filter tạo19khác biệt chỉ LF/CRLF; đã dùng filter của Git Windows và đối chiếu lại, không sửa logic sản phẩm để ép hash. ZIP giữ nguyên SHA-256 `617d29469dcd251deffe3c41628124527844c51224dc9195682fab086bd220d5`. VERSION trong ZIP ghi baseline trước commit CK07; không đóng gói lại chỉ để đổi metadata Git.

## Phạm vi công khai và bảo toàn

[Danh sách file](PHAM_VI_COMMIT.md). Raw receipt/log, ảnh riêng, Excel/Office, runtime, ZIP, database, capture, khóa và dữ liệu người dùng ở máy, không công khai. Tài liệu CK07_FINAL là tổng hợp được rà, không sao nguyên danh sách backup/cá nhân vào Git.

Mỗi commit có phạm vi logic riêng trên feature/final-project; không merge/main/force push/tag/release. Hash commit chính xác xem lịch sử nhánh và báo cáo cuối trong chat. Xác nhận local/remote sau push lưu receipt riêng tại máy; không đưa credential hoặc toàn bộ git status riêng lên Git.

Sandbox xác minh đã dọn, JVM test không còn; ZIP/source sản phẩm giữ nguyên. D trước khoảng15,879GiB, sau khoảng15,879GiB (dao động vài MiB theo Maven/cache và ứng dụng khác). Không backup toàn project, không tạo ZIP/video hoặc sửa Word/PPT.

## Bước tiếp

CK07.1–CK07.2 hoàn tất trên một laptop, CK07.3 đã đóng gói. CK07.4 còn LAN vật lý, NetBeans F6 GUI, Wireshark và quan sát launcher/FileDialog. Đủ lưu mốc phát triển và chuyển nghiệm thu CK07.4; chưa đủ chốt nghiệm thu cuối kỳ để bỏ qua các mục đó. CK08 chưa triển khai.

[Tái tạo](TAI_TAO.md) · [Kiểm thử/giới hạn](KIEM_THU.md) · [Kiến trúc](KIEN_TRUC_CK07.md) · [Checklist](CK07_4_CHECKLIST.md).
