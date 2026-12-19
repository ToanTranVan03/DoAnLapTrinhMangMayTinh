# Phương pháp benchmark CK07.2

B01: nguồn cân bằng; B02: nhanh/chậm; B03: độ trễ khác nhau; B04: availability khác nhau; B05: A trả 503 sau request chunk đầu; B06: A trả 503 tạm trước 1,2 giây rồi quay lại; B07: bốn tệp đồng thời.

Thử nghiệm HTTP loopback dùng nguồn Python được điều khiển và Java receiver. Mỗi ô có n=5, thứ tự xáo trộn seed20261218; ba B01 warm-up riêng làm ấm OS/fixture. Mỗi lượt có JVM mới, không phải phép đo JIT steady-state. Hạn tốc theo handler, không phải tổng băng thông nguồn.

Median giây trên JAR CK07.2 tại thời điểm đo;không phải đo mới sau sửa đường dẫn Portable CK07.3:

| Kịch bản | Round-robin | Rarest-first | Adaptive |
|---|---:|---:|---:|
| B01 | 0.876 | 0.831 | 0.896 |
| B02 | 1.600 | 1.587 | 1.111 |
| B03 | 1.354 | 1.329 | 0.962 |
| B04 | 3.249 | 0.955 | 0.902 |
| B05 | 1.005 | 1.024 | 1.021 |
| B06 | 6.769 | 6.775 | 6.765 |
| B07 | 0.829 | 0.869 | 0.812 |


Mean/median/SD mẫu, thứ tự, hash, counter API và thất bại được giữ trong receipt tại máy. Không tự phân bổ khối chưa rõ nguồn. CPU gồm startup JVM trong khi wall bắt đầu sau ready, vì vậy không dùng CPU-seconds/wall để tuyên bố CPU% truyền thuần. Retry/failover là bộ đếm ứng dụng.

Bộ tải riêng sử dụng JVM thật từ topology1/1 đến5/5, queue1–4, n=1/ô và hạn tốc1MiB/s/R. Thêm receiver cũng tăng ngân sách hạn tốc tổng; không suy ra mở rộng tuyến tính trên LAN. Giá trị animation âm nhỏ chưa chứng minh tăng tốc. [Giới hạn đầy đủ](KIEM_THU.md).

scripts/ck072_analyze.py đọc receipt do các harness tương ứng tạo và CSV Recording CK06_FINAL lịch sử đã có trong repository. Dùng Python UTF-8, numpy, matplotlib. Raw data, workbook và biểu đồ phát sinh giữ ngoài commit; không cần chúng để build Java hoặc Portable.
