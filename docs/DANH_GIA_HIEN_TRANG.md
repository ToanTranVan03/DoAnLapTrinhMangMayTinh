> Bản nghiệm thu mới đạt 342 assertion, có thống kê tích lũy và Word V3 kiểm tra cấu trúc. Các kết quả 282/329 bên dưới là mốc trước. Xem [nghiệm thu hiện hành](NGHIEM_THU_DO_AN_GIUA_KY.md).

# Đánh giá hiện trạng và ưu tiên
Rà soát 15/12/2026. P0 cho tính đúng và nội dung báo cáo, P1 cho quan sát/minh chứng, P2 cho cuối kỳ.
| Phân loại | Hiện trạng | Ưu tiên |
|---|---|---|
| Đã có | HTTP/TCP, UDP, manifest/hash, đa nguồn, failover, WAITING, resume, restart, chia sẻ lại, TLS/mTLS | P0 kiểm thử hồi quy |
| Có hạn chế | Discovery cùng subnet, 16 nguồn, 4 phiên, 4 worker, rarest-first cục bộ | P1 giải thích và có nhập URL |
| Cần cải thiện giữa kỳ | Quan sát khối và nguồn, log, sơ đồ và giải thích code | P1 đã bổ sung |
| Tài liệu lệch mã | V2 ghi 90 assertion và TLS chưa triển khai | P0 tạo V3, giữ bản cũ |
| Đã có nội dung đáp ứng | Tên, thành viên, lý do, chức năng, công nghệ, luồng dữ liệu và HTTPS | P0 tập hợp báo cáo/V3 |
| Cần xác nhận | Phân công, đóng góp, timeline, lịch báo cáo | P0 giữ nhãn đề xuất |
| Chưa thực hiện | Wireshark tại máy này, LAN nhiều máy vật lý | P1 hướng dẫn và biểu mẫu |
| Dành cuối kỳ | Đo LAN, tối ưu sau đo, quota, bảo mật khi mở ngoài LAN, lịch sử nguồn từng chunk | P2 |
Ban đầu 262 assertion, sau sửa 282 assertion, đều đạt. Assertion là điều kiện kiểm tra, không phải số tình huống hay số máy. Không biến lựa chọn tính năng thành yêu cầu bắt buộc của giảng viên.
