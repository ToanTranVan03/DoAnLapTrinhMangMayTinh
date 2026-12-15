# Ảnh chụp ứng dụng thật

15/12/2026. Edge headless qua Playwright, node Java thật trên cùng máy. Ảnh toàn viewport hoặc crop phần tử DOM, không mockup. 01/07:1366×768; 01b/07b:1920×1080. Ảnh crop có thể cao hơn viewport.

- [01-tong-quan-node-r-1366.png](01-tong-quan-node-r-1366.png)
- [01b-tong-quan-1920.png](01b-tong-quan-1920.png)
- [02-dashboard-mang.png](02-dashboard-mang.png)
**Lưu ý khi đánh giá:** 23 tệp PNG có 22 nội dung khác nhau. Hai tệp 03 và 03b trùng SHA-256. Không dùng cặp này để chứng minh hai nguồn độc lập. Xem [bảng đóng góp theo khối](../../wireshark/chunks.csv) để kiểm tra hai cổng nguồn.

- [03-cong-bo-tep-node-a.png](03-cong-bo-tep-node-a.png)
- [03a-tep-da-cong-bo.png](03a-tep-da-cong-bo.png)
- [03b-cong-bo-tep-node-b.png](03b-cong-bo-tep-node-b.png)
- [04-tim-node-udp.png](04-tim-node-udp.png)
- [04a-ket-qua-udp.png](04a-ket-qua-udp.png)
- [05-danh-sach-nguon.png](05-danh-sach-nguon.png)
- [06-danh-sach-tep.png](06-danh-sach-tep.png)
- [07-dang-tai-hai-nguon.png](07-dang-tai-hai-nguon.png)
- [07b-dang-tai-1920.png](07b-dang-tai-1920.png)
- [08-truc-quan-chunk.png](08-truc-quan-chunk.png)
- [09-dong-gop-tung-nguon.png](09-dong-gop-tung-nguon.png)
- [10-nhat-ky-mang.png](10-nhat-ky-mang.png)
- [11-mat-nguon-a-chuyen-b.png](11-mat-nguon-a-chuyen-b.png)
- [12-mat-hai-nguon-waiting.png](12-mat-hai-nguon-waiting.png)
- [13-nguon-b-hoat-dong-lai.png](13-nguon-b-hoat-dong-lai.png)
- [14-restart-may-nhan-phuc-hoi.png](14-restart-may-nhan-phuc-hoi.png)
- [15-hoan-thanh-sha256.png](15-hoan-thanh-sha256.png)
- [16-chia-se-lai-tu-r.png](16-chia-se-lai-tu-r.png)
- [16b-node-r-da-phuc-vu-lai.png](16b-node-r-da-phuc-vu-lai.png)
- [17-giao-dien-https.png](17-giao-dien-https.png)

17 là HTTPS tự ký, có kiểm chứng trust và hostname độc lập. Trình duyệt chụp dùng ngoại lệ SPKI cụ thể trong hồ sơ tạm. Không cài chứng chỉ Windows.

## Phân biệt cấu hình ảnh và bộ demo

Cấu hình: project mới mặc định rarest-first, cap 0 (không giới hạn). demo-control.ps1 chủ động đặt round-robin, 1024 KiB/s. Đổi trên UI phải bấm Lưu; worker đang chạy không nhất thiết dừng ngay.

Nguồn ảnh: bộ ảnh 128 MiB trong README/slide/Word được chụp ở 2048 KiB/s, round-robin trong giai đoạn mất nguồn/phục hồi; cuối lượt tăng lên 16384 KiB/s để hoàn tất. Khác với demo-control mặc định 1024 KiB/s. Ảnh WAITING 1,4 MiB/s là trung bình phiên, gồm thời gian chờ. Luyện 2–3 phút có thể dùng mẫu riêng 10 MiB, cap 256 KiB/s.

Xem [kiểm chứng kỹ thuật](../../KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md).
