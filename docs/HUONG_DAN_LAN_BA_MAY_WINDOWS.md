# Thực nghiệm LAN trên ba máy Windows
Tài liệu chuẩn bị triển khai, chưa xác nhận đã chạy trên ba máy vật lý. A và B làm nguồn, R làm máy nhận. Cần cùng mạng có đường đi IP giữa các máy. Đặt tên máy/URL thật vào phiếu, không dùng địa chỉ loopback để kết luận LAN.

## Chuẩn bị mỗi máy
Cài JDK 21+ đầy đủ, kiểm tra java -version. Nếu sửa code thì thêm Git và NetBeans hoặc VS Code với Extension Pack for Java. Chỉ chạy JAR thì không bắt buộc IDE/Maven. Clone/copy cùng bản project gồm src, pom.xml, build.ps1, run.ps1, scripts và docs. Có thể chỉ copy target/lan-transfer.jar cùng scripts phù hợp nếu đã build. Mọi máy phải dùng cùng phiên bản để so sánh công bằng.
~~~powershell
java -version
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
Get-FileHash -Algorithm SHA256 -LiteralPath .\target\lan-transfer.jar
Get-NetIPAddress -AddressFamily IPv4 |
  Where-Object { $_.IPAddress -ne '127.0.0.1' -and $_.IPAddress -notlike '169.254.*' } |
  Select-Object InterfaceAlias,IPAddress,PrefixLength
~~~
So sánh hash JAR ba máy. Chọn IP của card đang nối LAN thực tế, không chọn VPN/adapter ảo nếu không dùng chúng. Ghi tên card và IP trong PHIEU_KIEM_THU_LAN.md. Cần đĩa đủ chỗ cho tệp nguồn, khối và bản ghép. Benchmark giữ receiver riêng mỗi lượt nên cần thêm dung lượng theo số lượt.

## Chạy từng máy
Tại thư mục project trên A, B và R chạy cùng lệnh sau. Vì IP khác nhau nên các máy có thể cùng dùng 8080.
~~~powershell
java -jar target/lan-transfer.jar --bind 0.0.0.0 --port 8080 --data data
~~~
Mở http://localhost:8080 trên chính từng máy. Dashboard phải ghi đúng HTTP/cổng. Nếu cùng máy chạy NetBeans và VS Code thì dùng cổng/data riêng như cấu hình 8084.
Ghi rõ máy A giữ file nào, B giữ file nào và R đang dùng data ở đâu. Không dùng chung data giữa hai tiến trình. Nếu cổng bận, dừng đúng tiến trình node cũ hoặc chọn cổng khác rồi cập nhật URL.

## Kiểm tra từ R tới A và B
Trong PowerShell ở R lấy URL thực bằng Read-Host.
~~~powershell
$sourceA = Read-Host 'URL A, ví dụ http://IP-thuc-cua-A:8080'
$sourceB = Read-Host 'URL B, ví dụ http://IP-thuc-cua-B:8080'
$uriA = [Uri]$sourceA
$uriB = [Uri]$sourceB
Test-NetConnection -ComputerName $uriA.Host -Port $uriA.Port
Test-NetConnection -ComputerName $uriB.Host -Port $uriB.Port
Invoke-RestMethod ($sourceA + '/peer/catalog')
Invoke-RestMethod ($sourceB + '/peer/catalog')
~~~
Ping có thể bị chặn trong khi TCP vẫn được phép, vì vậy dùng Test-NetConnection và endpoint peer. UI/API quản trị qua IP máy khác trả 403 là hành vi đúng. Không tắt firewall hoặc bỏ xác minh chứng thư. Nếu mạng quản lý chặn cổng, ghi nhận và nhờ người phụ trách mạng áp dụng cấu hình được phép hoặc dùng mạng demo phù hợp.

## Chia sẻ cùng tệp tại A và B
Copy cùng nội dung tệp vào hai máy và chạy Get-FileHash SHA256 ở mỗi máy, hai hash phải trùng. Chọn đường dẫn thật trên UI từng máy, bấm Công bố tệp. Mỗi máy ghi đường dẫn nội bộ riêng, không nhập đường dẫn của A vào UI B.
Tại R thử Tìm node UDP 8080 rồi Lưu nguồn. Nếu không tìm được, nhập hai URL thật mỗi dòng một URL, Lưu nguồn và Tìm tệp. Xác nhận một ID có hai nguồn.

## Demo và phục hồi
1. R đặt cap 512–2048 KiB/s tùy dung lượng tệp để đủ thời gian thao tác, lưu trước khi Tải.
2. Quan sát byte/khối từ A và B, không kết luận đa nguồn chỉ từ số URL cấu hình.
3. Ctrl+C tại console A khi còn khối thiếu. Ghi giờ, chờ timeout và xem B tiếp tục.
4. Ctrl+C tại B trước khi hoàn tất. R phải giữ khối và vào WAITING sau lượt không tiến triển.
5. Mở lại B cùng cổng/data/đường dẫn tệp. R đang chạy sẽ thử lại.
6. Tạm dừng R rồi mở lại cùng data, reload trình duyệt lấy token mới. Xem PAUSED và các khối khôi phục, bấm Tiếp tục.
7. So hash tệp gốc và output R thật. Chỉ kết luận thành công khi hash toàn tệp khớp.
8. Dùng R làm nguồn cho một lượt khác để kiểm chia sẻ lại. Nếu đã dọn chunk thì R đọc từ tệp cuối.
Tách các lượt khi tệp xong quá sớm. Đừng sửa chunk hoặc xóa data đang chạy. Thống kê tích lũy đọc checkpoint, trạng thái nguồn sau restart là UNKNOWN đến khi có yêu cầu mới.

## Benchmark tại R
Giữ A và B ổn định, cùng tệp. Đo riêng với cap ghi rõ, không thao tác dừng nguồn trong phép đo chuẩn A/B/A+B.
~~~powershell
$fileId = Read-Host 'ID SHA-256 của tệp đã công bố tại cả A và B'
powershell -ExecutionPolicy Bypass -File .\benchmark-lan.ps1 -SourceA $sourceA -SourceB $sourceB -FileId $fileId -Runs 3 -Cases a,b,ab -OutputDirectory benchmark-results
powershell -ExecutionPolicy Bypass -File .\collect-evidence.ps1 -Url http://localhost:8080 -OutputDirectory evidence -Label lan-midterm -VerifyFiles
~~~
Benchmark tạo receiver khác với UI 8080 và data riêng mỗi trial. Kết quả nằm trong thư mục run được in, không lấy tiến độ UI của node 8080 làm tiến độ benchmark. JSON/CSV có size/time/throughput/hash và nguồn đóng góp. Median chỉ so các lượt hợp lệ, không giả định A+B nhanh hơn.
Demo rớt nguồn là lượt riêng, xuất snapshot trước/sau, ghi thời điểm dừng/mở để tính phục hồi. Công cụ hiện chưa tự tắt máy nguồn LAN.

## HTTPS và mTLS trên LAN
Đọc TRIEN_KHAI_TIEP.md, tạo store riêng từng node với SAN có IP thật. Trao đổi node.cer, nhập truststore cho đúng peer. Chạy run.ps1 với -TlsKeyStore/-TlsTrustStore và -MutualTls nếu cần. Tất cả URL nguồn của node TLS phải là HTTPS. Không copy private key của A cho cả nhóm, không dùng -k để biến kiểm tra lỗi thành thành công. Lượt TLS và lượt HTTP phải ghi riêng.

## Lưu kết quả và xử lý sự cố
| Lỗi | Kiểm tra |
|---|---|
| Address already in use | Cổng của tiến trình cũ, không nhấn chạy thêm nhiều lần |
| Không có node UDP | Cùng subnet/card, isolation/VLAN, thử URL |
| TCP không kết nối | IP/cổng/bind/routing và quy định mạng |
| API 403 từ máy khác | Dùng UI localhost tại máy cần điều khiển |
| Tệp không xuất hiện | Công bố thật, sharingEnabled, ID giống nhau |
| WAITING kéo dài | Nguồn có đủ khối thiếu và URL đúng, xem log |
| TLS handshake lỗi | SAN, truststore, mật khẩu và chứng thư client khi mTLS |
| Thiếu đĩa | Dung lượng chunk/bản ghép và tất cả trial đã lưu |
| Thống kê legacy-partial/checkpoint-gap | Không suy đoán phần lịch sử thiếu, chunk vẫn kiểm hash |
Lưu ảnh, JSON/CSV, PCAP nếu có, tên card, IP/cổng, hash JAR/tệp, cáp/Wi-Fi và thao tác gây lỗi. Dữ liệu trong evidence/ và benchmark-results/ bị ignore để nhóm tự chọn bằng chứng phù hợp đưa vào báo cáo.
