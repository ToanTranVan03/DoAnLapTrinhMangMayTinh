# Thực hành LAN với hai hoặc ba laptop

**Trạng thái** · Đã thử ba JVM trên một laptop. Hai mô hình dưới đây chờ kiểm tra trên thiết bị thật. Dùng mạng thực hành tin cậy, chỉ chia sẻ mẫu công khai. HTTP truyền nội dung rõ. Các IP dưới đây là ví dụ cùng mạng /24. Thay bằng IPv4 thực tế, không đổi cấu hình mạng để khớp ví dụ.

## 1. Chia vai

| Mô hình | Laptop và IP ví dụ | Chạy | TCP và UDP | Kho riêng |
|---|---|---|---|---|
| Hai máy | Máy 1 · 192.168.1.11 | A và B ở hai cửa sổ | 8081, 8082 | data-lan-A, data-lan-B |
| Hai máy | Máy 2 · 192.168.1.12 | R | 8083 | data-lan-R |
| Ba máy | Máy 1 · 192.168.1.11 | A | 8081 | data-lan-A |
| Ba máy | Máy 2 · 192.168.1.12 | B | 8082 | data-lan-B |
| Ba máy | Máy 3 · 192.168.1.13 | R | 8083 | data-lan-R |

Hai máy cho phép dừng riêng JVM A. Tắt laptop 1 sẽ làm mất cả hai nguồn. Ba máy cho phép ngắt độc lập từng máy.

## 2. Chuẩn bị trước khi chạy

1. Trên từng máy mở PowerShell trong thư mục dự án. Chép cùng JAR mới vào target trong một thư mục thực hành riêng, giữ nguyên bản cũ nếu có. Dùng cùng đường dẫn làm việc cho mọi lần mở lại trên máy đó.
2. Chạy các lệnh sau. Ghi IPv4 của Ethernet hoặc Wi-Fi đang sử dụng, kiểm tra Java từ 21 và cùng hash JAR. Cổng của vai được giao phải trống.

~~~powershell
ipconfig
java -version
Get-FileHash .\target\lan-transfer.jar
Get-NetTCPConnection -State Listen -LocalPort 8081,8082,8083 -ErrorAction SilentlyContinue
Get-NetUDPEndpoint -LocalPort 8081,8082,8083 -ErrorAction SilentlyContinue
~~~

3. Trên máy A tạo thư mục `data-lan-A\shared` trong File Explorer. Trên máy B tạo `data-lan-B\shared`. Nếu kho đã dùng, chọn tên mới và đổi cả đối số --data. Sao chép **cùng một** sample-128MiB.bin từ data-netbeans-A\shared vào hai thư mục qua USB. Không tạo hai mẫu ngẫu nhiên riêng. Với bản sao dự án trống, có thể tạo mẫu một lần bằng [script chuẩn bị](../prepare-netbeans-demo.ps1).
4. Mở PowerShell lần lượt tại từng thư mục shared, chạy `Get-FileHash .\sample-128MiB.bin`. Đối chiếu 64 ký tự rồi quay lại gốc. R dùng kho chưa có phiên này. Khi phục hồi phải dùng lại đúng kho R.

## 3. Chạy A, B, sau đó R

Tại thư mục chứa target, mỗi cửa sổ chỉ gõ lệnh của một vai. Với hai máy, chạy hai dòng đầu tại máy 1 trong hai cửa sổ khác nhau. Với ba máy, mỗi máy một dòng theo bảng. Địa chỉ 0.0.0.0 cho phép lắng nghe trên các card IPv4, chỉ dùng trong mạng thực hành được phép.

~~~powershell
java -jar target/lan-transfer.jar --bind 0.0.0.0 --port 8081 --data data-lan-A
java -jar target/lan-transfer.jar --bind 0.0.0.0 --port 8082 --data data-lan-B
java -jar target/lan-transfer.jar --bind 0.0.0.0 --port 8083 --data data-lan-R
~~~

Mở trình duyệt ngay trên máy chạy từng vai tại http://127.0.0.1:8081, http://127.0.0.1:8082 hoặc http://127.0.0.1:8083. Kiểm tra Data và tệp trong danh sách chia sẻ. Nếu cần chọn **Công bố tệp** với đường dẫn tuyệt đối trên chính máy nguồn. Không dùng 0.0.0.0 hoặc localhost làm URL nguồn ở máy khác.

## 4. Kiểm tra từ R

Trong PowerShell thứ hai trên R, chọn IP theo bảng. Với hai máy đặt cả hai biến bằng IP máy 1. Ví dụ dưới đây cho ba máy.

~~~powershell
$ipA = '192.168.1.11'
$ipB = '192.168.1.12'
Test-NetConnection -ComputerName $ipA -Port 8081
Test-NetConnection -ComputerName $ipB -Port 8082
Invoke-RestMethod "http://${ipA}:8081/peer/catalog"
Invoke-RestMethod "http://${ipB}:8082/peer/catalog"
~~~

Cần TcpTestSucceeded=True và cùng id tệp trong hai danh mục. Đây là kiểm tra TCP/HTTP. Để kiểm tra UDP, vào Web R → Tự tìm node LAN → nhập `8081-8082` → **Tìm node**. Ghi thông báo và IP trả về. Nếu UDP bị chặn, ghi nhận riêng và nhập hai URL vào ô Địa chỉ nguồn, mỗi dòng một URL.

| Mô hình | Dòng 1 | Dòng 2 |
|---|---|---|
| Hai máy | http://192.168.1.11:8081 | http://192.168.1.11:8082 |
| Ba máy | http://192.168.1.11:8081 | http://192.168.1.12:8082 |

Bấm **Lưu nguồn → Tìm tệp**. Làm theo [bước 5–15](HUONG_DAN_DEMO_1_LAPTOP.md#web). Dùng Ctrl+C tại cửa sổ đúng vai để dừng, mũi tên lên rồi Enter để mở lại. Chờ R ở Chờ nguồn trước khi bật B. Sau khi mở lại R, F5 → Tiếp tục. Trên R chạy `Get-FileHash .\data-lan-R\downloads\*-sample-128MiB.bin` và đối chiếu tệp đúng phiên với hash A và B.

## 5. Ghi kết quả

Ghi vào [phiếu kiểm thử](PHIEU_KIEM_THU_LAN.md) số máy, địa chỉ thực, cổng, UDP có phát hiện hay nhập tay, hash, số khối mỗi nguồn trước và sau restart. Nếu TCP thất bại, kiểm tra --bind, IP, mạng khách cách ly và cổng đang nghe. Nếu TCP đạt còn UDP thiếu, kiểm tra cùng miền quảng bá. Không tắt Firewall hay Defender. Nhờ quản trị mạng kiểm tra chính sách hoặc chuyển sang demo một máy. Kết thúc bằng Ctrl+C trong từng cửa sổ ứng dụng.
