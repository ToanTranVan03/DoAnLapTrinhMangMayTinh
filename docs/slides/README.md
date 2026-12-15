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
