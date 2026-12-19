# CK04 — Hướng dẫn demo và NetBeans

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. F6 GUI và LAN vật lý đang tạm hoãn theo yêu cầu, không đánh dấu đã hoàn thành. Các thực nghiệm tự động là nhiều JVM trên một laptop.

## Mở project và build

1. NetBeans: File > Open Project > D:/DoAnLapTrinhMang, chọn project có pom.xml. JDK 21 trở lên, UTF-8.
2. Clean and Build trong IDE khi bạn sẵn sàng xác minh. Maven phải có Bouncy Castle và SQLite JDBC; không bỏ dependency khỏi classpath.
3. RunSourceA/RunSourceB/RunReceiverR vẫn có ID không khoảng trắng, giữ cổng/kho giữa kỳ cũ. Không dùng dữ liệu báo cáo để thử CK04.
4. Cho môi trường riêng, Project Properties > Actions > Run project: ghi lại cấu hình trước, đặt exec.mainClass=vn.doan.laptrinhmang.Main; exec.appArgs như lệnh dưới. Khôi phục cấu hình sau thử nghiệm, không xóa cấu hình cá nhân. Chạy nhiều Output nếu IDE cho phép; nếu chưa xác nhận được, dùng ba terminal riêng.
5. Kết quả CLI đã kiểm chứng không được coi là xác nhận F6. Không tạo worktree/project thứ hai.

## Ba JVM thử riêng

Từ thư mục project, chạy từng lệnh trong một PowerShell riêng (JDK 21+). Không mở khi các cổng này đang được dùng.

~~~powershell
java -jar target/lan-transfer.jar --auto-secure true --port 21001 --bind 0.0.0.0 --data target/ck04-manual/A
java -jar target/lan-transfer.jar --auto-secure true --port 21002 --bind 0.0.0.0 --data target/ck04-manual/B
java -jar target/lan-transfer.jar --auto-secure true --port 21003 --bind 0.0.0.0 --data target/ck04-manual/R
~~~

Giữ target/lib cạnh JAR; build.ps1 hoặc Maven package chuẩn bị dependency. Mở localhost:21001, :21002, :21003 trên cùng máy. Peer HTTPS/UDP 31001–31003; bootstrap 41001–41003. Ghép A–R và B–R bằng mã thật, không bỏ TLS. Trên nhiều máy, mỗi người mở localhost của máy mình; endpoint nguồn dùng IP LAN thật và cổng peer, không dùng localhost của máy khác. Không tự tắt Firewall; chỉ người dùng cân nhắc phạm vi Private/IP/cổng tối thiểu.

## Kịch bản hàng đợi

1. Ở A/B, Chia sẻ tệp > Chọn tệp hoặc nhập đường dẫn mẫu riêng > Công bố tệp. Cùng nội dung trên hai nguồn có cùng SHA-256.
2. Ở R, Thiết bị trong LAN: tìm/ghép nối; Nguồn trong LAN: lưu endpoint HTTPS hợp lệ rồi Tìm tệp.
3. Đánh dấu nhiều checkbox, nhấn Thêm các tệp đã chọn. Mở Hàng đợi tải; mặc định 2 tệp đồng thời.
4. Thử 1, 2, 4 tệp đồng thời. Tác vụ lấy khối trong mỗi card là giới hạn khác; toàn node tối đa 16 worker chunk.
5. Chọn Cao/Bình thường/Thấp > Lưu; Đưa lên đầu. Không hứa sẽ ngắt tệp đang chạy để nhường ưu tiên.
6. Tạm dừng một/tất cả, tiếp tục; hủy một mục. CANCELLED không tự tiếp tục khi nhấn Tiếp tục tất cả.
7. Giới hạn KiB/s trên từng card khác giới hạn tổng tại Cài đặt; 0 là không giới hạn.
8. Dừng đúng Source A bằng cửa sổ của nó. B tiếp tục. Dừng B: WAITING giữ khối và nhường slot. Bật lại nguồn hợp lệ để tiếp tục.
9. Dừng đúng R rồi mở lại cùng data, F5/mở lại trang để nhận token quản trị mới: xem RECOVERY và Tiếp tục. Không gọi thao tác đóng JVM là mất điện vật lý.
10. Khi COMPLETED, xem số khối/SHA-256 và đối chiếu độc lập:

~~~powershell
Get-FileHash -LiteralPath 'đường dẫn tệp nguồn' -Algorithm SHA256
Get-FileHash -LiteralPath 'đường dẫn tệp đã nhận' -Algorithm SHA256
~~~

## Lịch sử và tên trùng

Lịch sử truyền > lọc tên/trạng thái/ngày cập nhật/endpoint, sắp xếp, chuyển trang; Chi tiết để xem nguồn và sự kiện. Xuất CSV/JSON tải xuống trình duyệt. Mở thư mục chỉ dùng trên máy đang chạy node. Ẩn lịch sử không xóa tệp. Bỏ mục hoàn tất chỉ bỏ khỏi hàng đợi.

Tên mặc định có tiền tố SHA: cùng tên khác nội dung được giữ cả hai. Cùng nội dung khác tên gộp phiên. Lưu tên khác là thao tác rõ ràng, giữ bản cũ. Nếu đích đã tồn tại, chọn tên khác/bỏ qua hoặc xác nhận thay thế. Khi tệp đích xuất hiện muộn gây FAILED, chọn Lưu tên khác từ danh sách tệp rồi Tiếp tục/thử lại ở hàng đợi. Không xóa tệp cá nhân để ép demo thành công.

## HTTP học tập và minh chứng

Chỉ dùng kho mẫu/cổng riêng cô lập để chạy không có --auto-secure. Có thể quan sát UDP, TCP SYN/SYN-ACK/ACK, HTTP request/response, manifest và bitmap bằng Wireshark. Secure mode vẫn HTTPS/TLS/mTLS; HTTP bootstrap J-PAKE chỉ mang chứng minh công khai, không thay kênh truyền tệp.

Ảnh cần có: chọn nhiều tệp, 1/2/4 phiên, ưu tiên, WAITING, RECOVERY sau restart, COMPLETED/SHA, lịch sử và chi tiết, sáng/tối, 1366x768 và Full HD. Chỉ quay trạng thái thật; gắn nhãn Mô phỏng cho animation giải thích, không giả thành thực nghiệm.

Chưa đóng Portable CK04; giữ nguyên ZIP CK03.2 và Portable giữa kỳ. Muốn chạy test tự động: build.ps1 -Test; python scripts/ck04_acceptance.py; python scripts/ck04_ui_acceptance.py. Hai script sau tạo/dừng đúng child JVM của chúng và cần Chrome/Python dependencies có sẵn; thư mục target/ck04-live-* là dữ liệu thử, giữ log/bằng chứng trước khi dọn. Script secure cần runtime probe riêng và metadata target/ck04-probe.json, không chạy mù trên dữ liệu thật.
