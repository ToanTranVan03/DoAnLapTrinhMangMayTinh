# Bối cảnh dự án LAN Transfer Pro – Nhóm 6

Tài liệu giúp người mới hoặc ChatGPT ở tài khoản khác hiểu nhanh dự án. Cập nhật 26/12/2026; kết quả chỉ áp dụng trong phạm vi được ghi.

## Dự án và mã nguồn

LAN Transfer Pro là đồ án Lập trình mạng máy tính của Nhóm 6 – HUTECH, trưởng nhóm Trần Văn Toàn. Mục tiêu là truyền tệp đa nguồn trên LAN và phục hồi khi nguồn hoặc máy nhận mất kết nối.

Repository: https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh. Nhánh hiện hành là **main**. Tag `midterm-group6-v1` lưu mốc giữa kỳ; `feature/final-project` từng được sử dụng và đã hợp nhất.

Đọc theo thứ tự: [README](../README.md), [PROJECT_STATUS](../PROJECT_STATUS.md), [kiến trúc hiện tại](../CUOI_KY/02_KIEN_TRUC/KIEN_TRUC_HIEN_TAI.md), [tiến độ CK11](progress/PROMPT_CK11_VERIFY_FINAL.md), rồi đối chiếu source và kiểm thử. Nhật ký cũ là lịch sử, không tự coi là trạng thái hiện tại.

## Chức năng và công nghệ

Ứng dụng Java với Maven, giao diện Web quản trị cục bộ và Launcher Windows. Nội dung chính: UDP Discovery; HTTP học tập; HTTPS/TLS/mTLS và ghép nối thiết bị; manifest và availability; chia khối, truyền đa nguồn, đa luồng; round-robin, rarest-first và adaptive; retry, failover, checkpoint, recovery và SHA-256. Có SQLite cho hàng đợi, lịch sử và ghi/phát lại phiên; dashboard, Live Network, Protocol Lab và Guided Demo.

Phân biệt mô phỏng kiến thức với sự kiện thực tế, loopback một máy với LAN nhiều máy, kiểm thử dòng lệnh với NetBeans GUI. Không suy diễn trạng thái chưa có bằng chứng.

## Thay đổi mới trên main

- `46c2297`: ngừng quảng bá tệp chia sẻ đã mất hoặc thay đổi thuộc tính; giao diện báo không khả dụng.
- `c7ab576`: làm mới trang chia sẻ khi tệp thay đổi ngoài ứng dụng.
- `c1522cf`: xử lý mTLS khi chứng thư tự ký được cấp lại với cùng subject và khóa công khai đã tin cậy; bổ sung kiểm thử. Đây không phải kết luận đã kiểm toán bảo mật toàn diện.

Kiểm tra thuộc tính tệp là phép phát hiện nhanh, không chứng minh mọi thay đổi giữ nguyên thuộc tính. Hệ thống vẫn đối chiếu hash từng khối khi phục vụ dữ liệu.

## Kết quả và việc còn lại

Ngày 26/12/2026, Maven `verify` offline với JDK 21 và output riêng đạt BUILD SUCCESS; DeploymentTest 68 assertions, AutoIdentityRenewalTest 7 assertions. Surefire hiển thị 0 không phải tổng số kiểm thử: các lớp kiểm thử chạy qua exec plugin.

CK11-VERIFY-FINAL **chưa nghiệm thu hoàn toàn**. Một lượt soak của ZIP ứng viên UI trước sửa mTLS dừng sau 1.040,824 giây khi ổ C xuống dưới 2 GiB; không cộng dồn và không đánh dấu đạt 20 phút. Một bản ứng viên cũ khác từng đạt trên 1.200 giây nhưng không thay thế kiểm thử bản mới nhất. Timeout Live lịch sử chưa xác định đầy đủ nguyên nhân.

Cần clean build và kiểm thử Portable chứa bản sửa mTLS; kiểm tra UI, Live, Replay, ba thuật toán, failover, WAITING, recovery và SHA-256; chạy soak liên tục tối thiểu 20 phút trên đúng ZIP mới; cập nhật ma trận 160 ca và hồ sơ. Chỉ đánh dấu PASS khi có bằng chứng. NetBeans F6 GUI và LAN vật lý cần đối chiếu minh chứng hoặc nghiệm thu trực tiếp.

## Dữ liệu chỉ có trên máy

Báo cáo Office/PDF, video, ghi âm, Portable ZIP, runtime, dữ liệu thử, cơ sở dữ liệu, khóa và chứng thư riêng không đầy đủ trong repository. Một số tài liệu lịch sử và thay đổi cục bộ khác chưa được đưa lên GitHub. Nếu cần phân tích chúng, người dùng phải cung cấp riêng tệp cụ thể.

Không công khai dữ liệu cá nhân, khóa, mật khẩu, token, backup hay thay đổi ngoài phạm vi. Giữ tối thiểu 2 GiB trống mỗi ổ khi thực nghiệm; đo lại dung lượng trước khi chạy.
