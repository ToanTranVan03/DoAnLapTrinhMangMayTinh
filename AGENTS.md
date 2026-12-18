# Quy ước làm việc trong repository

- Khi hoàn thành một giai đoạn, ghi kết quả kỹ thuật vào docs/progress/ và cập nhật PROJECT_STATUS.md ở gốc. Dùng tên PROMPT_<số>_<chủ đề>.md theo thứ tự đã thực hiện. Không tạo báo cáo kết quả cho việc chưa làm.
- Ghi ngày, mục tiêu, công việc, tệp thay đổi, kiểm thử, số liệu, minh chứng, vấn đề, cách khắc phục, hạn chế, phần cần tự kiểm tra, bước tiếp và liên kết tương đối đến mã hoặc tài liệu. Ghi rõ khi một mục không áp dụng.
- Phân biệt triển khai, kiểm thử tự động, quan sát trực tiếp và phần chưa xác minh. Phân biệt CLI với IDE, loopback với LAN vật lý. Giữ số liệu bất lợi và giải thích phạm vi. Nếu yêu cầu chỉ đọc, không ghi tệp.
- Chỉ lưu tổng hợp kỹ thuật. Không lưu hội thoại riêng, thông tin cá nhân thừa, khóa, mật khẩu, token, kho chứng thư, bản ghi âm, capture thô, dữ liệu thử hoặc build vào Git. Kiểm tra diff và tệp đã stage trước khi công khai.
- Không tự động push. Chỉ push khi người dùng yêu cầu hoặc cho phép trong lần làm việc tương ứng. Không force push. Xác minh hash remote sau khi push.
- Tóm tắt trong chat bằng tiếng Việt, tối đa khoảng 15 dòng. Nêu kết quả, hạn chế, link repository, commit và PROJECT_STATUS.md nếu đã push, cùng bước tiếp theo. Đặt chi tiết trong tài liệu.
- Viết tiêu đề và phần mô tả commit bằng tiếng Việt có dấu, ngắn gọn, nêu rõ thay đổi chính. Giữ nguyên tên tệp và định danh kỹ thuật khi cần.

## Phát triển cuối kỳ sau hợp nhất

Dùng duy nhất D:\DoAnLapTrinhMang trên nhánh feature/final-project cho CK03–CK08. Hồ sơ cuối kỳ lưu trong CUOI_KY. Thư mục Final cũ chỉ giữ để đối chiếu. Mọi triển khai tiếp theo thực hiện tại project gốc.

## Tiết kiệm dung lượng

Chỉ dùng project gốc, ưu tiên Git và backup phần thay đổi. Không sao lưu toàn project mỗi prompt. Dọn dữ liệu kiểm thử sau hoàn tất, hạn chế nhân bản tệp lớn, chỉ tạo ZIP/Portable khi thực sự cần. Giữ minh chứng kỹ thuật cần thiết trước khi dọn.
