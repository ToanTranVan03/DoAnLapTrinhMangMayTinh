> Cập nhật hiện hành 15/12/2026. Bộ mới đạt 282 assertion, dashboard mạng và slide V3 đã có. Các số kiểm tra trong nội dung dưới ghi theo giai đoạn lịch sử. Xem [tổng kết hiện hành](TONG_KET_HOAN_THIEN_GIUA_KY.md).

# Minh chứng truyền tệp cho báo cáo giữa kỳ

Thời điểm chạy: 2026-12-13T00:44:03.830750500+07:00[Asia/Ho_Chi_Minh].

Môi trường: Windows 10, Java 21.0.7. HTTP loopback 127.0.0.1, các node trong cùng JVM.

Tệp mẫu sinh tự động: 16 MiB + 17 byte, 17 khối. Kiểm tra SHA-256 toàn tệp nhận so với bản gốc.

| Trường hợp | Byte | Giây | MiB/s | Khối từ A | Khối từ B | Hash |
|---|---:|---:|---:|---:|---:|---|
| single-source | 16777233 | 1.346 | 11.89 | 17 | 0 | Khớp |
| two-sources | 16777233 | 1.131 | 14.15 | 9 | 8 | Khớp |

SHA-256 chung: `54a48cf30280ded7c75a7da13cf5db2160045e98ae863ffbd7404ed36163a0ff`.

Thời gian tính từ yêu cầu bắt đầu tải đến khi API xác nhận COMPLETED, bao gồm ghi khối, ghép và xác minh hash. Không bao gồm chuẩn bị tệp và công bố nguồn.

**Giới hạn:** mỗi trường hợp chạy một lần, một nguồn chạy trước hai nguồn, có ảnh hưởng cache/khởi động JVM. Đây là minh chứng chức năng đo trên máy hiện tại, không phải benchmark LAN thật hoặc bằng chứng hai nguồn luôn nhanh hơn. Không suy ra tốc độ mạng Wi-Fi từ bảng này.

Dữ liệu gốc và JSON trạng thái: `D:\DoAnLapTrinhMang\target\midterm-evidence-1767924813922477049`.

Chạy lại: `powershell -NoProfile -ExecutionPolicy Bypass -File midterm-check.ps1`.
Các tình huống mất nguồn, khối sai và khởi động lại được kiểm tra riêng bằng 35 kiểm tra tích hợp, xem KET_QUA_KIEM_THU.md.
