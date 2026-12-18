# Kiểm toán và chốt CK06
Ngày 18/12/2026 — LAN Transfer Pro – Nhóm 6 – HUTECH.

Đã rà soát Dashboard/SSE có token và Origin, Network Animation, 12 Protocol Lab, SQLite Recording/Replay, Guided 20 chương và Presentation Mode. Giữ các giao thức UDP/TCP/HTTP/HTTPS/TLS1.3/mTLS, J-PAKE, SHA-256, manifest/availability, các thuật toán và recovery. Live/Replay dùng dữ liệu thực; Lab/Guided có nhãn giáo dục. TCP ba thông điệp; danh tính nguồn bền vững khác instance sau restart. Không thiết kế lại giao diện đã duyệt.

Tối ưu SessionArchive: tái sử dụng một JDBC connection do hàng đợi ghi đơn luồng sở hữu, vẫn commit từng frame với synchronous FULL. Rollback khi lỗi, đóng connection khi worker kết thúc. Không batching mất tính bền, không hạ xác thực, không tăng hạn mức bỏ sự kiện. Health bổ sung số lần mở connection và số commit; thêm 10 assertions kiểm chứng kết nối, rollback và phục hồi sau lỗi.

Benchmark 20 cặp mỗi pha và 3 cặp warm-up, thứ tự ON/OFF đảo xen kẽ: overhead median theo từng cặp từ +5,28% xuống +3,32%. Khoảng tin cậy pha tối ưu chứa 0%; không kết luận zero overhead hoặc lợi ích tốc độ có ý nghĩa thống kê. Thời gian stop + đọc lại archive median từ 120,7 xuống 16,0 ms; CPU đo không cải thiện. 92 đầu ra gồm warm-up đều SHA-256 khớp, lostEvents=0. HTTP loopback, không đại diện LAN vật lý/mTLS. [Số liệu đầy đủ](HIEU_NANG_RECORDING.md).

[Kiểm thử](KIEM_THU.md) ghi đầy đủ 646 Java và các bộ trình duyệt/API, kể cả timeout lần đầu rồi chạy lại đạt. [Kiến trúc](KIEN_TRUC_CK06.md), [NetBeans](HUONG_DAN_NETBEANS.md), [giới hạn và cổng nghiệm thu CK07](GIOI_HAN_VA_CK07.md). Các harness lịch sử là phụ thuộc tái tạo; quy trình FINAL chỉ chạy chức năng, không xuất media.

Chỉ commit source, tài nguyên UI, kiểm thử, cấu hình, script tái tạo và tài liệu kỹ thuật. Dữ liệu runtime, video cũ, hồ sơ giữa kỳ, dữ liệu riêng và thay đổi dọn dẹp ngoài CK06 giữ cục bộ. Không thay đổi main, tag giữa kỳ, FINAL_V4; không triển khai CK07, không tạo ZIP/Portable. Danh sách công khai: [tệp commit](DANH_SACH_COMMIT.md).

Yêu cầu xuyên suốt CK06-FINAL/CK07: không video mới, preview, giọng đọc, kịch bản video hay render animation ra video; chỉ chuyển động trong ứng dụng và ảnh cần thiết. Giữ minh chứng cũ, ưu tiên dung lượng. Sản xuất video chính thức ở CK08.

Dung lượng ổ D: trước 16.260 GiB, sau dọn 16.158 GiB. Đã xóa 34 thư mục kiểm thử mới và JAR baseline tạm (~1,65 GiB dung lượng logic; có hardlink). Số trống toàn ổ còn chịu tác động build/cache và tiến trình khác; không coi chênh lệch toàn ổ là lượng dọn riêng. Giữ nguyên thư mục target có từ trước, JAR mới và minh chứng.
