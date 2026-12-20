LAN TRANSFER PRO – NHÓM 6 – HUTECH
Môn Lập trình mạng máy tính. Bản phát hành CK07.3.

1. Giải nén toàn bộ ZIP vào thư mục cá nhân có quyền ghi.
2. Nhấp START.bat, chọn A/B/R hoặc chạy ba vai trò trên một laptop.
3. Chờ trình duyệt tự mở; xem HUONG_DAN_NHANH.html để ghép nối/chia sẻ.
4. Kết thúc: STOP.bat. Đóng launcher không dừng các node đang được giám sát.

Không cần Java, Maven, NetBeans hoặc Internet. Windows x64, runtime Java21 tích hợp.
Mỗi bản sạch tự tạo danh tính/khóa riêng. Không gửi data của máy đã chạy.
Quản trị: localhost8081/8082/8083. Peer: HTTPS/mTLS18081/18082/18083.
Ghép nối:28081/28082/28083. UDP cùng cổng peer. Không mở quản trị ra LAN.
A/B/R đều có thể chia sẻ và nhận; các tên vai trò phục vụ demo.

Tệp nhận: data/<vai trò>/downloads. Checkpoint: data/<vai trò>/transfers.
Lịch sử: transfers.db; Replay:session-replay.db. Khóa/trust:data/<vai trò>/security.
Metadata SQLite chưa mã hóa ứng dụng; bảo vệ thư mục bằng quyền Windows.
Không tắt Firewall, không bỏ kiểm tra TLS, không sao chép khóa cho nhiều máy.
Không xóa data khi nâng cấp. Chỉ gửi ZIP sạch chính thức cho thành viên.
Script riêng từng node và HTTP học tập nằm trong scripts (dành cho thao tác nâng cao).

Phạm vi nghiệm thu của bản phát hành: xem báo cáo CK07.3 kèm bàn giao.
LAN vật lý/NetBeans F6 GUI cần nghiệm thu CK07.4, không đồng nghĩa với loopback.

CK07.3.1 – Điều hướng sidebar
11 chức năng được xếp trong 5 nhóm. Bấm tiêu đề có mũi tên để đóng/mở nhóm; có thể mở nhiều nhóm. Bấm Thu gọn để chỉ hiện biểu tượng, rê chuột xem tên chức năng. Lựa chọn được lưu trên trình duyệt. Tab/Enter hoặc phím mũi tên điều khiển menu; Home/End đến đầu/cuối, trái/phải đóng/mở nhóm. Khi thiếu chiều cao, cuộn riêng vùng menu; logo và trạng thái kết nối luôn ở vị trí cố định. Chuyển trang không dừng phiên truyền.
