# Chạy CK03 bằng NetBeans và trên hai hoặc ba laptop

## Chuẩn bị HTTPS/mTLS

Mỗi node dùng một bộ khóa riêng. Tại project gốc, chạy setup-tls.ps1 -NodeName ck03-A -IpAddresses <IP-LAN-của-máy-A>. Script hỏi mật khẩu, tạo .tls/ck03-A/node.p12, trusted.p12, node.cer. Làm tương tự cho B, R. Trao đổi duy nhất node.cer qua kênh tin cậy và so dấu vân tay trước khi nhập. Giữ mật khẩu và node.p12 trên đúng máy.

Sau khi nhận chứng thư đối tác, nhập từng chứng thư vào truststore của node bằng keytool. Dùng alias riêng cho A/B/R. Khi được hỏi, nhập mật khẩu truststore đã đặt.

```powershell
keytool -printcert -file node-doi-tac.cer
keytool -importcert -alias doi-tac-A -file node-doi-tac.cer -keystore .tls/ck03-R/trusted.p12
```

Thiết lập LAN_TLS_PASSWORD trong môi trường chạy node bằng mật khẩu của kho. Khi dùng NetBeans, khởi động NetBeans từ terminal có biến này để tiến trình Java con kế thừa. Dùng Read-Host -AsSecureString hoặc giao diện quản lý môi trường phù hợp để tránh lưu mật khẩu trong script và Git.

## NetBeans F6

Mở D:\DoAnLapTrinhMang. Chọn cấu hình RunSourceA, RunSourceB, RunReceiverR giữ đúng cổng 8081/8082/8083. Project Properties → Actions → Run Project, cấu hình exec.appArgs cho từng vai trò, thêm các tham số TLS vào lệnh đã có. Ví dụ cho R:

```text
--port 8083 --bind 0.0.0.0 --data data-netbeans-R --tls-keystore .tls/ck03-R/node.p12 --tls-truststore .tls/ck03-R/trusted.p12 --tls-client-auth true
```

Chọn JDK 21+, lưu rồi F6. Giữ ba phiên chạy riêng. Đây là hướng dẫn chuẩn bị, thao tác F6 trực tiếp trong IDE còn cần nhóm xác nhận. Các cấu hình HTTP cũ vẫn chạy được ở chế độ thông thường.

Trình duyệt mở https://localhost:8083 trên chính máy R. Trình duyệt phải tin cậy chứng thư máy chủ và cung cấp chứng thư client được truststore của node chấp nhận. Với mTLS, việc cấu hình chứng thư trình duyệt là điều kiện trước khi mở trang quản trị. Thực hiện bằng kho chứng thư người dùng Windows theo quy trình quản trị máy, giữ khóa riêng tại máy. Không chọn chứng thư không rõ nguồn.

## Hai laptop

Laptop 1 chạy A và B với hai kho dữ liệu, chứng thư, cổng riêng. Laptop 2 chạy R. Kết nối cùng LAN riêng, ghi IP mỗi máy, chứng thư SAN cần có IP LAN tương ứng. Mỗi người mở trang quản trị bằng localhost trên máy mình. Trong R → Thiết bị trong LAN, dò cổng 8081-8083 hoặc nhập địa chỉ HTTPS của A/B thủ công.

Bấm Gửi yêu cầu ghép nối ở R, nhập https://IP-Laptop1:8081. Tại A, mở danh bạ, đối chiếu mã và dấu vân tay với R rồi nhập mã và Chấp nhận. Tại R bấm Kiểm tra phản hồi. Làm tương tự với B. Bật Chỉ chia sẻ cho thiết bị tin cậy trên các nguồn sau khi đã duyệt R. Công bố cùng tệp ở A/B, R thêm nguồn, tìm tệp và tải.

Thử từ chối một yêu cầu, sai mã ba lần, chờ mã hết hạn trên 120 giây, thu hồi quyền ở A và xác minh yêu cầu dữ liệu mới bị từ chối. Dừng R giữa lượt tải thử riêng, chạy lại đúng kho, kiểm checkpoint rồi tiếp tục. Dùng Get-FileHash -Algorithm SHA256 ở nguồn và đầu ra để đối chiếu.

## Ba laptop

Máy 1 chạy A:8081, máy 2 chạy B:8082, máy 3 chạy R:8083. Mỗi máy có khóa/chứng thư và kho dữ liệu riêng. Cách ghép nối và xác minh giống mô hình hai laptop. Dùng IP LAN trong địa chỉ peer, localhost chỉ để mở trang quản trị trên máy sở tại.

Nếu không tìm thấy UDP, nhập HTTPS và cổng thủ công. Kiểm tra Wi-Fi có cô lập thiết bị không. Khi cần mở firewall, người quản trị tự cấp quyền tối thiểu trên mạng Private cho đúng cổng TCP/UDP và địa chỉ LAN đối tác. Chưa kiểm thử LAN vật lý CK03. Thử hotspot riêng khi Wi-Fi hiện tại cô lập thiết bị.

## Tái lập thực nghiệm tự động

Chạy .\build.ps1 -Test để chạy 411 phép giữa kỳ, 17 check Java CK02 và các check CK03. Script scripts/ck03_demo.py cần Python requests, cryptography, websockets, Pillow, Chrome và JDK. Script chạy ba JVM cổng riêng, mTLS với chứng thư tạm, truyền 12 MiB, recovery và chờ mã hết hạn thật. Mật khẩu thử và khóa chỉ nằm dưới target. Bộ CK02 còn có ba ca tích hợp trong scripts/ck02_demo.py.
