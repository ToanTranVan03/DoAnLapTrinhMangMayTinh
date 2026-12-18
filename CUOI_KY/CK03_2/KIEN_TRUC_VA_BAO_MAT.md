# CK03.2 — Kiến trúc ghép nối và bảo toàn giao thức

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày: 18/12/2026. Phạm vi: LAN Transfer Pro – Nhóm 6; nhánh feature/final-project.

## Hai chế độ độc lập

| Chế độ | Quản trị | Truyền tệp | Mục tiêu |
|---|---|---|---|
| Học tập | HTTP loopback | HTTP trong môi trường thử riêng | Quan sát TCP, HTTP, UDP bằng Wireshark |
| Bảo mật tự động | HTTP chỉ loopback, gateway có xác thực tới backend | HTTPS và mTLS; không hạ cấp HTTP | Ghép nối và chia sẻ giữa thiết bị tin cậy |

Cổng mặc định: giao diện A/B/R 8081/8082/8083, peer mTLS 18081/18082/18083, bootstrap J-PAKE 28081/28082/28083. UDP dùng số cổng peer. Giao diện luôn truy cập localhost trên chính máy chạy node; peer dùng IP LAN. Chế độ học tập Portable có START_HTTP_LAB.bat, loopback 19081, kho riêng.

## Thành phần

- AutoIdentity tạo UUID, khóa EC P-256 và chứng thư riêng bằng keytool kèm runtime. Không cài vào Windows. Đổi địa chỉ IP có thể cấp lại chứng thư cùng khóa; tin cậy gắn SHA-256 SubjectPublicKeyInfo, không chỉ IP/UUID/tên.
- PakeService/PakeWire dùng Bouncy Castle JPAKEParticipant, nhóm NIST_3072 và xác nhận khóa hai chiều. Kênh bootstrap chỉ mang chứng minh công khai và chứng thư; không phục vụ dữ liệu tệp hoặc gửi mã rõ.
- PairingGuard lưu hạn mức, chống phát lại và khóa tạm; TrustJournal lưu generation của quyền và hàng đợi thu hồi bền vững.
- PairingService kiểm quyền tại backend cho catalog, manifest, availability và chunk; Wire.Client kiểm pin nguồn trước khi đọc nội dung. Mỗi yêu cầu bảo mật kiểm tra quyền đối ứng; mất kết nối kiểm quyền thì từ chối, không bỏ xác thực để tiếp tục.
- LocalAdminGateway bind 127.0.0.1, kiểm Host/Origin và chuyển tiếp bằng HttpClient có chứng thư riêng. API ghép nối vẫn yêu cầu token quản trị. Bootstrap từ chối Origin trình duyệt.

```mermaid
sequenceDiagram
 participant A as Node khởi tạo
 participant B as Node nhận
 A->>B: Yêu cầu công khai và chứng thư
 B-->>A: Phiên và danh tính công khai
 Note over A,B: Người dùng đối chiếu mã 6 số trên hai máy
 B->>A: J-PAKE round 1/2/3, xác nhận khóa
 A-->>B: J-PAKE round 1/2/3, xác nhận khóa
 Note over A,B: Ràng buộc UUID phiên, hai danh tính, SPKI và lần thử
 A->>A: Lưu pin, truststore ứng dụng và grant
 B->>B: Lưu pin, truststore ứng dụng và grant
 A->>B: HTTPS/mTLS + kiểm quyền đối ứng
 B-->>A: Manifest, bitmap và chunk
```

## API quản trị

GET /api/pairing cung cấp trạng thái cục bộ; POST /api/pairing/request khởi tạo bằng endpoint; /decide nhận id, accept và code khi chấp nhận; /poll kiểm tra; /revoke nhận device; /policy nhận restricted. Trong chế độ tự động, restricted=false bị từ chối. /api/devices/verify xác minh lại endpoint thay vì xem lastSeen là quyền. Xem switch API trong [LanNode.java](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) để đối chiếu tham số đầy đủ.

## Hạn mức và thu hồi

Mã sống 120 giây. Ba lần sai khóa 60 giây; giới hạn 3 yêu cầu/phút theo đối tác và 12/phút toàn node; trạng thái lưu qua restart. Bộ nhớ chống phát lại có thời hạn 10 phút và giới hạn kích thước. Yêu cầu đã xử lý không tái dùng được; lần thử mới ràng buộc transcript mới. Thu hồi ghi PENDING trước khi xóa pin; đồng bộ lại khi đối tác online. Generation cũ không thể thu hồi ghép nối mới. Không ghi mã/khóa vào log hoặc minh chứng.

## Giới hạn cần biết

Chưa kiểm toán độc lập giao thức tích hợp. J-PAKE chuẩn không thay thế yêu cầu đối chiếu mã giữa hai người dùng. Người quản trị máy cục bộ được tin cậy; khóa PKCS12 và tệp mật khẩu có ACL riêng, không phân phối thư mục data/security. Yêu cầu chunk đang chạy có thể kết thúc trước khi thu hồi; yêu cầu kế tiếp bị kiểm lại. Kiểm quyền đối ứng tăng số request và từ chối khi chiều ngược không liên lạc được. Chưa xác minh CK03.2 trên nhiều laptop vật lý hoặc F6 bằng GUI trong phiên này.

Portable dùng Temurin 21, java.desktop và keytool. Runtime Windows thử nghiệm không khởi động ổn định từ đường dẫn Unicode trực tiếp; RUN.ps1 dùng junction ASCII riêng theo người dùng, kiểm chủ sở hữu và đích trước khi chạy. Không sao chép runtime, không mở quyền quản trị, không đổi Firewall/chính sách hệ thống. Dữ liệu vẫn ở thư mục Portable thực tế.

## Ràng buộc CK04–CK08

Giữ UDP Discovery; TCP/bắt tay ba bước; HTTP Request/Response; HTTPS/TLS 1.3/mTLS; SHA-256; Manifest/Availability Bitmap; Round-robin/Rarest-first; đa luồng; Checkpoint/Retry/Failover/Recovery; phân tích Wireshark. J-PAKE chỉ bổ sung ghép nối ban đầu. Mọi nâng cấp phải tiếp tục kiểm thử hai chế độ, ghi minh chứng thật và phân biệt loopback với LAN vật lý.

Tham khảo: [Bouncy Castle Java](https://www.bouncycastle.org/documentation/documentation-java/), [Temurin 21](https://adoptium.net/temurin/releases/?version=21&os=windows&arch=x64&package=jre).
