# Kiến trúc và giao thức danh bạ CK02

Mỗi kho dữ liệu có một `device.properties`. NodeIdentity giữ UUID thiết bị, ghi tên qua tệp tạm rồi đổi tên, tạo UUID phiên mới khi khởi động. Một cấu hình thiếu hoặc sai ID được cấp ID mới. Mất cấu hình có thể mất liên tục định danh. Hai kho có cùng ID có thể do sao chép. ID do peer tự khai và không cấp quyền.

PeerDiscovery tiếp nhận IPv4 UDP trên cổng dịch vụ. Một lượt dò v2 gửi song song hai định dạng để tương thích v1. Truy vấn ASCII là `LANFILE-DISCOVER/1 nonce` hoặc `LANFILE-DISCOVER/2 nonce`. Phản hồi v1 giữ nguyên. Phản hồi v2 theo thứ tự `LANFILE-NODE/2 nonce port instanceUUID scheme deviceUUID encodedName`, tên UTF-8 mã hóa Base64 URL-safe. Nonce là 32 chữ số hex. Trình nhận kiểm tra nonce, cổng thực phát gói, cổng đã hỏi, UUID, tên, scheme và giới hạn 512 byte. Endpoint dùng địa chỉ IPv4 nguồn của datagram. Khi nhận hai phiên bản cùng instance, ưu tiên v2. Node v1 chỉ có định danh theo phiên.

DeviceRegistry đồng bộ truy cập theo danh bạ, tối đa 256 bản ghi trong RAM. Clock cho phép thử ngưỡng chính xác. Phản hồi mới trong 20 giây là ONLINE, từ 20 đến dưới 30 giây là STALE, sau đó là EXPIRED. Thiết bị chưa từng phản hồi chưa có dòng trong bảng. Lần đầu và lần cuối là mili giây Unix. Cùng ID và phiên có thể cập nhật endpoint. Hai phiên xuất hiện gần nhau ở hai endpoint khác nhau được đánh dấu xung đột. Cùng endpoint với phiên mới được nhận diện là restart. UDP im lặng có thể do lọc broadcast. Hãy kiểm tra HTTP riêng.

| API | Thao tác |
|---|---|
| GET /api/device-info | Tên, UUID, phiên, phiên bản, IPv4 máy, cổng và scheme |
| GET /api/devices | Danh bạ và cờ dò định kỳ |
| POST /api/device-name | name, 1–48 ký tự Unicode sau khi bỏ khoảng trắng đầu cuối |
| POST /api/devices/refresh | ports, tối đa 32 cổng. Phạm vi giữ cho các lần dò tiếp theo |
| POST /api/devices/auto | enabled=true hoặc false. Mặc định tắt, chu kỳ 10 giây |

API đi qua chốt quản trị loopback, Host và token hiện có. Các thao tác ghi danh bạ yêu cầu Origin trùng trang quản trị. Giao diện đưa tên peer vào textContent. Tìm thiết bị độc lập với manifest, checkpoint và danh sách nguồn. Nút Thêm làm nguồn sử dụng API cấu hình nguồn hiện hành. Danh bạ và tùy chọn tự tìm được khởi tạo lại khi Receiver khởi động lại.
