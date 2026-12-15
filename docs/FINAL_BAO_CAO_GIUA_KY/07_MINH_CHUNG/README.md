# Tra cứu minh chứng theo câu hỏi

| Câu hỏi | Mở ở đâu | Cách đọc |
|---|---|---|
| Dò máy và truyền khối | [17 vị trí Wireshark](../../wireshark/CHECKLIST_17_ANH.md) và [báo cáo mạng](../../wireshark/BAO_CAO_THUC_NGHIEM.md) | Báo cáo trang 31–39. B01 gồm ảnh hỏi và ảnh đáp UDP. Tách các lượt U, M và F. |
| Có thật sự phục hồi 116 khối không | [Sáu ảnh F6](../../THUC_NGHIEM_NETBEANS_F6.md) · [SHA-256](../../SHA256_NETBEANS_F6.csv) | Đọc 05, 06, 01, 02, 03, 04. Ảnh 02 là lần mở lại đầu, JSON cục bộ thuộc lần mở sau khi đã xong. |
| Năm nguồn gửi cho ai | [Ma trận](../../MA_TRAN_NHIEU_NODE.csv) · [Kết quả từng R](../../KET_QUA_KIEM_THU_NHIEU_NODE.csv) | Chọn T08. 25 là đỉnh số kết nối TCP lấy mẫu, không phải 25 nguồn. |
| R có nhận lại khối hỏng không | [Dòng thời gian](../../PHUC_HOI_NHIEU_NODE.csv) | T20 và T21 có can thiệp trên bản sao. Đối chiếu after, validDisk, retained và left. |
| Có bằng chứng chọn khối hiếm không | [Thứ tự yêu cầu](../../SO_SANH_THUAT_TOAN.csv) · [Thống kê](../../THONG_KE_THUAT_TOAN.csv) | Lọc series = main, case = partial. Đọc bốn chỉ số đầu trong requests. Giữ pilot riêng. |
| HTTP và mTLS có hoạt động không | [Khung gói](../../KHUNG_GOI_NHIEU_NODE.csv) · [Giao thức](../../GIAO_THUC_NHIEU_NODE.csv) | 7–9 là bắt tay TCP. 10/14, 23/27, 36/40, 49/53 là HTTP. TLS kiểm tra riêng. |
| Xem biểu đồ | [Năm biểu đồ và phân tích](../../BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) | Chỉ dùng kết quả trên một máy Windows. |

Tệp gốc được giữ tại vị trí cũ. Tại máy, JSON nằm trong evidence/netbeans-f6. Không trình chiếu toàn bộ JSON hoặc chia sẻ capture, đường dẫn cá nhân và kho khóa.
