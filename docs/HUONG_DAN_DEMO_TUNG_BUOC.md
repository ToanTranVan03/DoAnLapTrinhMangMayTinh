# Hướng dẫn demo từng bước

Cập nhật 15/12/2026. Demo thật ba tiến trình trên cùng máy Windows, không đại diện phép đo LAN ba máy. Ảnh lấy từ phiên kiểm tra 128 MiB; tiến độ và hash phiên mới có thể khác.

Bộ demo riêng ở demo-data/product-live, không dùng thư mục data của bạn. A và B có hai bản sao cùng nội dung. R sẵn sàng, chưa tải. Giới hạn tổng đầu vào 1024 KiB/s cho khoảng hai phút quan sát 128 MiB. Không chạy thêm bằng IDE trên các cổng demo.

## 1. Mở bằng NetBeans

**Thao tác:** File → Open Project → chọn D:\DoAnLapTrinhMang có pom.xml. Dùng JDK 21+. Run Project/F6 dùng Main, không Run File Benchmark.

**Kết quả mong đợi:** NetBeans nhận Maven project; Main là lớp chạy ứng dụng.

**Nói với giảng viên:** “Hai IDE dùng cùng một bộ mã nguồn Maven.”

**Nếu thất bại:** Benchmark báo Missing --source-a nghĩa là chạy nhầm chương trình đo. Chạy Main. Nếu cổng bận, dừng phiên trước hoặc dùng cổng khác.
## 2. Mở bằng VS Code

**Thao tác:** File → Open Folder → D:\DoAnLapTrinhMang. Kiểm tra Extensions có Extension Pack for Java. Run and Debug → LAN Transfer :8080 → F5; chọn :8084 khi NetBeans giữ 8080.

**Kết quả mong đợi:** In URL và data. F5 chạy cấu hình được chọn, không phải mọi file Java đều chạy độc lập.

**Nói với giảng viên:** “Main khởi tạo node; các lớp còn lại triển khai từng trách nhiệm.”

**Nếu thất bại:** Address already in use là cổng bận. Dùng Stop Debugging cho phiên IDE; không chạy lại cùng cổng. Benchmark cần tham số riêng.
## 3. Build từ PowerShell

**Thao tác:** Mở Terminal tại D:\DoAnLapTrinhMang rồi chạy:
~~~powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test
~~~

**Kết quả mong đợi:** Tạo target/lan-transfer.jar; 7 suite đạt tổng 342 assertion.

**Nói với giảng viên:** “Mã biên dịch cho Java 21; kiểm thử gồm HTTP, UDP, TLS và phục hồi.”

**Nếu thất bại:** Cần JDK đầy đủ 21+. Dừng demo trước khi build nếu Windows khóa JAR. Trial FAIL cố ý trong DeploymentTest không phải suite thất bại; xem kết luận và exit code.
## 4. Khởi động ba node

**Thao tác:**
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Start
~~~

~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Status
~~~


**Kết quả mong đợi:** A 8081, B 8082, R 8083 đều Running=True. Lần đầu tạo mẫu ngẫu nhiên 128 MiB và hai bản sao; Start lại giữ dữ liệu và tiến độ.

**Nói với giảng viên:** “Mỗi node là tiến trình Java và kho dữ liệu riêng.”

**Nếu thất bại:** Cổng bận: kiểm tra phiên IDE của bạn. Script không chiếm cổng của tiến trình khác. Đọc demo-data/product-live/<node>/stderr.log; không xóa dữ liệu để chữa lỗi cổng.
## 5. Giao diện và dashboard

**Thao tác:** Mở [A](http://127.0.0.1:8081), [B](http://127.0.0.1:8082), [R](http://127.0.0.1:8083). Xem Quan sát mạng đang chạy.

**Kết quả mong đợi:** Đúng cổng từng tab; bind 127.0.0.1, HTTP và TLS tắt. Chỉ truy cập trên máy này.

**Nói với giảng viên:** “HTTP chạy trên TCP; quản trị được giới hạn ở máy cục bộ.”

**Nếu thất bại:** Dùng đúng URL; kiểm tra Status. Cuộn xuống để xem cấu hình và phiên tải.

![Giao diện và dashboard](images/demo/02-dashboard-mang.png)
## 6. Công bố ở A và B

**Thao tác:** Start đã công bố sẵn. Thao tác lại: tại A nhập D:\DoAnLapTrinhMang\demo-data\product-live\source-A\sample-128MiB.bin → Công bố tệp. B dùng source-B.

**Kết quả mong đợi:** Hai bản sao 128 MiB có cùng SHA-256 và cùng ID nội dung.

**Nói với giảng viên:** “Manifest chứa hash toàn tệp và từng khối; ID cho phép gộp nguồn.”

**Nếu thất bại:** Nhập đường dẫn tuyệt đối của tệp có thật; không chọn thư mục. Đợi băm xong và không sửa tệp đang chia sẻ.

![Công bố ở A và B](images/demo/03a-tep-da-cong-bo.png)
## 7. Tìm node UDP

**Thao tác:** Tại R, Tự tìm node LAN: nhập 8081,8082,8083 → Tìm node → kiểm tra Nguồn trong LAN → Lưu nguồn.

**Kết quả mong đợi:** Phát hiện A/B, không thêm chính R. Tìm tệp sẽ kiểm tra HTTP của từng nguồn.

**Nói với giảng viên:** “UDP discovery dùng nonce ghép phản hồi; tệp truyền bằng HTTP/TCP.”

**Nếu thất bại:** Nếu UDP bị chặn, nhập mỗi dòng một URL http://127.0.0.1:8081 và http://127.0.0.1:8082 rồi Lưu nguồn. Nhập tay không chứng minh UDP.

![Tìm node UDP](images/demo/04a-ket-qua-udp.png)
## 8. Tìm tệp và tải

**Thao tác:** Tại R → Tìm tệp. Giới hạn tải 1024 KiB/s, lịch round-robin → Lưu nếu đổi. Bấm Tải tệp ở danh mục.

**Kết quả mong đợi:** Một tệp 128 MiB có hai nguồn; tiến độ tăng.

**Nói với giảng viên:** “Danh mục gộp theo SHA-256; máy nhận lấy các khối từ các nguồn.”

**Nếu thất bại:** Không có tệp: kiểm tra A/B đã công bố, Lưu nguồn rồi Tìm tệp lại. Tải quá nhanh: kiểm tra giới hạn đã lưu, tránh xem phiên cũ.

![Tìm tệp và tải](images/demo/06-danh-sach-tep.png)
## 9. Chứng minh đa nguồn

**Thao tác:** Cuộn đến thẻ phiên tải; xem bảng Nguồn, Khối đã lưu, Byte hợp lệ tích lũy và lưới khối.

**Kết quả mong đợi:** Hai hàng nguồn đều có byte hợp lệ >0; không yêu cầu tỷ lệ luôn 50/50.

**Nói với giảng viên:** “Số byte thực tế chứng minh đa nguồn; chỉ có hai URL chưa đủ.”

**Nếu thất bại:** Đợi vài MiB. Xem chú giải và trạng thái chữ. Tốc độ là trung bình phiên, không phải tức thời.

![Chứng minh đa nguồn](images/demo/09-dong-gop-tung-nguon.png)
## 10. Nhật ký mạng

**Thao tác:** Lọc nhật ký bằng HTTP, WAITING hoặc 8081. Mở Nhật ký truyền và phục hồi trong thẻ tải.

**Kết quả mong đợi:** Yêu cầu khối và lỗi tương ứng thời điểm thao tác.

**Nói với giảng viên:** “Nhật ký tầng ứng dụng không thay thế capture gói TCP.”

**Nếu thất bại:** Xóa bộ lọc nếu không thấy dòng; đợi cập nhật khoảng 1,2 giây. Wireshark cần dùng riêng để chứng minh handshake.

![Nhật ký mạng](images/demo/10-nhat-ky-mang.png)
## 11. Ngắt A

**Thao tác:**
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action StopA
~~~
Giữ B hoạt động và xem R.

**Kết quả mong đợi:** Sau lỗi/timeout, tiến độ tiếp tục qua B, bộ đếm lỗi và thử nguồn khác tăng.

**Nói với giảng viên:** “TCP tin cậy khi kết nối sống; ứng dụng phải thử nguồn khác khi tiến trình nguồn chết.”

**Nếu thất bại:** Thực hiện khi còn thiếu nhiều khối; chờ yêu cầu đang chờ kết thúc. Không bấm Hủy tải.

![Ngắt A](images/demo/11-mat-nguon-a-chuyen-b.png)
## 12. Mất cả hai nguồn

**Thao tác:**
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action StopB
~~~


**Kết quả mong đợi:** R báo Chờ nguồn, giữ khối đã xác minh và thử lại sau 2 giây.

**Nói với giảng viên:** “WAITING là thiếu nguồn tạm thời; checkpoint giữ công việc đã xác minh.”

**Nếu thất bại:** Đợi timeout và cập nhật UI. Nếu đã Hoàn tất thì phải dùng phiên mới; không thể giả trạng thái thiếu nguồn.

![Mất cả hai nguồn](images/demo/12-mat-hai-nguon-waiting.png)
## 13. B hoạt động lại

**Thao tác:**
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action StartB
~~~


**Kết quả mong đợi:** R tự rời Chờ nguồn, tiếp tục nhận khối.

**Nói với giảng viên:** “Nguồn quay lại được thử lại; khối tốt không phải tải lại.”

**Nếu thất bại:** Giữ cổng và data B; đọc stderr khi không chạy được. Đừng đổi nội dung mẫu.

![B hoạt động lại](images/demo/13-nguon-b-hoat-dong-lai.png)
## 14. Checkpoint và restart R

**Thao tác:** Ở R bấm Tạm dừng, đợi dừng hẳn.
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action RestartR
~~~
Tải lại tab R, quan sát Tạm dừng và số khối đã xác minh, bấm Tiếp tục.

**Kết quả mong đợi:** Node băm lại khối cũ, giữ tiến độ; ảnh thực nghiệm có khối phục hồi màu lam.

**Nói với giảng viên:** “Phục hồi kiểm tra hash, không chỉ tin bộ đếm checkpoint.”

**Nếu thất bại:** Phải dùng lại data R. Chỉ đọc trạng thái/chunks trong demo-data/product-live/R; không sửa/xóa khi tải. Đây là restart tiến trình, chưa mô phỏng reboot Windows hay mất điện.

![Checkpoint và restart R](images/demo/14-restart-may-nhan-phuc-hoi.png)
## 15. Hoàn tất và SHA-256

**Thao tác:** Lấy đường dẫn đầu ra trong thẻ tải. Chạy:
~~~powershell
Get-FileHash -Algorithm SHA256 'D:\DoAnLapTrinhMang\demo-data\product-live\source-A\sample-128MiB.bin'
Get-FileHash -Algorithm SHA256 '<duong-dan-tep-da-nhan>'
~~~

**Kết quả mong đợi:** Hai hash giống nhau. Hash phiên chụp: 731940eba48c2baf7da330c2e28698fc5a5b4c26774aa8e5d1dc60e020e34e3c. Phiên live dùng mẫu mới; xem hash từ Status.

**Nói với giảng viên:** “Ứng dụng kiểm tra từng khối và toàn tệp; PowerShell kiểm chứng độc lập.”

**Nếu thất bại:** Nếu khác hash, giữ log/dữ liệu để điều tra; không tuyên bố thành công. Không so tệp giữa hai phiên khác nhau.

![Hoàn tất và SHA-256](images/demo/15-hoan-thanh-sha256.png)
## 16. Chia sẻ lại từ R

**Thao tác:** Khi R hoàn tất và đang chia sẻ: StartA. Ở A nhập duy nhất http://127.0.0.1:8083 → Lưu nguồn → Tìm tệp. Ngừng chia sẻ bản nguồn A bằng nút Ngừng chia sẻ (không xóa tệp), rồi tải từ R.

**Kết quả mong đợi:** A nhận hoàn tất, nguồn duy nhất là R; R tăng số khối đã phục vụ.

**Nói với giảng viên:** “Máy nhận trở thành nguồn. Phép thử tự động còn kiểm tra chia sẻ tệp cuối sau khi dọn chunks.”

**Nếu thất bại:** R phải còn chia sẻ. Nếu A đã có phiên tải cùng ID hoàn tất, dùng kho nhận mới hoặc gỡ phiên theo UI; không lấy số liệu cũ.

![Chia sẻ lại từ R](images/demo/16-chia-se-lai-tu-r.png)
## 17. HTTPS bổ sung

**Thao tác:** Xem ảnh HTTPS và README/setup-tls.ps1. Node HTTPS thử 8443 đã dừng để chỉ giữ ba HTTP node. Dùng LAN_TLS_PASSWORD trong môi trường terminal và kho khóa riêng khi tự cấu hình.

**Kết quả mong đợi:** Phiên chụp trả HTTP 200 qua TLS, client kiểm tra trust/hostname. Ảnh không chứng minh mTLS.

**Nói với giảng viên:** “TLS bảo vệ đường truyền; SHA-256 kiểm tra nội dung.”

**Nếu thất bại:** Chứng chỉ tự ký chưa cài Windows. Trình duyệt chụp dùng hồ sơ tạm và ngoại lệ đúng SPKI, không tắt toàn cục. Không bỏ qua cảnh báo của hệ thống khác.

![HTTPS bổ sung](images/demo/17-giao-dien-https.png)
## 18. Dừng và chạy lại

**Thao tác:**
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Stop
~~~

~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Status
~~~
Chạy lại khi cần:
~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Start
~~~


**Kết quả mong đợi:** Ba node demo dừng, checkpoint giữ nguyên. Script kiểm tra PID, thời điểm tạo và đường dẫn trước khi dừng.

**Nói với giảng viên:** “Vòng đời tiến trình tách biệt dữ liệu tải.”

**Nếu thất bại:** Phiên IDE/8080 không do script quản lý; dùng nút Stop IDE hoặc Ctrl+C tại terminal tương ứng.

## Ba terminal thủ công

Không chạy song song với demo-control trên cùng cổng. Mỗi terminal dùng một lệnh, JDK 21+:

~~~powershell
java -jar target/lan-transfer.jar --port 8081 --bind 127.0.0.1 --data demo-data/manual/A
java -jar target/lan-transfer.jar --port 8082 --bind 127.0.0.1 --data demo-data/manual/B
java -jar target/lan-transfer.jar --port 8083 --bind 127.0.0.1 --data demo-data/manual/R
~~~

Dừng bằng Ctrl+C. Công bố tệp, lưu nguồn và giới hạn bằng UI như trên.

## Trước giờ báo cáo

Mở ba tab và terminal điều khiển. Trên 1366x768 phải cuộn xuống phiên tải; Ctrl+0 để khôi phục zoom. Bảng nguồn và lưới khối nên trình chiếu riêng; chữ chú giải nhỏ cần phóng to. Chưa kiểm tra máy chiếu thật, LAN nhiều máy, firewall và mất điện. Mở Word/LibreOffice để cập nhật mục lục và kiểm tra phân trang trước khi nộp.

## Quan sát tệp checkpoint bằng PowerShell

Khi đã có phiên tải, chỉ đọc các tệp sau; không sửa khi chương trình đang chạy:

~~~powershell
Get-ChildItem .\demo-data\product-live\R\transfers -Recurse -File
Get-ChildItem .\demo-data\product-live\R\transfers -Recurse -Filter statistics.properties | ForEach-Object { Get-Content -LiteralPath $_.FullName }
~~~

So sánh byte đã xác minh và số khối trên UI trước/sau RestartR. Thống kê nguồn tích lũy có thể khác bộ đếm của tiến trình vừa khởi động; đây là hai phạm vi khác nhau.

## Phân biệt cấu hình ảnh và bộ demo

Cấu hình: project mới mặc định rarest-first, cap 0 (không giới hạn). demo-control.ps1 chủ động đặt round-robin, 1024 KiB/s. Đổi trên UI phải bấm Lưu; worker đang chạy không nhất thiết dừng ngay.

Nguồn ảnh: bộ ảnh 128 MiB trong README/slide/Word được chụp ở 2048 KiB/s, round-robin trong giai đoạn mất nguồn/phục hồi; cuối lượt tăng lên 16384 KiB/s để hoàn tất. Khác với demo-control mặc định 1024 KiB/s. Ảnh WAITING 1,4 MiB/s là trung bình phiên, gồm thời gian chờ. Luyện 2–3 phút có thể dùng mẫu riêng 10 MiB, cap 256 KiB/s.

Xem [kiểm chứng kỹ thuật](./KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md).
