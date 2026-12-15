# Kịch bản chỉ vào từng ảnh

Mở [hướng dẫn chọn frame](HUONG_DAN_CHUP_MINH_CHUNG.md) theo cùng số thứ tự. Mở sẵn chunks.csv và timeline.csv.

“Nhóm em chạy ba tiến trình thật trên một laptop. Em sẽ dùng các gói loopback để chỉ ra dữ liệu đi qua mạng thế nào, sau đó dùng kết quả của máy nhận để kiểm tra dữ liệu đã được lưu đúng hay chưa.”

### 01. Tìm node

*Chỉ vào U, frame 1–6.* “Hai yêu cầu mang cùng nonce, hai instance trả lời. Các phản hồi lặp không làm tăng số nguồn.”

### 02. Bắt tay

*Chỉ vào M, frame 1–4 · stream 0.* “Ba bước SYN, SYN-ACK, ACK hoàn tất trong 52,7 µs trước GET đầu tiên.”

### 03. Danh sách tệp

*Chỉ vào M, frame 4, 8 · stream 0.* “R đọc ID trước khi lấy mô tả tệp.”

### 04. Manifest

*Chỉ vào M, frame 10, 14 · stream 0.* “Manifest 885 byte mô tả 12 khối và hash dùng kiểm tra.”

### 05. Khối sẵn có

*Chỉ vào M, frame 37, 43 · stream 0.* “R hỏi bitmap của A để chọn khối theo rarest-first.”

### 06. Ghép chunk

*Chỉ vào M, frame 50, 204 · stream 0.* “Một khối 1 MiB đi qua 26 đoạn trong bản thu này.”

### 07. Hai nguồn

*Chỉ vào M, frame 50 A · stream 0, 61 B · stream 3.* “Hai cổng đích cấp các khối khác nhau. Đối chiếu phản hồi 204 và 154 với bảng hash.”

### 08. Đổi nguồn

*Chỉ vào F, frame 195/196 · 3/0, 256/257 · 4, 275/276 · 5, 287/357 · 7.* “A bị ngắt. Nhật ký nối lỗi khối 5 với GET thành công từ B.”

### 09. Chờ và thử lại

*Chỉ vào F, frame 368–369 · 8, 372–373 · 10, 386–389 · 17/18.* “Cả hai cổng từ chối kết nối. Hai nhóm thử cách nhau khoảng 2 giây, khớp log WAITING.”

### 10. B trở lại

*Chỉ vào F, frame 424, 551 · stream 30.* “Khối 8 từ B được giữ trong checkpoint, tiến độ tăng lên 7/12.”

### 11. Sau restart

*Chỉ vào F, frame 594 · 31, 596 · 33, 676 và 758/794 · 35, 678 · 36.* “R chỉ yêu cầu năm khối 9, 7, 6, 10, 11 sau Resume. Đối chiếu timeline và SHA-256 cuối.”

“Kết quả đầu là 6 khối mỗi nguồn. Khi chủ động ngắt, A đóng góp 2 khối và B đóng góp 10 khối. Máy nhận vẫn ghép đúng tệp. Điều này kiểm chứng khả năng phục hồi trong kịch bản đã thử. Nhóm em còn phải thử trên ba máy để đánh giá Wi-Fi và độ trễ LAN.”
