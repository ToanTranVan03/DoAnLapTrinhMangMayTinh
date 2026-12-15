# 15/12/2026 · Chạy LAN Transfer từ GitHub

## Mục tiêu và phạm vi

Kiểm tra khả năng chạy từ một bản clone độc lập, thay ảnh giao diện cũ trong [README](../../README.md) và đồng bộ [mục lục](../README.md), [phân công](../PHAN_CONG_NHOM.md), [timeline](../TIMELINE_NHOM.md), [trạng thái](../../PROJECT_STATUS.md). Giữ nguyên Java, Web, bộ FINAL_V2 và ba gói đã chốt.

## Kiểm tra bản clone

Tải nhánh main tại 68ae390. Kiểm tra đọc nhánh qua HTTPS không dùng credential helper. Mã src trùng bản đã duyệt. Trước khi sửa hai script, build.ps1 -Test đạt 352/352 assertion. demo.ps1 -SmokeTest truyền 8 MiB trên 18581–18583, mỗi nguồn cấp bốn khối, SHA-256 khớp và khởi động lại nguồn cùng máy nhận thành công. Maven ngoại tuyến trên bản sao mã clone đã qua process-classes cho bốn profile với cache tại máy.

## Sửa và thử hai script

[demo-control.ps1](../../demo-control.ps1) và [collect-evidence.ps1](../../collect-evidence.ps1) từng phụ thuộc dấu nháy đơn và không có khoảng trắng quanh dấu bằng khi đọc khai báo TOKEN. Dùng cùng biểu thức với demo.ps1, chấp nhận cả hai kiểu nháy. Không đưa giá trị xác thực vào tài liệu.

Cổng 8081 bận nên lần chạy mặc định từ chối khởi động. Bản thử riêng đổi đường dẫn kho và cổng sang 18081–18083. Lần tự động hóa đầu phải tách luồng xuất JVM khỏi tiến trình chụp ảnh. Lượt sau khởi động A, B, R, tải mẫu mới 128 MiB qua API, dừng A rồi B, mở lại R rồi B và tiếp tục. Chrome chụp [8 ảnh](../images/lan-transfer/) ở 1440 × 900. Ảnh phản ánh thời điểm giao diện cập nhật, có thể chậm hơn lần đọc API kế tiếp.

| Mốc | Quan sát |
|---|---|
| WAITING | 24/128 khối khi hai nguồn dừng |
| RECOVERY | R ở PAUSED, đọc lại 24 khối, còn 104 |
| COMPLETED | 128/128, A cấp 10, B cấp 118 |
| VerifyFiles | Match, SHA-256 của ba tệp giống nhau |

SHA-256 của phiên riêng là `d3e288f23fb9a8c62761d98ffbd3b24505a41748ec7bb1d19d6d4ba70a2cc54a`. Không dùng mẫu chính thức. Đã dừng các JVM thử. Dữ liệu và báo cáo thô giữ tại máy.

## Giới hạn và việc cần kiểm tra

Chạy CLI và Chrome trên cùng laptop Windows. Chưa thử F6 trên máy khác, máy chưa có cache Maven hoặc LAN vật lý. Khi chuyển máy, kiểm tra JDK, mở pom.xml trong NetBeans, tạo mẫu riêng và thử [ba cấu hình](../HUONG_DAN_NETBEANS_F6.md).
