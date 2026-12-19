# Kiến trúc và API CK03

Ghép nối sử dụng HTTPS với chứng thư hai chiều đã được truststore xác minh. Người dùng cấp quyền ứng dụng bằng thao tác quản trị riêng. Mỗi node cần một khóa riêng và chứng thư có SAN đúng IP/DNS sử dụng. Một bộ chứng thư dùng chung cho nhiều máy sẽ làm mất khả năng phân biệt thiết bị bằng khóa.

```mermaid
flowchart LR
 UI[Web quản trị loopback] --> API[Token và Origin]
 API --> PAIR[PairingService]
 PAIR --> TLS[JSSE mTLS và hostname verification]
 PAIR --> PIN[TrustedDevices]
 PIN --> DISK[Public key pins và policy]
 PEER[Peer request] --> TLS
 TLS --> AUTH[Kiểm tra pin mỗi request]
 AUTH --> FILE[Catalog / manifest / availability / chunk]
```

## Máy trạng thái

PENDING chuyển sang ACCEPTED khi quản trị máy nhận nhập đúng mã, hoặc REJECTED khi từ chối/sai ba lần, hoặc EXPIRED sau 120 giây. REVOKED áp dụng khi quản trị thu hồi. Mỗi request có UUID, danh tính và instance hai bên, chứng thư của đối tác, mã ngẫu nhiên SecureRandom sáu chữ số và deadline. Trạng thái đang chờ nằm trong RAM, mất hiệu lực khi restart. Pin và policy lưu riêng trên đĩa bằng ghi thay thế an toàn. Mỗi tiến trình tối đa 64 yêu cầu gồm cả yêu cầu đã xử lý để hạn chế bộ nhớ và giữ tombstone chống phát lại.

```mermaid
sequenceDiagram
 actor UA as Người gửi
 participant A as Node A
 participant B as Node B
 actor UB as Người nhận
 UA->>A: Gửi yêu cầu từ trang cục bộ
 A->>B: POST request qua mTLS (nonce UUID, device, instance, name)
 B->>B: Xác minh chứng thư và tạo mã, deadline
 B-->>A: request, mã, ID và instance B qua TLS
 A-->>UA: Hiển thị mã và dấu vân tay B
 B-->>UB: Thông báo chờ, ID và dấu vân tay A
 UB->>B: Nhập mã đối chiếu, Chấp nhận
 B->>B: Kiểm tra hạn, số lần thử; lưu pin A
 UA->>A: Kiểm tra phản hồi
 A->>B: POST status qua mTLS cùng request và instance A
 B-->>A: ACCEPTED
 A->>A: Đối chiếu pin, ID và instance B; lưu pin B
```

## API quản trị

Tất cả API dưới /api tiếp tục yêu cầu loopback, Host hợp lệ, X-Lan-Token. POST ghép nối kiểm tra Origin bằng đúng scheme và Host trang.

| Đường dẫn | Phương thức và trường |
|---|---|
| /api/pairing | GET. enabled, restricted, trusted và requests |
| /api/pairing/request | POST endpoint=https://IP:port |
| /api/pairing/decide | POST id, accept=true/false, code khi chấp nhận |
| /api/pairing/poll | POST id. Cập nhật kết quả trên máy gửi |
| /api/pairing/revoke | POST device UUID. Thu hồi quyền tại node hiện tại |
| /api/pairing/policy | POST restricted=true/false |
| /api/devices/verify | POST endpoint. Kiểm tra HTTP(S) /peer/index trước khi thêm nguồn hết hạn |

/peer/pair/request và /peer/pair/status chỉ cho POST qua mTLS, tối đa 4096 byte. Đây là kênh giao thức peer, không nhận token quản trị. Nội dung dùng form UTF-8, không trả đường dẫn nội bộ. Phản hồi mã chỉ đi qua TLS đã xác minh và vào màn hình quản trị cục bộ. Mã pending không đi vào report/events.

Chế độ thông thường giữ đường tải cũ. Chế độ trusted-only yêu cầu mTLS và kiểm pin chứng thư client trên mọi /peer/ dữ liệu, bao gồm index, catalog, manifest, availability và chunk. Kết nối TLS đang tồn tại vẫn bị kiểm lại ở request tiếp theo sau thu hồi.

Cơ sở dùng JSSE, TrustManager, SecureRandom, SHA-256 khóa công khai và HttpsURLConnection giữ hostname verifier mặc định. [Tham khảo Oracle JSSE](https://docs.oracle.com/en/java/javase/21/security/java-secure-socket-extension-jsse-reference-guide.html).
