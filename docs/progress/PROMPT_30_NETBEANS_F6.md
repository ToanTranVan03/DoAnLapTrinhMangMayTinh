# Prompt 30 · Sửa lỗi profile Maven khi chạy F6

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Thao tác trong IDE](../HUONG_DAN_NETBEANS_F6.md)

## Chẩn đoán

Người dùng gặp lỗi khi chạy Source A bằng F6 trên NetBeans 22. Trước khi sửa, gọi Maven 3.9.6 đi kèm NetBeans trên Windows với JDK 22.0.2, truyền `-P Run Source A process-classes org.codehaus.mojo:exec-maven-plugin:3.1.0:exec` thành các đối số rời. Tái hiện BUILD FAILURE, cảnh báo không tìm thấy profile Run và lỗi Unknown lifecycle phase Source. Maven đã nhận Run làm ID và đọc Source như một pha. Ứng dụng chưa khởi động. Lượt CLI ở [Prompt 28](PROMPT_28_NETBEANS_DEMO.md) giữ cả tên trong một đối số nên không phát hiện lỗi tách từ.

Kiểm tra mô-đun Maven cài trên máy bằng javap cho thấy MavenCommandLineExecutor đọc getActivatedProfiles rồi ghép tiền tố -P với danh sách ID trước khi thêm các goal. Nhật ký IDE được kiểm tra không cung cấp nguyên dòng lệnh của lượt F6 lỗi. Chưa xác định lớp nào làm mất ranh giới đối số.

## Thay đổi

- [pom.xml](../../pom.xml) dùng ID RunDefault, RunSourceA, RunSourceB, RunReceiverR. Không thêm profile Run. Giữ release 21, UTF-8, bind 127.0.0.1 và thư mục làm việc là gốc dự án.
- [nbactions.xml](../../nbactions.xml) bị đánh dấu xóa trong index trước khi sửa. Khôi phục Run và Debug từ HEAD, ghi chú nguồn của các biến. Không có nbactions-*.xml hay nb-configuration.xml tại gốc. Action run truyền --port, --bind và --data từ profile cho vn.doan.laptrinhmang.Main qua process-classes và exec-maven-plugin 3.1.0. Không sửa Java hoặc cấu hình cá nhân.
- Đồng bộ [README](../../README.md), [F6](../HUONG_DAN_NETBEANS_F6.md), [hướng dẫn chi tiết](../HUONG_DAN_NETBEANS_CHI_TIET.md), [demo](../DEMO_NETBEANS_V4.md), [xử lý sự cố](../XU_LY_SU_CO_KHI_BAO_CAO.md), [tài liệu của Toàn](../thanh-vien/01_TRAN_VAN_TOAN.md), trạng thái và nhật ký này.

## Kiểm tra sau sửa

Chạy Maven ngoại tuyến bằng CLI trên bản sao riêng. Đọc trực tiếp goal và thuộc tính -D của action run từ nbactions.xml. Thử cả hai cách truyền profile, ví dụ `-P RunSourceA` và `-PRunSourceA`. Trong cả hai lượt, giữ bốn JVM cùng chạy đến khi kiểm tra xong HTTP trên loopback. Không còn cảnh báo thiếu profile hoặc lỗi lifecycle.

| ID | Cổng | Kho | HTTP |
|---|---:|---|---:|
| RunDefault | 8080 | data | 200 |
| RunSourceA | 8081 | data-netbeans-A | 200 |
| RunSourceB | 8082 | data-netbeans-B | 200 |
| RunReceiverR | 8083 | data-netbeans-R | 200 |

Cả hai danh mục /peer/catalog trả tệp 134 217 728 byte, cùng ID SHA-256 `ce2c108f9fd7162b95cc6ba1f8c18ad74fab5273d9d7d1b7dde00bb309a4e998`, khớp hai mẫu gốc. Đã dừng riêng các JVM thử nghiệm, gỡ bản sao tạm và kiểm tra cổng đã trống.

[build.ps1](../../build.ps1) với -Test trên JDK 22 đạt 352/352, mã thoát 0. Integration 35, NetworkExtension 55, SecurityLifecycle 47, TransferOptimization 66, Deployment 59, Observability 20 và AcceptanceRegression 70. Ca thống kê hỏng báo broken theo dự kiến. Ca nguồn A trả dữ liệu lỗi ghi FAIL 1,006 s (0/0), AB PASS 0,057 s (0/3). Các kiểm tra phản ứng với lỗi đều đạt.

## Cần xác nhận trong NetBeans

Kết nối điều khiển Windows báo lỗi native pipe, OS error 2, kể cả sau khi thử lại. Chưa bấm F6 trực tiếp sau sửa. Đóng rồi mở lại dự án để nạp POM, chọn lần lượt RunSourceA, RunSourceB và RunReceiverR rồi nhấn F6 cho từng cấu hình. Xác nhận mỗi Output có đúng cổng và Data, ba trang cùng hoạt động. Chưa thử LAN vật lý trong bước này.
