# LAN Transfer Pro – Nhóm 6 · CK03.2

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


## Bắt đầu

Giải nén toàn bộ ZIP vào thư mục cá nhân có quyền ghi, ví dụ Desktop/LAN Transfer Nhóm 6. Giữ cấu trúc runtime, lib và các JAR. Không cần cài Java, Maven hoặc NetBeans. Bản Portable tạo khóa riêng và UUID trong data/A, data/B hoặc data/R ở lần chạy đầu. Chỉ gửi ZIP sạch cho máy khác, không chép thư mục data hoặc security giữa các máy.

Kết nối Wi-Fi/LAN trước khi khởi động. Chạy CHECK_ENVIRONMENT.bat để kiểm tra runtime và JAR; chạy SHOW_IP.bat để xem IP LAN. Không chạy từ bên trong cửa sổ xem ZIP.

## Một laptop

1. Nhấp START_SOURCE_A.bat, START_SOURCE_B.bat rồi START_RECEIVER_R.bat. Giữ các cửa sổ START mở.
2. Các trang quản trị tự mở tại http://localhost:8081, :8082, :8083. Các trang này chỉ ở loopback. Tệp trên mạng truyền qua HTTPS/mTLS ở 18081, 18082, 18083.
3. Trên Receiver R vào Thiết bị trong LAN, để cổng dò 18081-18083 và bấm Làm mới.
4. Chọn nguồn A, nhấn Ghép nối. R hiện mã sáu số trong thời hạn 120 giây. Chuyển sang trang A, mở danh bạ, bấm Đối chiếu và chấp nhận ở yêu cầu của R, nhập mã đang hiển thị ở R. Lặp lại với B.
5. Hai phía tự cập nhật trạng thái sau xác nhận J-PAKE và lưu khóa tin cậy. Mã không được gửi dưới dạng rõ trên mạng. Chờ quá hạn phải tạo yêu cầu mới.
6. Trên A/B vào Chia sẻ tệp, bấm Chọn tệp. Có thể chọn cùng nội dung trên hai nguồn để tải đa nguồn. Kiểm tra tên và kích thước, bấm Công bố tệp. Việc chọn tệp chưa tự công bố.
7. Trên R bấm Thêm làm nguồn cho từng nguồn, chuyển Nguồn trong LAN, Tìm tệp, chọn tệp rồi tải.
8. Dùng STOP_SOURCE_A.bat, STOP_SOURCE_B.bat, STOP_RECEIVER_R.bat hoặc STOP_ALL.bat để dừng đúng phiên do bộ này quản lý. STOP yêu cầu node lưu trạng thái trước khi thoát.

## Hai laptop

Laptop 1 chạy A và B; laptop 2 chạy R. Cùng Wi-Fi riêng hoặc hotspot do nhóm quản lý. Trên mỗi máy chỉ mở localhost của chính máy đó. R dò cổng 18081-18083 hoặc nhập HTTPS IP của laptop 1:18081 và :18082. Ghép nối và đối chiếu mã qua hai người. Các cổng khởi tạo J-PAKE tương ứng là 28081, 28082, 28083.

Không mở trang quản trị của máy khác bằng IP LAN. Trang quản trị chỉ lắng nghe loopback. Kênh bootstrap J-PAKE chỉ xử lý chứng minh mật mã/cert công khai; không phục vụ tệp hoặc gửi mã sáu số dưới dạng rõ.

## Ba laptop

Máy 1 chạy Source A, máy 2 chạy Source B, máy 3 chạy Receiver R. Mỗi máy giải nén từ ZIP sạch. Ghép R với A và B, công bố cùng tệp ở hai nguồn, thêm nguồn và tải như trên. Tên thiết bị có thể đổi trong danh bạ, tên và IP không tự cấp quyền.

## Mất kết nối và phục hồi

Dùng một tệp thử riêng đủ lớn, có thể giới hạn tốc độ để kịp quan sát. Khi đang tải, STOP A và kiểm tra B tiếp tục cấp khối. STOP B và quan sát WAITING. Chạy lại B, đợi tự thử hoặc nhấn Tiếp tục. STOP R rồi START R lại đúng cùng thư mục để kiểm tra checkpoint/recovery và nhấn Tiếp tục khi phiên đang PAUSED. Khi COMPLETED, so SHA-256 bằng Get-FileHash trên nguồn và đầu ra. Khối phục hồi từ đĩa là một phần của tổng khối hợp lệ.

## Thu hồi và giới hạn mã

Tại Thiết bị trong LAN, trong danh sách đã tin cậy bấm Hủy tin cậy, đọc hộp thoại rồi xác nhận. Máy hiện tại chặn quyền ngay. Thông báo thu hồi hai chiều được lưu bền và thử lại khi đối tác trực tuyến. Mỗi yêu cầu dữ liệu ở chế độ bảo mật còn kiểm tra grant hai chiều; khi không thể xác nhận sẽ từ chối và giữ checkpoint. Khối đã bắt đầu gửi có thể hoàn tất.

Sai mã ba lần dẫn đến khóa tạm 60 giây. Màn hình hiển thị số lần còn lại và đếm ngược. Cần yêu cầu mới sau khi mã hết hạn hoặc bị từ chối. Hạn mức theo peer/IP và toàn hệ thống giúp tránh gửi dồn; khi thấy 429 hãy chờ thời gian ứng dụng báo. Không thử liên tục hoặc đổi tên để vượt hạn mức.

Nếu khóa máy khác thay đổi, hãy xác minh trực tiếp với chủ máy, thu hồi bản cũ và ghép lại. Không chấp nhận máy lạ chỉ dựa trên tên. Không sao chép security hoặc private key. Các lần khởi động lại giữ cùng khóa; chứng thư có thể gia hạn cùng khóa khi địa chỉ LAN đổi.

## HTTP học tập, TCP và Wireshark

START_HTTP_LAB.bat mở một node HTTP riêng ở localhost:19081, kho data/LAB_A. Chỉ dùng dữ liệu mẫu trên một máy thử cô lập. STOP_ALL dừng cả phiên học tập. Có thể dùng giao diện hoặc CLI đã học để tạo các node HTTP thử riêng với cổng/kho khác. Đây là lựa chọn học tập rõ ràng; chế độ bảo mật không tự hạ cấp.

HTTP giúp quan sát TCP SYN/SYN-ACK/ACK, request/response, Manifest, Availability Bitmap và khối dữ liệu. Chế độ bảo mật dùng TLS 1.3/mTLS trên TCP; Wireshark thấy bắt tay và bản ghi TLS. UDP Discovery vẫn có trên cổng dịch vụ. Round-robin, Rarest-first, đa luồng, SHA-256, Retry/Failover/Checkpoint/Recovery đều được giữ.

## Firewall và chứng thư

Không tắt Firewall. Nếu Windows hỏi, người dùng cân nhắc cho phép trên mạng Private tin cậy. Với từng node chỉ cần TCP cổng dịch vụ 1808x và bootstrap 2808x, UDP 1808x, phạm vi IP LAN đối tác. Cổng quản trị 808x là loopback. Ứng dụng không thay đổi Defender hoặc Firewall.

Nếu không tìm thấy node, kiểm tra cùng mạng, IP bằng SHOW_IP, Wi-Fi có cô lập thiết bị không; thử hotspot riêng và nhập IP thủ công. Khi cổng bị chiếm, dừng đúng phiên đang dùng hoặc chọn máy khác. Khi chứng thư không khớp IP, đóng/mở lại đúng node sau khi đã kết nối mạng. Ứng dụng không cài chứng thư vào kho Windows và không bỏ qua lỗi TLS. Khi lỗi khóa/giấy phép ghi file, giữ data để đối chiếu và xem thông báo cửa sổ START.

## Ảnh cần chụp khi thực nghiệm LAN

Danh bạ A/B từ R; mã trên máy gửi đã che khi chia sẻ ảnh; hộp thoại chấp nhận; trạng thái đã ghép; khóa tạm; EXPIRED; thu hồi khi đối tác offline và đồng bộ sau khi online; tải hai nguồn; failover; WAITING; recovery; COMPLETED và SHA-256; gói UDP, TCP, HTTP và TLS trong Wireshark. Ghi IP/cổng, mô hình laptop và phiên bản ứng dụng. Chỉ kết luận LAN vật lý sau khi chạy trên hai/ba thiết bị thật.

## Đường dẫn có dấu trên Windows

Một số bản JVM không nạp được DLL khi đường dẫn cài đặt chứa ký tự ngoài bảng mã hệ thống. RUN.ps1 tự tạo một junction có đường dẫn ASCII trong thư mục tạm riêng của người dùng, trỏ tới đúng gói đã giải nén. Thư mục alias được giới hạn ACL cho người dùng hiện tại, kiểm tra lại đích trước mỗi lần chạy và không sao chép runtime hay dữ liệu. Nếu TEMP có ký tự không phù hợp, helper thử thư mục tài liệu công cộng với thư mục con riêng theo SID, ACL riêng. Đây là metadata tương thích, không phải project/worktree mới. Ứng dụng không cài chứng thư Windows, không đổi Firewall hoặc ExecutionPolicy lâu dài; tùy chọn chạy PowerShell chỉ có hiệu lực cho tiến trình script.

Tệp nhận thực sự vẫn ở data/R/downloads trong gói Portable, dù đường dẫn kỹ thuật có thể hiển thị alias. Đóng các node trước khi di chuyển thư mục. Nếu môi trường Windows không cho tạo junction hoặc không hỗ trợ NTFS, ứng dụng báo rõ và có thể giải nén vào đường dẫn ASCII có quyền ghi.
