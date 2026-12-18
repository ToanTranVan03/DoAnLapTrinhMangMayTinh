# NetBeans và CK03.2

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Maven CLI đã chạy thành công; chưa xác minh F6 trực tiếp vì công cụ điều khiển GUI báo không kết nối được native pipe. Không xem kết quả CLI là minh chứng IDE.

1. File > Open Project > chọn D:/DoAnLapTrinhMang (thư mục có pom.xml), JDK 21 trở lên. Cho Maven tải Bouncy Castle từ pom.xml; dùng UTF-8.
2. Clean and Build. RunSourceA, RunSourceB, RunReceiverR là Maven profile hiện hữu, không có khoảng trắng. Chúng vẫn chạy chế độ HTTP giữa kỳ như trước, giữ nguyên kho demo cũ. Không dùng các kho này cho thử nghiệm CK03.2.
3. Để chạy bảo mật trong IDE: Project Properties > Actions > Run project. Ghi lại cấu hình trước khi đổi. Main class vn.doan.laptrinhmang.Main; đặt property exec.appArgs thành `--auto-secure true --port 21001 --bind 0.0.0.0 --data target/ck032-netbeans/A`. B/C tương ứng dùng 21002/B, 21003/R. Không thêm -P chứa tên có khoảng trắng. Sau thử nghiệm khôi phục property Run project đã ghi lại; không ghi đè cấu hình cá nhân.
4. F6 từng cấu hình, giữ cửa sổ Output của các phiên đang chạy. Mở localhost:21001, :21002, :21003 trên máy này. Peer HTTPS 31001–31003; bootstrap 41001–41003. Ghép A/R và B/R, chia sẻ tệp mẫu mới, thêm các endpoint HTTPS vào nguồn. Từng kho tự tạo khóa riêng. Nếu IDE yêu cầu dừng phiên trước khi chạy, chọn cho phép nhiều phiên hoặc dùng ba terminal với lệnh dưới.
5. Phương án CLI đã kiểm chứng (không phải xác nhận F6): `java -jar target/lan-transfer.jar --auto-secure true --port 21001 --bind 0.0.0.0 --data target/ck032-netbeans/A`; chạy tương tự B/R, mỗi lệnh ở terminal riêng. Giữ target/lib cạnh JAR. Khi dùng NetBeans exec:exec, dependency lấy từ Maven classpath.
6. Dừng bằng nút Stop của đúng Output đang chạy, không dừng toàn bộ Java trên máy. Không dùng dữ liệu báo cáo chính thức.

Bản gửi thành viên ưu tiên [Portable](HUONG_DAN_SU_DUNG.md), không yêu cầu IDE. Cần người dùng tự xác nhận F6 trên NetBeans thực tế và thử LAN hai/ba máy.
