# Prompt 27 · Khắc phục thống kê nguồn khi khởi động lại

15/12/2026 · [Trạng thái](../../PROJECT_STATUS.md) · [Hồ sơ đánh giá](../../CHATGPT_REVIEW.md) · [Báo cáo và bằng chứng 128 MiB](../BAO_CAO_KHAC_PHUC_RESTART.md)

## Triển khai

Mục tiêu là giải thích 127/128 ở [Prompt 26](PROMPT_26_HUTECH_V8.md) và bảo toàn số khối, byte theo nguồn khi dừng JVM nhận. Đã tái hiện trên baebfcb, đối chiếu manifest, thời gian tệp, nhật ký, thống kê và SHA-256. Sửa [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) để lưu nguồn trước khi ghi khối và phục hồi có điều kiện. Bổ sung 10 phép kiểm tra vào [AcceptanceRegressionTest](../../src/test/java/vn/doan/laptrinhmang/AcceptanceRegressionTest.java). Bốn tài liệu thay đổi gồm nhật ký này và ba liên kết đầu trang. Giữ nguyên Word, PowerPoint, giao thức, dữ liệu gốc và các tiến trình có sẵn.

## Kiểm thử tự động

Chạy [build.ps1](../../build.ps1) với `-Test` trên bản sao riêng trong .build, mã thoát 0. Đối chiếu mã đã thử với mã trong dự án. Đạt 352/352 phép kiểm tra của cả bảy bộ.

| Bộ | Số phép đạt |
|---|---:|
| Integration | 35 |
| NetworkExtension | 55 |
| SecurityLifecycle | 47 |
| TransferOptimization | 66 |
| Deployment | 59 |
| Observability | 20 |
| AcceptanceRegression | 70 |

TransferOptimization phát cảnh báo bỏ thống kê hỏng với giá trị `broken`. Deployment cố ý cho A trả dữ liệu hỏng, lượt A đơn báo FAIL sau 1,023 s (0/0), lượt AB PASS sau 0,057 s (0/3). Các kiểm tra kỳ vọng thất bại và không tính tăng tốc giả đều đạt.

## Quan sát trực tiếp bằng CLI và API trên loopback

Dùng [demo.ps1](../../demo.ps1), dữ liệu 16 MiB, round-robin, 2 048 KiB/s. Dừng cưỡng bức riêng JVM nhận rồi khởi động lại, kiểm tra PAUSED, tiếp tục tới COMPLETED. Ba phiên độc lập và một phiên dừng ba lần. Cột A/B ghi số khối theo thứ tự hai nguồn.

| Cổng đầu | Khối trước → sau | A/B sau mỗi lần mở | A/B cuối | Chưa rõ cuối | Retry cuối |
|---|---|---|---|---:|---:|
| 20791 | 4 → 4 | 2/2 | 8/8 | 0 | 0 |
| 20801 | 1 → 1 | 0/1 | 9/7 | 0 | 3 |
| 20811 | 2 → 2 | 2/0 | 8/8 | 0 | 2 |
| 20821 | 1 → 2, 3 → 3, 7 → 7 | 1/1, 2/1, 4/3 | 8/8 | 0 | 5 |
| 20771, bản sao phiên cũ | 3 trên đĩa → 3 | 0/0 | 6/7 | 3 | — |

Ở cổng 20821 lần đầu, API trước khi dừng mới thấy một khối. Sau khi dừng đã có tệp 0 và 3, bộ đếm lưu mới ghi một. Mở lại ghi đủ hai. Không giữ bản sao dấu chờ ngay lúc dừng. Cuối phiên `recoveryCount=3`. Cộng cả lượt 128 MiB có bảy lần khởi động lại giữa phiên trên bản mới. Phiên cũ có ba khối hợp lệ chưa kịp lưu thống kê, vẫn giữ `checkpoint-gap` sau khi tải xong.

Cả năm lượt đều đủ 16/16 khối đúng băm, 16 777 216 byte và SHA-256 đầu ra `aa560aaff3f0162cd03e783d517b3d6ca5c6cc91a67b6e7088f463e7c8402599`. Hai lượt 128 MiB bình thường và ngắt nguồn được ghi riêng trong báo cáo. Chỉ lưu tổng hợp kỹ thuật vào Git.

## Giới hạn và bước tiếp

Retry giảm 25 xuống 23 ở lần dừng R trong lượt 128 MiB. Chưa đo chi phí ghi checkpoint, chưa xác minh mất điện, F6 trong IDE hay LAN vật lý. JAR tại target của thư mục gốc vẫn là bản trước sửa để bảo vệ các JVM đang chạy. Sau khi các tiến trình dùng bản cũ kết thúc, chạy `.\build.ps1 -Test` tại gốc trước khi dùng `.\demo.ps1 -SizeMiB 128`. Khi tập trên LAN, kiểm tra tổng khối, byte, băm và retry hai phía của lần khởi động lại.
