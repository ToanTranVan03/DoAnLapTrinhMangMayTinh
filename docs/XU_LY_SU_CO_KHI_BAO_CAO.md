# Xử lý sự cố khi báo cáo

**Ưu tiên giữ phiên tải.** Ghi lại đường dẫn Data, cổng, mã tệp và thông báo lỗi. Không bấm Hủy tải, Xóa phiên hay Dọn khối tạm khi cần chứng minh phục hồi.

## Kiểm tra trong 30 giây

Mở PowerShell ở gốc dự án. Nhìn cột OwningProcess rồi nhập đúng PID khi cần nhận diện.

~~~powershell
Get-NetTCPConnection -LocalPort 8081,8082,8083 -State Listen -ErrorAction SilentlyContinue
Get-NetUDPEndpoint -LocalPort 8081,8082,8083 -ErrorAction SilentlyContinue
Get-Process -Id (Read-Host 'PID cần kiểm tra')
~~~

Nếu chưa rõ chủ sở hữu, không dừng tiến trình. Dùng một bộ cổng trống như `.\demo.ps1 -SizeMiB 128 -FirstPort 19881` và đổi Web R sang 19883, dải tìm thành 19881-19882. Lệnh này tạo phiên mới. Để phục hồi phiên dở, mở lại đúng node của phiên ban đầu.

## Chọn theo triệu chứng

| Dấu hiệu | Thao tác | Xác nhận |
|---|---|---|
| Không thấy project hoặc Run bị mờ | File → Open Project tại thư mục chứa pom.xml. Đợi quét, chọn đúng dự án trong Projects. | Có DoAnLapTrinhMang và cấu hình Run Source A. |
| F6 chạy nhầm hoặc luôn ra 8080 | Kiểm tra Main Project, profile trên thanh công cụ và Properties → Actions → Run project. Sao lưu trước khi sửa cấu hình riêng. | Dòng Data và URL đúng bảng [F6](HUONG_DAN_NETBEANS_F6.md). |
| release 21 not supported | Tools → Java Platforms kiểm tra JDK 21/22 và JAVA_HOME trong Output. Chọn JDK đầy đủ. | javac -version từ 21 và process-classes thành công. |
| mvn không nhận hoặc thiếu plugin | Dùng Maven đi kèm IDE. Trước buổi báo cáo cho Maven tải đủ plugin qua mạng được phép. Nếu mất mạng dùng JAR đã build bằng build.ps1. | Web R mở được. Ghi nhận là chạy CLI nếu dùng JAR. |
| Port busy, BindException hoặc JAR bị khóa | Dừng đúng Output, Ctrl+C tại cửa sổ tự chạy hoặc Q ở script của mình. Kiểm tra lại TCP và UDP. | Cổng trống trước lần chạy mới. Tránh Clean khi còn JVM dùng target. |
| Existing data preserved | Kiểm tra hai hash và kho R hiện có. Muốn tập mới chọn demo.ps1. | Hai mẫu cùng SHA-256. |
| Không tìm được bằng UDP | Xem thông báo Tìm node, kiểm tra dải cổng. Thử nhập URL thủ công → Lưu nguồn → Tìm tệp. | Ghi rõ nhập tay. Kiểm tra [LAN](HUONG_DAN_DEMO_LAN_NHIEU_MAY.md) nếu khác máy. |
| HTTP 403 hoặc nút mất tác dụng sau restart | Mở Web trên máy chạy node bằng 127.0.0.1 và F5 để nạp phiên mới. | Thử làm mới danh mục. Máy khác chỉ truy vấn endpoint peer. |
| Hai tệp riêng hoặc chỉ một nguồn | Kiểm tra từng /peer/catalog, trạng thái chia sẻ và hai hash. Công bố đúng bản trên từng máy. | Cùng id, hai nguồn. |
| Tải xong trước khi kịp ngắt | Phiên mới, nhập 1024 KiB/s → Lưu điều chỉnh trước Tải tệp. Giá trị 0 bỏ giới hạn. | Cả A và B bắt đầu có khối. |
| R vẫn chờ | Mở lại B với đúng kho và cổng. Kiểm tra catalog. Nếu PAUSED sau restart, bấm Tiếp tục. | B tăng khối. Khi WAITING, đợi chu kỳ thử lại. |
| R mất phiên | So dòng Data với đường dẫn đã ghi. Kiểm tra transfers, chọn lại đúng profile và kho. | Phiên cũ xuất hiện. Không tạo phiên mới để minh họa resume. |
| Hash khác hoặc nguồn thiếu khối | Đối chiếu đúng tệp trong downloads, tổng byte, SHA-256 và historyCoverage. Giữ minh chứng, báo sai lệch thật. | Chỉ kết luận toàn vẹn khi băm khớp. checkpoint-gap có thể xảy ra ở phiên cũ. |

**Nếu còn dưới hai phút**, dùng [ảnh đã lưu](images/demo/) và [số liệu thử nghiệm](progress/PROMPT_28_NETBEANS_DEMO.md), nói rõ thời điểm và cách chạy. Không trình bày ảnh cũ như kết quả trực tiếp.
