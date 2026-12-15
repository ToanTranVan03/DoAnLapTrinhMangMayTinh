> V3 sau nghiệm thu đã cập nhật 342 assertion và phép đo loopback mới. Bản cũ giữ trong archive/V3_truoc_nghiem_thu/. Xem [đánh giá 22 slide](../DANH_GIA_22_SLIDE_V3.md) và [mục lục tài liệu](../README.md). Slide 5 và 17 đã có ảnh ứng dụng thật.

# Slide giữa kỳ hiện hành
Dùng **V3 gồm 22 slide**, nội dung theo mã hiện tại và trọng tâm ghi âm.
- BAO_CAO_GIUA_KY_V3.pptx mở bằng PowerPoint, F5 trình chiếu.
- BAO_CAO_GIUA_KY_V3.html mở offline, phím trái/phải chuyển trang, N ghi chú, F toàn màn hình.
- NOI_DUNG_SLIDE_V3.md chứa nội dung, KICH_BAN_THUYET_TRINH_V3.md chứa lời hướng dẫn.
- Sơ đồ SVG nằm trong ../diagrams, có thể chèn vào PowerPoint.
Phân công và timeline là đề xuất. Chưa xác nhận LAN nhiều máy hoặc packet capture. V1/V2 giữ nguyên để đối chiếu lịch sử, có thông tin lỗi thời và không dùng làm bản báo cáo hiện tại.

## Ghi chú các phiên bản cũ
# Slide giữa kỳ

**Mốc benchmark/quản lý chia sẻ:** mã có 262 assertion và công cụ đo nhiều lượt A/B/A+B. Bộ PPTX/HTML V2 chưa cập nhật; bổ sung nội dung theo DO_LAN_VA_QUAN_LY_CHIA_SE.md trước khi trình bày.

**Mã nguồn sau đợt tối ưu:** 203 assertion, có rarest-first, giới hạn download tổng, thống kê qua lần chạy và collector JSON/CSV. PPTX/HTML V2 chưa cập nhật các phần này; dùng TOI_UU_VA_MINH_CHUNG.md để bổ sung khi trình bày.

**Lưu ý cập nhật mã 13/12/2026:** PPTX/HTML V2 là bản trước HTTPS/mTLS và hủy/xóa phiên. Mã mới đã đạt 137 assertion; khi dùng V2 cần bổ sung trạng thái trong [TRIEN_KHAI_TIEP.md](../TRIEN_KHAI_TIEP.md). Các con số 90 và phần TLS chưa làm trong slide mô tả phiên bản cũ.

**Bản V2 trước đợt triển khai HTTPS:** `BAO_CAO_GIUA_KY_V2.pptx` (18 trang), `BAO_CAO_GIUA_KY_V2.html` và `NOI_DUNG_SLIDE_V2.md`. Bản này bổ sung UDP discovery, chia sẻ chunk đang tải, auto-seed, dọn khối và kết quả 90 assertion. Các file không có hậu tố V2 bên dưới được giữ làm phiên bản trước.

- `BAO_CAO_GIUA_KY.pptx`: 18 slide có thể chỉnh sửa, kèm ghi chú thuyết trình. Mở bằng PowerPoint và nhấn F5 để trình chiếu.
- `BAO_CAO_GIUA_KY.html`: bản offline, mở trực tiếp bằng trình duyệt. Dùng phím trái/phải để chuyển trang, **F** để toàn màn hình, **N** để hiện ghi chú. Có thể in ra PDF bằng chức năng Print của trình duyệt.
- `NOI_DUNG_SLIDE.md`: toàn bộ nội dung và ghi chú để nhóm rà soát, chỉnh sửa.

Phân công và timeline là đề xuất. Trước buổi báo cáo, nhóm điều chỉnh theo lịch và đóng góp thực tế. Cụm “phát thảo AI” giữ theo Excel, nội dung chuẩn bị bao gồm cả phác thảo UI/kiến trúc và AI hỗ trợ phát triển. Demo hiện tại dùng HTTP; slide HTTPS mô tả kiến thức và hướng mở rộng.

Hồ sơ bổ sung để luyện trình bày: [báo cáo tổng hợp](../BAO_CAO_GIUA_KY.md), [minh chứng đo thực tế](../MINH_CHUNG_THUC_NGHIEM.md), [phiếu kiểm thử LAN](../PHIEU_KIEM_THU_LAN.md). Demo ba node chuẩn bị bằng `demo.ps1` ở thư mục project, có phím A/B/R để tắt/mở lại từng node và Q để kết thúc.
