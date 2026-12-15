# 16 · Kiểm tra 17 khung hình Wireshark

15/12/2026 · [Trạng thái chung](../../PROJECT_STATUS.md)

## Mục tiêu và công việc

Đọc lại nhật ký, hai hướng dẫn và sáu capture được chọn. Tạo script mở từng tệp bằng tên, bộ lọc và frame đích.

## Kết quả kiểm tra và số liệu

TShark kiểm tra 17/17 bộ lọc và frame đích, xác minh SHA-256 từng bản thu. Không thu mới.

## Vấn đề, cách xử lý và giới hạn

Windows không kết nối được dịch vụ điều khiển giao diện sau khi thử lại. Sửa lỗi PowerShell làm mất dấu ngoặc kép của URI ở mục 7. Chưa xác nhận hiển thị GUI. 0/17 ảnh, chưa thể kiểm ảnh trùng hoặc trắng.

## Thao tác thủ công và bước tiếp theo

Chạy script từng mục, mở cây trường, kiểm tra frame và chụp ảnh theo danh sách. Tiếp tục demo NetBeans.

## Tệp và minh chứng

[Script](../../open-wireshark-demo.ps1) · [Checklist, lời thoại và bộ lọc](../wireshark/CHECKLIST_17_ANH.md)
