# LAN Transfer Pro – Nhóm 6 – HUTECH

Hệ thống truyền tệp phân tán đa nguồn trong LAN, có khả năng phục hồi khi mất kết nối. Nhánh phát triển: **feature/final-project**; giữ bản giữa kỳ trên main/tag. CK01–CK06 đã triển khai; CK07 chờ nghiệm thu thực tế, CK08 mới sản xuất video báo cáo.

![Hoàn tất và kiểm tra SHA-256 trên môi trường thử](docs/images/ck06/completed.png)

## Chức năng

- UDP Discovery, định danh bền/device directory; phát hiện khác cấp quyền.
- J-PAKE Bouncy Castle, HTTPS/TLS/mTLS, danh tính riêng và thu hồi tin cậy; quản trị cục bộ.
- Truyền chunk đa nguồn/đa luồng; manifest/availability, Round-robin/Rarest-first/Adaptive, SHA-256, retry/failover/checkpoint/recovery.
- SQLite queue/history, Dashboard/SSE có token, Network Animation lấy dữ liệu thực.
- 12 Protocol Lab, Recording opt-in, SQLite Replay chỉ đọc, Guided Demo20chương và Presentation Mode.

Live, kiến thức mô phỏng và Replay có nhãn riêng; chunk ứng dụng khác packet TCP. Giữ HTTP học tập cô lập và truyền bảo mật, không tự hạ HTTPS. Benchmark CK05 trước đây là HTTP loopback với nguồn Python/Java receiver, không đại diện LAN/mTLS và không chứng minh Adaptive luôn nhanh nhất.

## Build và chạy

Cần **JDK21+**, Maven. NetBeans mở trực tiếp Maven project; frontend offline, không npm/CDN.

~~~powershell
mvn clean package
java -jar target/lan-transfer.jar --bind 127.0.0.1 --port 8081 --data data-A
~~~

ChạyB:8082/data-B vàR:8083/data-R ở terminal khác. Mở localhost theo cổng. NetBeans chọn **RunSourceA**, **RunSourceB**, **RunReceiverR** rồi F6; cấu hình có sẵn trong pom.xml/nbactions.xml. [Hướng dẫn đầy đủ](CUOI_KY/CK06_FINAL/HUONG_DAN_NETBEANS.md). Chưa tuyên bố đã xác nhận F6 GUI hoặc LAN vật lý cho mốc này.

Clone chứa source/resources/config/dependency Maven; không chứa private key, runtime database, tệp chia sẻ hoặc bản dựng cần thiết từ .build. Đặt JAVA_HOME tới JDK; Maven tải dependency lần đầu. Bộ chạy kèm Java không được đóng gói tại mốc này.

## CK06-FINAL

Tái sử dụng một connection SQLite của worker, vẫn commit từng frame với synchronous FULL, rollback khi lỗi và giữ gap sau restart. [Kiến trúc và kiểm toán](CUOI_KY/CK06_FINAL/KIEN_TRUC_CK06.md) · [Kiểm thử](CUOI_KY/CK06_FINAL/KIEM_THU.md) · [Recording ON/OFF](CUOI_KY/CK06_FINAL/HIEU_NANG_RECORDING.md) · [Giới hạn/CK07](CUOI_KY/CK06_FINAL/GIOI_HAN_VA_CK07.md).

Benchmark20cặp +3cặp warm-up cho mỗi phiên bản, cùng tệp32MiB; đo active time riêng scheduler wait. Mọi đầu ra hash đúng và0event mất. Flush cải thiện, nhưng chưa chứng minh zero overhead hoặc CPU giảm; xem toàn bộ median/p95/biến thiên và dữ liệu nhỏ công khai trong báo cáo. Đây là HTTP loopback, không LAN vật lý.

![Guided Demo trên laptop1366x768](docs/images/ck06/presentation.png)

## Tái tạo kiểm thử

Maven chạy custom main assertions (không lấy Surefire0 làm tổng). Python3.13/Node20+/Chrome dùng cho harness mở rộng:

~~~powershell
python -m pip install -r scripts/requirements-ck06.txt
python scripts/ck06_final_regression.py
python scripts/ck06_final_benchmark.py --tag local --pairs 20
~~~

Harness dùng cổng/data root riêng, chỉ dừng tiến trình do nó quản lý. Runner FINAL không quay/xuất video, không tạo giọng hoặc kịch bản video. Hồ sơ media/evidence cũ giữ cục bộ; tài liệu công khai tại CK06_FINAL là bản tổng hợp kỹ thuật. [Trạng thái](PROJECT_STATUS.md) · [Báo cáo tổng hợp](CUOI_KY/CK06_FINAL/BAO_CAO_FINAL.md).
