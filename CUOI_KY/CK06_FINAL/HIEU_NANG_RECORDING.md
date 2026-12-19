# Recording OFF/ON — benchmark có kiểm soát
Ngày 18/12/2026. Mỗi phiên bản20cặp đo +3cặp warm-up, đảo ON/OFF theo cặp. Cùng nội dung32MiB (hai pha có cùng SHA), RR/4workers/hai nguồn HTTP và ba JVM trên một laptop; không browser/SSE subscriber, không mã hóa hoặc LAN vật lý trong phép đo này. JVM/port riêng, source fixture hardlink và tái sử dụng, mỗi output/chunk phiên trước được dọn sau hash. Không tạo dữ liệu hàng GB đồng thời.

Đo activeMillis của backend riêng thời gian từ lệnh resume tới COMPLETED để tránh nhầm chu kỳ queue500ms thành chi phí ghi. CPU Receiver đo từ resume tới COMPLETED, chưa gồm CPU flush sau đó; đuôi STOP được đo riêng. Trường flushStopSeconds gồm STOP + đọc metadata + đọc frames kiểm chứng, không phải latency fsync đơn lẻ. RSS lấy mẫu20ms. Windows CPU timer có độ phân giải hữu hạn. Các giá trị tuyệt đối giữa hai pha vẫn chịu biến động máy chủ; so cặp trong mỗi pha là phép chính.

[Dữ liệu92lượt gồm warm-up](measurements/recording-pairs.csv) · [Đầy đủ median/p95/min/max/stdev/CV](measurements/recording-summary.json). JAR baseline và fixture byte giữ cục bộ, không đưa binary/dataset lên Git; script cho phép --jar/--fixture và tái tạo quy trình với fixture mặc định xác định. Không tuyên bố tái tạo byte-identical artifact baseline từ parent commit vì CK06 trước đó chưa commit.

| Pha / chế độ | Active median / p95(s) | Wall median(s) | Throughput median(MiB/s) | CPU median(s) | Peak RSS median(MiB) | Flush median(s) | CV active |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline OFF | 0.3430 / 0.3890 | 0.7246 | 93.30 | 0.3906 | 300.88 | 0.0000 | 0.082 |
| baseline ON | 0.3655 / 0.3930 | 0.7162 | 87.56 | 0.6719 | 305.68 | 0.1207 | 0.071 |
| optimized OFF | 0.3675 / 0.4410 | 0.7751 | 87.08 | 0.4219 | 297.78 | 0.0000 | 0.103 |
| optimized ON | 0.3830 / 0.4750 | 0.7749 | 83.58 | 0.7734 | 300.35 | 0.0160 | 0.141 |

## So cặp và giới hạn kết luận
- baseline: trung vị tỷ số ON/OFF 1.0528 (+5.28%), bootstrap percentile95% [1.0247, 1.0909]. Zero events lost, mọi hash đúng.
- optimized: trung vị tỷ số ON/OFF 1.0332 (+3.32%), bootstrap percentile95% [0.9903, 1.0896]. Zero events lost, mọi hash đúng.

Flush median giảm khoảng **86.8%**. Median active ON/OFF bớt chênh nhưng CI còn rộng, không chứng minh zero overhead. CPU đến COMPLETED không cải thiện trong mẫu; không giấu chỉ số này hoặc quy toàn bộ biến động giữa hai pha cho source. RSS/SQLite/p95 và mọi mẫu bất lợi giữ trong JSON/CSV. Tổng92đầu ra gồm warm-up đều hash đúng, mất event0.

Nguyên nhân cấu trúc: trước đây mỗi frame mở JDBC connection, đặt3PRAGMA rồi commit. Nay worker giữ một connection, lease rollback khi lỗi, đóng khi executor kết thúc. Vẫn commit riêng từng frame, synchronous FULL, snapshot1Hz, queue256, quota và gap như cũ. Không batching hoặc giảm nhịp để đổi độ bền lấy tốc độ. Test mới xác minh mode FULL, autoCommit, rollback khi trigger ABORT, frame sau lỗi/gap và file đóng thực.

Không trộn chi phí render vào benchmark. Guided/animation được kiểm riêng trong ứng dụng, không MediaRecorder/encoder. Chưa soak dài, LAN vật lý hoặc mTLS benchmark; chưa đủ kết luận không memory leak. CK07 cần đo môi trường kiểm soát hơn và CPU toàn chu trình nếu muốn tối ưu tiếp.

~~~powershell
python scripts/ck06_final_benchmark.py --tag local --pairs 20
~~~
