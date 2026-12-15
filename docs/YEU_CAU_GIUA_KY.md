# Đối chiếu yêu cầu từ Excel

Nguồn đã đọc: `detaidoanlaptrinhmang.xlsx`, cả hai sheet. Không chỉnh sửa file nguồn.

## Thông tin xác định được

`Trang tính1!A2:A5` gộp: Nhóm 1. `B2:B5`: Trần Văn Toàn, Dương Gia Huy, Nguyễn Chí Tú, Nguyễn Dương Trường Vũ. `C2:C5` gộp: **Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối**. `B6`: tổng 4 thành viên.

Nội dung ô `Trang tính1!D1`:

> Giữa kỳ làm slide: tên đề tài, lý do chọn đề tài, thành viên, phân công việc, timeline, phát thảo AI, chức năng, công nghệ, kỹ thuật, giao thức mạng, web : protocol, https: cơ chế hoạt động, luồng dữ liệu, ...

Đây là nội dung yêu cầu của học phần được dùng theo yêu cầu người dùng. Không suy diễn dấu “...” thành các tính năng bắt buộc chưa được nêu.

## Sản phẩm tương ứng

| Nội dung ở D1 | Nội dung chuẩn bị |
|---|---|
| Tên đề tài | Giữ nguyên tên đề tài trong README và slide mở đầu |
| Lý do chọn | Khó khăn khi truyền một nguồn, mất kết nối, nhu cầu truyền trong LAN |
| Thành viên | Đúng bốn tên trong B2:B5 |
| Phân công việc | Bảng phân công **đề xuất**, không khẳng định nhóm đã thống nhất hoặc thực hiện |
| Timeline | Kế hoạch tương đối 6 tuần, không tự đặt ngày báo cáo |
| “phát thảo AI” | Đối chiếu ghi âm 15/12/2026, khoảng 00:04–00:19: có thể dùng AI hỗ trợ phần giao diện khi chưa có sản phẩm cuối cùng. Chuẩn bị phác thảo UI/chức năng; không coi AI là tính năng bắt buộc của hệ thống truyền tệp. Xem DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md |
| Chức năng | Chia sẻ, danh mục nguồn, tải đa nguồn, xác minh, phục hồi, trạng thái và log |
| Công nghệ | Java 21+, HttpServer, HTTP client JDK, tệp trạng thái, HTML/CSS/JS |
| Kỹ thuật | Chunking 1 MiB, 4 worker, phân bổ vòng tròn, timeout/failover, checkpoint, SHA-256 |
| Giao thức mạng/web | HTTP/1.1 trên TCP/IP, request/response, endpoint và mã trạng thái |
| HTTPS, cơ chế hoạt động | Giải thích HTTP qua TLS, chứng thư và bắt tay. Nêu rõ chế độ demo thực tế: mặc định HTTP, có thể bật HTTPS/TLS theo cấu hình |
| Luồng dữ liệu | Phát hiện danh mục, lấy manifest, yêu cầu khối, lưu, ghép, kiểm tra |

## Tiêu chí đánh giá ở sheet 2

`Trang tính2!A1`: nội dung trình bày **50%**. `B1`: trình bày và trả lời câu hỏi **30%**. `C1`: làm việc nhóm **20%**. Vì vậy bổ sung kịch bản thuyết trình, câu hỏi kỹ thuật và điểm bàn giao giữa thành viên. Excel không có yêu cầu ngôn ngữ lập trình hay hạn nộp cụ thể; giữ Java theo project đang mở.

Các nội dung thiết kế, thông số 1 MiB/4 worker, phân công và lịch 6 tuần là lựa chọn triển khai/đề xuất, không phải trích từ Excel.

## Bổ sung sau lần rà soát giữa kỳ

- `BAO_CAO_GIUA_KY.md`: bản báo cáo tổng hợp từng mục D1, ví dụ HTTP, sơ đồ bắt tay TLS và bảng xác định rõ phần đã có/chưa xác nhận.
- `demo.ps1`: chuẩn bị tệp và chạy 3 node bằng một lệnh, hỗ trợ tắt/mở lại nguồn hoặc máy nhận trong cùng session.
- `midterm-check.ps1`: chạy lại kiểm thử và sinh `MINH_CHUNG_THUC_NGHIEM.md`/CSV từ phép đo thật trên loopback.
- Các công cụ nằm ngoài mã nguồn ứng dụng chính, giữ cấu trúc Maven và cấu hình NetBeans/VS Code hiện có.

## Đối chiếu bổ sung từ ghi âm 15/12/2026

Phần đầu nhấn mạnh giải thích công nghệ/giao thức, cơ chế và vị trí áp dụng vào đồ án; không chỉ liệt kê tính năng. Nội dung tóm tắt, mốc thời gian và các câu chưa rõ ở [bảng đối chiếu ghi âm](DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md). Không dùng các đoạn ngày/tháng nhận dạng chưa chắc để đặt lịch báo cáo.

## Bộ hồ sơ hiện hành

Báo cáo và slide V3 đối chiếu cơ chế/code, dashboard và bộ 282 assertion. Xem [tổng kết](TONG_KET_HOAN_THIEN_GIUA_KY.md), [kiến thức mạng](KIEN_THUC_LAP_TRINH_MANG.md), [sơ đồ](SO_DO_HE_THONG.md), [phản biện](CAU_HOI_PHAN_BIEN.md). Phân công/timeline giữ trạng thái đề xuất.
