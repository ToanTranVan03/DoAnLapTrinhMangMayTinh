# Mức sẵn sàng báo cáo ngày 17/12/2026

**Sẵn sàng demo trên một máy Windows.** Nên dùng F6 làm phần chính và lệnh quick làm phương án dự phòng. Không cam kết tốc độ mạng thực tế.

## Bằng chứng đã có

- Người dùng trực tiếp xác nhận [F6 trên NetBeans 22](THUC_NGHIEM_NETBEANS_F6.md) với 128 MiB. Mở lại R giữ 116 khối, B cấp 12 khối còn thiếu. Đây là lần thử trước, tách khỏi CLI 8 MiB.
- [25 kịch bản](BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) đều đạt. Đã kiểm tra đồng thời 10 JVM, phục hồi, sửa khối từ bản sao, truyền HTTPS có mTLS, thử thiếu chứng thư và 352 phép hồi quy. Không phát hiện lỗi sản phẩm mới cần sửa Java.
- [So sánh](THONG_KE_THUAT_TOAN.csv) cho thấy RF tránh yêu cầu sai nguồn khi có khối hiếm. Không đủ mẫu để khẳng định luôn nhanh hơn. Ba lượt thăm dò lệch mốc ngắt được giữ trong bộ sáu lượt pilot.

## Rủi ro khi đứng lớp

| Hiện tượng | Hành động |
|---|---|
| R báo hoàn tất ngay | ID đã có tệp hợp lệ. Chọn dữ liệu mới có nội dung khác hoặc chạy quick. Đổi tên không đổi SHA-256. Không xóa phiên 128 MiB. |
| R chờ hoặc tạm dừng | WAITING cho phép thử lại tự động. Sau khi mở lại R ở PAUSED, bật nguồn rồi nhấn Tiếp tục. |
| Tổng nguồn vượt số khối | Kiểm tra có khối hỏng bị tải lại. Bộ đếm nguồn cộng lịch sử nhận hợp lệ, còn tiến độ đếm khối duy nhất. |
| Nhiều yêu cầu lỗi khi tắt nguồn | Trình bày cả số lỗi, retry và hash. Yêu cầu thất bại không đồng nghĩa tệp cuối sai. |
| Thiếu thời gian hoặc máy thiếu RAM | Chạy quick, dùng bảng T08 và ảnh F6 đã lưu. Không chạy bộ đầy đủ trước lớp. |

## Việc cần làm trước giờ báo cáo

- [ ] Thử máy chiếu, độ phân giải, chữ và hiệu ứng PowerPoint V9. Giữ bản PDF ngoại tuyến.
- [ ] Tổng duyệt bốn người, bấm giờ chuyển lời và demo. Kiểm tra đúng ID và cổng trước khi bắt đầu.
- [ ] Nếu mượn được máy, làm theo [hướng dẫn LAN](HUONG_DAN_DEMO_LAN_NHIEU_MAY.md) và lưu số liệu riêng. Chưa xác nhận broadcast qua Wi-Fi hoặc mạng ảo độc lập.
- [ ] Nếu không có máy thứ hai, giới thiệu rõ thử nghiệm nhiều tiến trình qua loopback. Không thay đổi mạng hệ thống chỉ để minh họa.
