> Cập nhật hiện hành 15/12/2026. Bộ mới đạt 282 assertion, dashboard mạng và slide V3 đã có. Các số kiểm tra trong nội dung dưới ghi theo giai đoạn lịch sử. Xem [tổng kết hiện hành](TONG_KET_HOAN_THIEN_GIUA_KY.md).

# Trạng thái triển khai ngày 13/12/2026

**Trạng thái mới nhất:** benchmark nhiều lượt và quản lý chia sẻ đã bổ sung; 262 assertion trong năm bộ kiểm thử. Xem [DO_LAN_VA_QUAN_LY_CHIA_SE.md](DO_LAN_VA_QUAN_LY_CHIA_SE.md). Nội dung bên dưới là các mốc triển khai trước đó.

**Mốc mới hơn:** ưu tiên khối hiếm, giới hạn băng thông và lịch sử thống kê đã triển khai; xuất minh chứng JSON/CSV và Maven Test đã có. Xem [TOI_UU_VA_MINH_CHUNG.md](TOI_UU_VA_MINH_CHUNG.md), tổng hiện tại 203 assertion. Phần dưới ghi lại mốc HTTPS/hủy phiên trước đó.

Đề tài: **Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.**

## Đã có và đã chạy kiểm thử

| Phần | Hiện trạng |
|---|---|
| Truyền đa nguồn | Khối 1 MiB, 4 yêu cầu song song/phiên, tối đa 4 phiên đang chạy |
| Kiểm tra dữ liệu | SHA-256 mỗi khối và toàn tệp; loại nguồn/khối sai |
| Phục hồi | Chuyển nguồn, WAITING khi mất nguồn, giữ khối, khôi phục qua lần khởi động |
| Phân tán | UDP IPv4 discovery, chia sẻ khối tải dở, tự chia sẻ tệp hoàn tất |
| HTTPS mới | HttpsServer, SSLContext riêng mỗi node, PKCS12, kiểm tra trust và hostname/IP |
| Xác thực peer mới | mTLS tùy chọn, từ chối chứng thư khách không được tin cậy |
| Hủy phiên mới | Hủy bất đồng bộ, ngừng chia sẻ, lưu CANCELLED qua lần khởi động |
| Xóa phiên mới | Chỉ xóa khi dừng hẳn; xóa metadata/khối tạm; giữ tệp hoàn tất |
| Công cụ | setup-tls.ps1 tạo khóa/chứng thư riêng; run.ps1 hỗ trợ HTTPS/mTLS |
| Tương thích | Build Maven của NetBeans bằng JDK 21 thành công; mã tương thích Java 21 |

Mặc định vẫn là HTTP. HTTPS cần cấu hình rõ ràng, không tự đổi dữ liệu hoặc nguồn đã lưu.

## Chạy thử

Chạy thông thường:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1
```

Mở http://localhost:8080. Chỉ chạy một node trên cùng cổng và cùng thư mục dữ liệu.

Tạo chứng thư demo một máy (hỏi mật khẩu ẩn, không ghi đè khóa cũ):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup-tls.ps1 -NodeName demo
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Port 8443 -Data data-https -TlsKeyStore .tls/demo/node.p12 -TlsTrustStore .tls/demo/trusted.p12
```

Lệnh chạy hỏi lại đúng mật khẩu đã dùng khi tạo chứng thư. Nếu đặt `LAN_TLS_PASSWORD` trong terminal, các script dùng biến đó. Không truyền mật khẩu qua đối số dòng lệnh. Khóa/chứng thư nằm trong `.tls/demo/`, đã được loại khỏi Git.

Mở https://localhost:8443. Chứng thư demo tự ký chưa được trình duyệt tin cậy tự động. Muốn mở UI qua HTTPS, kiểm tra fingerprint và chủ động nhập **chứng thư công khai** vào kho tin cậy của trình duyệt/tài khoản thử nghiệm. Không tắt kiểm tra chứng thư trong client Java. Script không thay đổi kho tin cậy Windows/trình duyệt.

Thêm `-MutualTls` cho run.ps1 nếu muốn server yêu cầu chứng thư khách. Khi đó trình duyệt cũng cần chứng thư khách: nhập khóa PKCS12 của **chính node/tài khoản của mình** vào kho chứng thư cá nhân và chọn khi trình duyệt hỏi. Có thể demo UI ở chế độ HTTPS một chiều trước, kiểm chứng mTLS bằng bộ kiểm thử.

Chứng thư demo có hiệu lực 365 ngày. Khi đổi IP cần tạo chứng thư mới có SAN đúng IP/DNS. Không dùng chung khóa riêng giữa các máy.

## HTTPS trên nhiều máy

1. Trên mỗi máy chạy setup-tls.ps1 với NodeName riêng và `-IpAddresses` là IPv4 LAN thật của máy đó; localhost/127.0.0.1 luôn được thêm để dùng UI.
2. Chỉ trao đổi `node.cer` (khóa công khai). Kiểm tra fingerprint qua kênh của nhóm trước khi tin cậy. Không gửi `node.p12` hoặc mật khẩu cho máy khác.
3. Nhập chứng thư công khai của từng peer vào truststore của node. Ví dụ trong terminal có LAN_TLS_PASSWORD của **node đang cấu hình**:

```powershell
& 'C:\Program Files\Java\jdk-21\bin\keytool.exe' -printcert -file peer-a.cer
& 'C:\Program Files\Java\jdk-21\bin\keytool.exe' -importcert -alias peer-a -file peer-a.cer -keystore .tls/demo/trusted.p12 -storetype PKCS12 -storepass:env LAN_TLS_PASSWORD
```

Lệnh import hỏi xác nhận fingerprint. Nếu chuẩn bị sẵn chứng thư peer, có thể truyền `-TrustCertificate` khi gọi setup-tls.ps1; chỉ dùng các chứng thư đã xác minh. Mỗi node dùng một mật khẩu chung cho keystore/truststore của chính nó.

4. Chạy các node với thư mục dữ liệu HTTPS riêng, hoặc sửa các nguồn HTTP đã lưu sang HTTPS trước khi chuyển chế độ. Node HTTPS từ chối danh sách nguồn có HTTP, kể cả danh sách khôi phục từ đĩa.
5. Trong UI lưu `https://IP_NGUON:8443`. UDP trả đúng scheme https; đây vẫn là khám phá không xác thực, kết nối TLS mới kiểm tra chứng thư. Cần cho phép TCP và UDP theo cổng đã chọn trên mạng Private khi cần.

Không có cơ chế hạ xuống HTTP tự động. Khi bật mTLS, truststore của server cũng quyết định các chứng thư khách được chấp nhận. Chưa có phân quyền riêng từng tệp/người dùng hay cấp phát/thu hồi chứng thư tự động.

## Hủy và xóa phiên

- **Tạm dừng:** giữ khối để Tiếp tục; vẫn có thể chia sẻ khối đã xác minh.
- **Hủy tải:** POST /api/cancel, form id, cần token quản trị. Chuyển CANCELLING rồi CANCELLED sau khi yêu cầu đang chạy kết thúc; không xóa khi worker còn chạy. Tệp đã hoàn tất không dùng hành động hủy.
- **Xóa phiên:** POST /api/remove, form id, cần token. Hãy chờ phiên dừng hẳn. Xóa thư mục phiên và các khối tạm; **không xóa tệp trong downloads/**, không xóa tệp nguồn. Tệp bị bỏ lịch sử sẽ không còn tự chia sẻ qua phiên này, trừ khi được công bố riêng.
- Phiên đã hủy không tiếp tục được; xóa phiên rồi chọn tải lại. Dữ liệu đã hoàn tất còn trên đĩa có thể được nhận diện lại khi tạo phiên mới cùng nội dung.
- Xóa từ chối ID không hợp lệ, thư mục liên kết hoặc mục lạ/nested; không xóa đệ quy đường dẫn do client gửi.

## Kiểm chứng và phần cần làm tiếp

Lệnh `powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Test` chạy ba chương trình kiểm thử: 35 + 55 + 47 = **137 assertion**. Các kiểm thử dùng HTTP/UDP/TLS thật trên cùng máy, gồm chứng thư không tin cậy, sai hostname, mTLS thiếu/sai chứng thư khách, truyền tệp HTTPS đúng hash, hủy lúc đang tải, khôi phục trạng thái hủy, từ chối xóa phiên đang chạy, giữ tệp hoàn tất khi xóa.

Đã chạy riêng 47 kiểm tra mới trên JDK 21 và xác nhận khởi động HTTPS qua JAR bằng chứng thư do setup-tls.ps1 tạo. JavaScript UI và các script PowerShell đạt kiểm tra cú pháp. Công cụ điều khiển trình duyệt không kết nối được native pipe trong lượt này; thao tác bấm nút trực tiếp vẫn cần kiểm tra khi demo.

Mốc HTTPS ban đầu dùng chương trình main ngoài Surefire. Sau đợt tối ưu, POM đã gắn đủ bốn main vào phase test: dùng `mvn test` hoặc build.ps1 -Test để chạy toàn bộ.

| Còn lại | Cách hoàn tất |
|---|---|
| Kiểm thử LAN thật | 2 nguồn + 1 máy nhận, ghi IP/JDK, hash, thao tác mất nguồn và khởi động lại; dùng PHIEU_KIEM_THU_LAN.md |
| Đo hiệu năng LAN | Cùng tệp, 1 nguồn/2 nguồn, nhiều lượt, giữ điều kiện mạng tương đương; không dùng số loopback làm kết quả LAN |
| Hồ sơ giữa kỳ | Chốt phân công, ngày báo cáo và timeline thật; bổ sung phần HTTPS/hủy phiên khi trình bày |
| Slide | PPTX/HTML V2 là phiên bản trước HTTPS; chưa cập nhật nội dung nhị phân. Có thể dùng báo cáo và tài liệu này để bổ sung phần mới |
| Tối ưu tùy chọn | Đã có độ hiếm, giới hạn download và lịch sử; hướng nâng cao còn lại: chọn nguồn theo tốc độ/độ trễ, giới hạn upload |

Các mục tối ưu không được tự suy thành yêu cầu bắt buộc của Excel. Chạy thử LAN và phân công thực tế cần nhóm thực hiện/xác nhận; không đánh dấu hoàn tất bằng dữ liệu giả.

## Tài liệu API TLS

Cấu hình server theo [JDK 21 HttpsConfigurator](https://docs.oracle.com/en/java/javase/21/docs/api/jdk.httpserver/com/sun/net/httpserver/HttpsConfigurator.html), yêu cầu chứng thư khách qua [SSLParameters.setNeedClientAuth](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/javax/net/ssl/SSLParameters.html#setNeedClientAuth(boolean)). Client giữ hostname verifier mặc định.
