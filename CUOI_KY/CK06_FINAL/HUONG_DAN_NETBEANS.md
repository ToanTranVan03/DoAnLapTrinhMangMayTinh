# Build và chạy từ source
Ngày 18/12/2026. Java21+ và Maven; đo CLI bằng JDK22. Không cần Node/Python để chạy ứng dụng Java. Dependency Bouncy Castle và SQLite do Maven tải, không phụ thuộc bản dựng riêng trong .build.

~~~powershell
mvn clean package
java -jar target/lan-transfer.jar --bind 127.0.0.1 --port 8081 --data data-A
~~~
Mở terminal khác choB:8082/data-B vàR:8083/data-R. Quản trị tại localhost tương ứng. Source A/B chọn cùng tệp trên máy, công bố chủ động; R nhập hai endpoint, tìm tệp và tải. Clone không chứa dữ liệu mẫu cá nhân, checkpoint, khóa hoặc portable. Maven clean cấu hình chỉ dọn compiled outputs/JAR/lib, không xóa fixture hoặc dữ liệu lạ trong target; dependency được tái tạo ở package.

NetBeans: File → Open Project → gốc repo → chọn JDK21+ và UTF-8 → Clean and Build. Chọn RunSourceA/F6, RunSourceB/F6, RunReceiverR/F6 lần lượt, giữ node trước chạy. Tên profile không khoảng trắng; cấu hình ở pom.xml và nbactions.xml, main vn.doan.laptrinhmang.Main. Working directory gốc, data-netbeans-A/B/R riêng. Đã đối chiếu cấu hình và kiểm CLI; chưa chứng nhận thao tác F6 GUI.

Chế độ bảo mật riêng: thêm --auto-secure true, dùng data root riêng. Với admin8081/8082/8083, peer HTTPS/UDP là18081/18082/18083 và J-PAKE bootstrap28081/28082/28083. Mỗi máy tự tạo danh tính, đối chiếu mã hai bên; không sao chép khóa chung. Trong UI nhập endpoint HTTPS của nguồn. Không chạy hai chế độ trùng cổng. CLI mặc định nếu không truyền bind có thể nghe0.0.0.0; lệnh học tập ở đây luôn bind127.0.0.1.

Nhiều laptop dùng IP LAN nguồn, không dùng localhost Receiver để gọi máy khác. Quản trị vẫn trên máy cục bộ. Chỉ mạng Private tin cậy; không tự tắt Firewall/Defender. Rule mạng tối thiểu do người dùng tự quyết định; Wi-Fi isolation cần mạng khác hoặc nhập IP thủ công. CK06-FINAL chưa nghiệm thu LAN vật lý.

Kiểm thử mở rộng: Python3.13 (môi trường đã đo), Node20+, Chrome và dependency scripts/requirements-ck06.txt. Chạy python scripts/ck06_final_regression.py; runner này không tạo video. Script benchmark dùng --tag và --pairs20, kết quả trong CUOI_KY/CK06_FINAL/evidence (local). Các harness lịch sử có chức năng media không thuộc quy trình CK06-FINAL/CK07; không chạy để sản xuất video. CK08 mới xử lý video chính thức.
