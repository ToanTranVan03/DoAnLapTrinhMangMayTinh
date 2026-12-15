# Kịch bản demo giữa kỳ
## Chuẩn bị chung
Build mới trước khi demo. Mỗi node dùng cổng và thư mục riêng. Chọn tệp 64 MiB và giới hạn R khoảng 1024 KiB/s để có thời gian thao tác. Tốc độ và thời gian thực tế tùy môi trường.
~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo.ps1 -SizeMiB 64 -FirstPort 8081
~~~
Script khởi động A 8081, B 8082, R 8083 và cung cấp phím A/B/R bật tắt node, Q kết thúc. Các tiến trình do script quản lý nằm riêng. Mở http://localhost:8083 trên máy này, hoặc dùng UI tại localhost từng máy khi triển khai vật lý. Tìm thư mục session được script in ra để lấy hash. Cùng máy là demo loopback.

## Bản ngắn khoảng 3 đến 5 phút
1. Tại R đặt giới hạn 1024 KiB/s, lưu. Giới thiệu HTTP/TLS từ dashboard, nguồn và 1 MiB là khối ứng dụng.
2. Lưu URL A/B, Tìm tệp, xác nhận cùng ID, Tải tệp. Quan sát hai nguồn có khối/byte hợp lệ. Mở ChunkPlanner và fetchObserved.
3. Bấm A trong console demo để dừng A khi còn khối thiếu. Quan sát lỗi và B tiếp tục, không hứa phản ứng tức thì vì timeout.
4. Chờ hoàn tất và đối chiếu SHA-256. Chỉ kết luận tải đa nguồn nếu thống kê có cả A/B.
5. Mở sơ đồ HTTP/UDP và giải thích TCP không giữ checkpoint của ứng dụng.
Nếu tải quá nhanh dùng lượt mới/session mới, giảm giới hạn, không sửa dữ liệu phiên đang chạy.

## Bản đầy đủ khoảng 10 đến 15 phút
| Bước | Thao tác | Kết quả và kiến thức | Code mở | Khi gặp lỗi |
|---|---|---|---|---|
| 1 | Build và chạy demo | A/B/R cổng riêng | Main | Cổng bận chọn FirstPort khác |
| 2 | Mở UI R | Scheme, bind và IPv4 thật | networkSnapshot | Reload khi token đổi |
| 3 | Tìm node UDP theo cổng | Nhận URL, chưa tự lưu | PeerDiscovery.find/listen | Nhập URL thủ công |
| 4 | Kiểm cùng tệp tại A/B | Cùng SHA-256 | Manifest.create | Sao chép đúng nội dung |
| 5 | Lưu nguồn và Tìm tệp | Danh mục gộp theo ID | discover/remoteManifest | Xem health/TLS trust |
| 6 | Đặt cap rồi Tải | 4 worker/đợt tối đa | run/ChunkPlanner | Chọn tệp đủ lớn |
| 7 | Xem bins và sourceDetails | Chunk xác minh, byte ghi nhận theo nguồn | chunkBins/fetchObserved | Chưa có request thì UNKNOWN |
| 8 | Dừng A khi đang tải | Yêu cầu lỗi, B có thể tiếp tục | fetchObserved | Đợi timeout, B phải có khối thiếu |
| 9 | Dừng B khi còn thiếu | WAITING giữ tiến độ | run | Nếu đã xong dùng lượt mới |
| 10 | Mở lại B | Phiên đang chạy tự thử lại | run | Giữ URL/cổng và data |
| 11 | Dừng R trước hoàn tất | Chunk đã ghi vẫn tồn tại | checkpoint | Không xóa data |
| 12 | Mở R và reload UI | PAUSED, chunk khôi phục | validateSaved | Token mới cần reload |
| 13 | Nhấn Tiếp tục | Chỉ tải phần thiếu | start/run | Kiểm nguồn |
| 14 | Chờ hoàn tất | Ghép và SHA-256 khớp | assemble | ERROR thì xem đĩa/log |
| 15 | Tại node khác tải từ R | R chia sẻ lại | readChunk | Kiểm sharingEnabled |
| 16 | Dọn khối tạm sau hoàn tất | Vẫn có tệp cuối | cleanupTemporary | Hash sai thì không dọn |
| 17 | Lượt riêng HTTPS/mTLS | Scheme HTTPS, trust/SAN hợp lệ | TlsSettings | Xem TRIEN_KHAI_TIEP.md |

Tách lượt nếu khó thực hiện đủ các tình huống trước khi tệp tải xong. Không dùng trạng thái nguồn từ lượt cũ để chứng minh trạng thái hiện tại. Nhật ký có thể chỉ giữ 25 sự kiện/phiên, xuất JSON ngay khi cần.

## Kiểm tra hash và thu bằng chứng
Dùng đường dẫn tệp gốc và output thực tế hiển thị ở UI.
~~~powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\duong-dan-thuc\tep-goc.bin'
Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\duong-dan-thuc\tep-nhan.bin'
powershell -ExecutionPolicy Bypass -File .\collect-evidence.ps1 -Url http://localhost:8083 -VerifyFiles
~~~
Snapshot và hash là bằng chứng ứng dụng. Capture SYN/ACK cần Wireshark theo HUONG_DAN_WIRESHARK.md.

## LAN ba máy và benchmark
A/B công bố cùng tệp ổn định, mỗi máy chạy cùng bản JAR, R lưu URL IP LAN thật. UI quản trị mở localhost trên chính mỗi máy, không mở giao diện quản trị qua IP máy khác. Thử UDP nếu mạng cho phép, nhập URL nếu bị chặn. Không thay chính sách bảo mật máy để demo.
~~~powershell
powershell -ExecutionPolicy Bypass -File .\benchmark-lan.ps1 -SourceA http://IP_A:8080 -SourceB http://IP_B:8080 -FileId ID_THUC -Runs 3 -Cases a,b,ab
~~~
Thay IP_A/IP_B/ID_THUC. Mỗi trial dùng receiver riêng. Ghi dung lượng, thời gian, throughput, nguồn cấp khối và hash. Chỉ so median các trial đủ nguồn và thành công. Không khẳng định LAN vật lý hoặc đa nguồn nhanh hơn từ kết quả loopback. Kịch bản rớt nguồn dùng log và thời điểm thao tác riêng vì Benchmark hiện không tự điều khiển tắt máy vật lý.
