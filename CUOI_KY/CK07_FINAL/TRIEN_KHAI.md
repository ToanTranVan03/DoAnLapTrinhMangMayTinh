# Hướng dẫn demo một, hai và ba laptop

LAN Transfer Pro – Nhóm 6 – HUTECH. Bản Portable CK07.3, Windows x64.

## Gửi bộ chạy cho thành viên

Gửi duy nhất ZIP sạch do bạn tái tạo theo [hướng dẫn](TAI_TAO.md) và checksum của chính ZIP đó. Không gửi nguyên thư mục đã chạy có data/khóa. Mỗi máy giải nén toàn bộ vào thư mục cá nhân, giữ cấu trúc bên trong. Không cần cài Java/Maven/NetBeans; không chạy ngay trong cửa sổ xem ZIP.

Nhấp đúp START.bat. Chọn A cho máy gửi hoặc R cho máy nhận. A/B/R đều có thể gửi và nhận, tên vai trò phục vụ demo. Launcher có trạng thái, xem IPv4, chọn card trước khi chạy, hướng dẫn offline, mở data và dừng node. Mục thoát chỉ đóng launcher; node vẫn có supervisor riêng. Kết thúc dùng STOP.bat.

## Địa chỉ và mạng

| Vai trò | Quản trị trên máy đó | Peer HTTPS/mTLS + UDP | Bootstrap ghép nối |
|---|---|---:|---:|
| A | http://localhost:8081 |18081|28081|
| B | http://localhost:8082 |18082|28082|
| R | http://localhost:8083 |18083|28083|

localhost là máy đang sử dụng trình duyệt. Chọn mục 5 để xem IPv4 Wi-Fi/Ethernet đúng mạng. Với máy khác, nhập nguồn theo `https://<IPv4-máy-nguồn>:18081` hoặc `:18082`. Không dùng IP LAN để mở cổng quản trị. Discovery và quyền chia sẻ là hai bước khác nhau.

Nếu có VPN/VMware/card ảo, chọn đúng card trước khi mở node hoặc giữ mặc định lắng nghe các card trên mạng riêng tin cậy. Lựa chọn không tự đổi IP Windows. Nếu đã chạy mà cần đổi bind, dừng đúng node rồi mở lại.

## Một laptop

1. START.bat, chọn mục 4. Đợi A/B/R sẵn sàng, trình duyệt mở sau khi backend chạy. Có ba JVM và ba kho data/identity riêng.
2. Trên A, vào Thiết bị trong LAN, tìm R và gửi Ghép nối. Đối chiếu mã 6 số trên hai tab, chấp nhận tại R trong thời hạn. Làm tương tự B–R.
3. Trên A và B, vào Chia sẻ tệp → Chọn tệp → kiểm tra tên/dung lượng → Công bố tệp. Cùng nội dung phải cho cùng SHA-256. Chọn tệp không tự công bố, không tạo bản sao nguồn.
4. Tại R, tìm/nhập hai nguồn HTTPS đã ghép nối, tìm tệp rồi tải hoặc đưa vào queue. Quan sát bản đồ khối, số khối từng nguồn, Dashboard/nhật ký.
5. Để dừng riêng nguồn A/B, dùng scripts/STOP_SOURCE_A.bat hoặc STOP_SOURCE_B.bat. scripts/STOP_RECEIVER_R.bat dừng riêng R. STOP.bat dừng mọi vai trò của bản giải nén này.

## Hai laptop

- Máy 1: giải nén ZIP sạch, START chọn A rồi B.
- Máy 2: giải nén cùng ZIP sạch, START chọn R.
- Cùng Wi-Fi/hotspot riêng. R nhập IPv4 máy 1, hai cổng 18081/18082, rồi ghép nối và tìm tệp như trên. Không nhập localhost của máy 1 vào máy 2.
- Có thể đơn giản chỉ A trên máy 1 và R trên máy 2. Đây là truyền một nguồn, không dùng làm minh chứng đa nguồn.

## Ba laptop

- Máy 1 chạy A, máy 2 chạy B, máy 3 chạy R, mỗi máy giải nén cùng ZIP sạch.
- R dùng IPv4 của hai máy nguồn khác nhau với cổng tương ứng. Ghép nối riêng A–R, B–R. Không chuyển data của máy cũ sang để “ghép nối sẵn”.
- Hai nguồn công bố cùng tệp kiểm thử được phép dùng. Tải ở R và xác nhận cả hai nguồn thực sự đóng góp; nếu tệp quá nhỏ có thể chưa quan sát được cả hai.

## Kịch bản mất nguồn và phục hồi

1. Dùng tệp mẫu riêng 128 MiB hoặc tệp được phép dùng, giữ đường dẫn gốc ổn định.
2. Tại R chọn giới hạn tốc độ vừa đủ quan sát, ví dụ 2 MiB/s, rồi tải đa nguồn.
3. Dừng A, xác nhận số khối từ B tiếp tục tăng. Dừng B, chờ trạng thái WAITING và ghi số khối giữ lại.
4. Dừng R bằng script đúng vai trò, khởi động lại R. Kiểm tra số khối phục hồi từ ổ đĩa. Không xóa checkpoint.
5. Khởi động lại B, xác nhận danh tính/quyền tin cậy còn giữ. Tại R chọn Tiếp tục khi giao diện yêu cầu.
6. Chờ COMPLETED, tổng khối đúng và SHA-256 đầu ra hợp lệ. Đối chiếu độc lập nguồn/đích. Số khối phục hồi là tập con đã có nguồn lịch sử, không cộng thêm vào tổng đóng góp nguồn.
7. Xem History, mở thư mục tệp, kiểm tra Queue và Replay đã ghi opt-in. Recording cần bật từ phiên đang chạy; không tự tạo lại sự kiện đã bỏ qua.

## Dữ liệu và dừng an toàn

- data/<vai trò>/downloads: tệp nhận. Launcher mở thư mục data để chọn kho vai trò; History có nút mở thư mục của tệp hoàn tất.
- data/<vai trò>/transfers: chunk/checkpoint/manifest. transfers.db: queue/history. session-replay.db: Recording/Replay.
- data/<vai trò>/device.properties: deviceId bền. security: khóa, chứng thư, trust và trạng thái ghép nối. InstanceId đổi mỗi tiến trình.
- logs: log backend/supervisor. Không gửi log chưa rà soát thông tin riêng.

STOP giữ data, lịch sử, trust và checkpoint. Nếu dừng chưa hoàn tất, đọc log, chờ và thử lại; không End task Java hoặc xóa data để khắc phục. Nâng cấp phải giữ data tại vị trí cũ và dừng node trước khi thay app/runtime. SQLite metadata chưa mã hóa ở tầng ứng dụng; bảo vệ máy và quyền truy cập thư mục.

## Firewall, UDP và chứng thư

Chỉ dùng mạng riêng tin cậy. Khi Windows hỏi Firewall, người dùng cân nhắc Private network; không tắt Firewall hoặc mở mọi cổng. Nếu cần quy tắc thủ công, giới hạn java.exe của bộ chạy, Private/LocalSubnet và TCP peer/bootstrap + UDP peer thực dùng. Thao tác tạo quy tắc có thể cần quản trị viên, ứng dụng thông thường không yêu cầu. Không mở cổng quản trị ra LAN.

Wi-Fi trường có thể cô lập thiết bị. Thử hotspot riêng hoặc mạng cho phép các máy liên lạc. Nhập IP thủ công giúp khi broadcast không qua được, không vượt qua firewall/client isolation. Với lỗi khóa/chứng thư, kiểm tra giờ/IP/danh tính trên cả hai máy, thu hồi rồi ghép nối lại nếu phù hợp; không bỏ TLS/xác minh.

Đường dẫn có dấu sử dụng junction ASCII riêng của người dùng cho runtime Windows. Dữ liệu vẫn nằm ở thư mục đã giải nén, không nhân bản runtime. Nếu hệ thống chặn junction, thử thư mục cá nhân tên không dấu và báo tình trạng, không đổi chính sách bảo mật Windows.

## Phạm vi

Đã thử từ ZIP bằng JVM độc lập trên một laptop, gồm đường dẫn có dấu/khoảng trắng và cổng mặc định. Chưa nghiệm thu LAN vật lý, NetBeans F6 GUI hoặc thao tác trực quan launcher/FileDialog do công cụ điều khiển Windows không kết nối được. Các mục này nằm trong [checklist CK07.4](CK07_4_CHECKLIST.md).
