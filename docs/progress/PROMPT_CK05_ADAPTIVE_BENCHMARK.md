# CK05 — Adaptive, cân bằng tải và benchmark

Ngày 18/12/2026. Mục tiêu: sửa hiển thị CK04, lập lịch nguồn thích nghi, giới hạn streaming, kiểm chứng công bằng.

Đã lập trình/tích hợp và kiểm thử; không có nghiệm thu F6 GUI/LAN vật lý. Chi tiết công việc, tệp thay đổi, số liệu, minh chứng, sự cố/cách khắc phục, hạn chế và bước tiếp nằm [báo cáo CK05](../../CUOI_KY/CK05/BAO_CAO_CK05.md).

| Nhóm | Kết quả | Phạm vi |
|---|---:|---|
| Java (526 cũ +57 CK05) | 583/583 | build.ps1 trước TLS:578; Maven cuối583 |
| CK02 tích hợp | 3 nhóm PASS | CK02 LIVE PASS sources {'http://127.0.0.1:51998': 6, 'http://127.0.0.1:51999': 6} restored 4 sha256 f5bea278349fe4a2122fc9033bc16a747b5103e3f7402fb7be9bf3d218ceccf1 |
| Core CK04 | 66 PASS | 3 JVM, queue/history/crash/SQLite/browser |
| UI CK05 (giữ9 kiểm tra cũ) | 22 PASS | sáng/tối,1366/1920,FAILED,history,benchmark thật,console |
| mTLS/runtime | 8 PASS | thu hồi giữa2file, recovery khối thiếu, integrity |
| CK03.2 tương thích | 51 PASS | J-PAKE,TTL/lock thật,TLS1.3,UDP,HTTP |
| Nguồn mTLS bị kill/trở lại | 5 PASS | tự tải tiếp không reset quyền/không downgrade |
| Cửa sổ băng thông | 118 PASS | không cộng lẫn với assertions Java |
| Benchmark bản cuối | 150/150 | B01–B10 ×3 thuật toán ×5; thêm3 warmup |

Không áp dụng: commit/push, đóng gói Portable/Office, CK06. Sao lưu tối thiểu và dọn dữ liệu riêng đã thực hiện, source/Git/FINAL giữ nguyên.
