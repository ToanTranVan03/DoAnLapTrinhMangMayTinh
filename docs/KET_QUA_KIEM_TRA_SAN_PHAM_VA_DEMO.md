> Ghi nhận của giai đoạn kiểm tra trước khi công khai. Việc commit/push được thực hiện riêng theo yêu cầu sau đó; xem [README hiện hành](../README.md). Các câu “chưa commit/push” bên dưới mô tả thời điểm lập biên bản.

# Kết quả kiểm tra sản phẩm và chuẩn bị demo

Ngày 15/12/2026. Không bổ sung chức năng hay đổi kiến trúc ứng dụng trong đợt này. Sửa công cụ chụp và điều khiển demo; các thay đổi mã ứng dụng có trong git status đã tồn tại từ đợt nghiệm thu trước.

## Kết quả thực tế

- Build JAR thành công bằng build.ps1 -Test; 7 suite, 342 assertion đạt (35+55+47+66+59+20+60), exit code 0. Log gốc: .build/product-demo/build-test.log (bị bỏ qua Git).
- Ba tiến trình Java 21 trên cổng 8081/8082/8083, bind IPv4 loopback và kho dữ liệu riêng. Hai bản sao mẫu 128 MiB có cùng SHA-256.
- Thao tác trình duyệt thật: công bố A/B, UDP tìm node, lưu nguồn, lấy danh mục, đặt giới hạn, bắt đầu tải, pause/resume.
- Hai nguồn thực sự có khối và byte hợp lệ. Dừng A, rồi B: R chuyển Chờ nguồn; mở lại B: tiếp tục. Pause và restart R: PAUSED, giữ nguyên byte đã xác minh và byte tích lũy.
- Tải hoàn tất, đọc tệp nhận từ đĩa để tính SHA-256 độc lập. Sau dọn chunks R vẫn phục vụ lại toàn tệp cho node nhận sạch và hash lượt nhận lại khớp.
- Không ghi nhận pageerror JavaScript trong phiên chụp.
- 23 ảnh PNG thực tế, phủ 17 nhóm trạng thái, có cả toàn viewport và crop phần tử. Xem [thư viện ảnh](images/demo/README.md).
- HTTPS thử nghiệm riêng ở 8443: HTTP 200, TLSv1.3, client xác minh certificate/hostname thành công. Đã dừng node HTTPS. Trình duyệt chụp dùng ngoại lệ chính xác SPKI trong hồ sơ riêng do chứng chỉ tự ký; không cài chứng chỉ vào Windows. Không suy diễn mTLS từ ảnh này.

Hash tệp của phiên chụp: 731940eba48c2baf7da330c2e28698fc5a5b4c26774aa8e5d1dc60e020e34e3c. Phiên live tạo mẫu mới riêng nên có hash khác; dùng Status để xem.

## Đánh giá giao diện

| Tiêu chí | Quan sát trực tiếp |
|---|---|
| Bố cục | Header và các vùng công việc nhất quán; khoảng trắng rõ, nút chính dễ nhận ra |
| 1366x768 | Không phát hiện tràn ngang; dashboard chiếm phần lớn màn đầu, phải cuộn tới thẻ tải |
| 1920x1080 | Không phát hiện tràn ngang/chồng chữ trong luồng đã thử; bảng nguồn và lưới khối rõ hơn |
| Mật độ | Nhiều thông số và chú giải; người mới cần hướng dẫn thứ tự thao tác, không nên đọc toàn màn khi trình chiếu |
| Thông số mạng | Cổng, bind/IP, HTTP/TLS và nguồn rõ; chữ chú giải nhỏ cần phóng to khi thuyết trình |
| Màu trạng thái | Màu chunk phân biệt được và có chú giải. Badge nhiều trạng thái cùng tông xanh, cần đọc tên trạng thái; không dựa riêng màu |
| Chuyển nguồn | Bảng lỗi, byte nguồn và nhật ký cho thấy quá trình; cần đợi timeout/poll, không đổi ngay lập tức |
| Chứng minh đa nguồn | Hai hàng có byte hợp lệ >0 là minh chứng rõ hơn tổng số nguồn cấu hình |
| Máy chiếu | Chưa kiểm tra máy chiếu vật lý. Nên zoom vùng bảng nguồn hoặc dùng ảnh crop trên slide 17 |

Không phát hiện lỗi sản phẩm tái hiện cần sửa trong phiên này. Không đổi CSS chỉ vì sở thích. Chưa khẳng định mọi tổ hợp thao tác đều đã thử thủ công; các ca hủy/xóa, TLS/mTLS và bảo vệ quản trị còn có kiểm thử tự động riêng.

## Những điểm đã sửa trong bộ chuẩn bị demo

1. Ảnh trạng thái ban đầu cập nhật chậm hơn API: bổ sung đợi DOM và chụp lại bằng phiên truyền thật mới. Ảnh WAITING hiện thực sự hiển thị Chờ nguồn.
2. Ảnh thêm vào PowerPoint theo đường dẫn không hiện trong renderer: đổi sang nhúng byte PNG, render và xem lại. Không dùng ảnh giữ chỗ trong bản giao.
3. Công cụ demo: dùng 127.0.0.1 trực tiếp cho kiểm tra sẵn sàng, danh sách peer mỗi URL một dòng. Đã thử StopA/StartA/RestartR bằng tiến trình thật.
4. Công cụ demo kiểm tra PID + thời điểm tạo + data + tên Java/JAR trước khi dừng. Không dừng các phiên IDE khác.

## Tài liệu và slide

- Hướng dẫn sinh viên: [HUONG_DAN_DEMO_TUNG_BUOC.md](HUONG_DAN_DEMO_TUNG_BUOC.md), 18 bước, thao tác, kết quả, lời trình bày và xử lý lỗi.
- Word V3: thêm phụ lục kết quả, bảng và bốn ảnh thật. OOXML parse được, ảnh nhúng có dữ liệu. **Chưa nghiệm thu phân trang/font trực quan**: renderer báo thiếu LibreOffice soffice.exe, máy không có Word COM. Cần mở Word/LibreOffice, cập nhật mục lục và kiểm tra từng trang trước khi nộp.
- PowerPoint V3 vẫn 22 slide; slide 5 và 17 có ảnh thật. Đã render 22 slide, xem toàn bộ contact sheet và xem riêng hai slide sửa; kiểm định package/layout đạt. Không có desktop PowerPoint để kiểm tra trình chiếu ứng dụng Office.
- Đây là ảnh phiên kiểm tra, không đồng nhất tiến độ của phiên live đang để bạn trải nghiệm.
- Bằng chứng đọc máy: [MINH_CHUNG_DEMO_SAN_PHAM.json](MINH_CHUNG_DEMO_SAN_PHAM.json).

## Giới hạn cần kiểm tra trực tiếp tiếp theo

LAN nhiều máy/firewall/broadcast thực; Wireshark; mất điện hoặc reboot Windows; chứng chỉ tin cậy trên máy khác; bàn phím/trình đọc màn hình; trình chiếu máy chiếu; từng trang Word trong Office. Không thay thế các mục này bằng số liệu loopback.

## Bộ demo đang bàn giao

A http://127.0.0.1:8081, B http://127.0.0.1:8082, R http://127.0.0.1:8083.
Dữ liệu live riêng demo-data/product-live. A/B đã công bố mẫu; R có hai URL nguồn, 1024 KiB/s, round-robin, chưa tạo phiên tải. Bấm Tìm tệp rồi Tải tệp ở R.

Dừng bằng PowerShell tại project:

~~~powershell
powershell -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Stop
~~~

Không commit và không push. Rà soát Git xem mục bổ sung bên dưới.

## Rà soát Git

125 tệp ứng viên đã rà, không có khớp mẫu bí mật hoặc tệp trên 10 MiB. Xác nhận ignore trực tiếp cho dữ liệu demo, JAR, kho TLS và thư mục riêng. Danh sách từng file: [KIEM_TRA_GIT_TRUOC_PUSH.md](KIEM_TRA_GIT_TRUOC_PUSH.md). Không commit/push.
