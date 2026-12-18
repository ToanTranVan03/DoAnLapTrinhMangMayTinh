# CK05 — Kế thừa giao thức và câu hỏi bảo vệ

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).

Không thay thế các thực nghiệm giữa kỳ. Hai chế độ: HTTP học tập cô lập với dữ liệu mẫu; HTTPS/TLS/mTLS cho truyền bảo mật, không tự downgrade.

| Nội dung | Mã thực tế | Cách kiểm chứng / ý nghĩa |
|---|---|---|
| UDP Discovery | PeerDiscovery.java | CK02/compatibility: tìm thiết bị; chưa đồng nghĩa cấp quyền |
| TCP handshake | Wire.java, LanNode.java | Capture loopback thật có SYN/SYN-ACK/ACK; không coi là LAN vật lý |
| HTTP request/response | Wire.java | benchmark nguồn HTTP có manifest, availability, chunk; body không phải số byte toàn TCP |
| HTTPS, TLS 1.3, mTLS | Main.java, Wire.java, LanNode.java | bộ secure/compatibility; quyền dựa danh tính mật mã |
| J-PAKE | PakeService.java, PakeWire.java | ghép nối lần đầu; không thay kênh truyền tệp mTLS |
| Manifest / bitmap | ChunkPlanner.java | B06 chỉ chọn nguồn có khối; fileId và hash xác định nội dung |
| RR / Rarest / Adaptive | SchedulingStrategy.java | cùng fixture và workload; phân biệt thứ tự khối với nguồn |
| Đa luồng | DownloadJob.java, SourcePool.java | pipeline có giới hạn, lease được trả finally |
| SHA-256 | DownloadJob.java | xác minh từng khối và hash đầu ra độc lập |
| Retry / Failover | DownloadJob.java, SourceMetrics.java | B04/B05/B10 có lỗi có kiểm soát; không bỏ kết quả xấu |
| Checkpoint / Recovery | DownloadJob.java | core và compatibility crash/restart, không tính disk thành network |
| Wireshark | Minh chứng giữa kỳ được giữ nguyên | CK05 có capture loopback mới, chưa có LAN vật lý |

## Câu hỏi phản biện
1. Adaptive có phải AI? Không, heuristic trọng số cố định và EWMA.
2. Rarest-first chọn gì? Khối hiếm dựa số holder, không mặc định nguồn nhanh nhất.
3. Tại sao không chia 50/50? Năng lực và lỗi nguồn khác nhau; mục tiêu thông lượng và giới hạn tài nguyên.
4. Điểm có tối ưu tuyệt đối? Không; trọng số cần đo và điều chỉnh theo workload.
5. Response time có phải RTT? Không, gồm xử lý ứng dụng/TLS/kết nối.
6. Nguồn mới có bị bỏ đói? Có thăm dò định kỳ trong holder hợp lệ; không cam kết hạn chót tuyệt đối khi nguồn không đủ điều kiện.
7. Nếu nguồn báo có nhưng trả 404? Ghi thiếu tạm và thử holder khác sau gate.
8. Nếu 403? Chặn tự retry xác thực, không bypass mTLS.
9. Nếu người dùng nhấn tiếp tục? Chỉ cho thử xác thực lại; backend vẫn có quyền từ chối.
10. Tại sao giới hạn mỗi nguồn? Tránh nghẽn và giữ tài nguyên giữa nhiều file.
11. Nhiều worker có chiếm hết token? Vòng quay theo file flow, không theo worker.
12. Vì sao tốc độ chưa đạt mức đặt? Rate là trần; còn overhead, định thời, nguồn và thuật toán.
13. Throughput khác goodput? Body mạng thực khác byte mới đã xác minh.
14. Khôi phục 52 khối có tăng throughput? Không, đó là disk recovery.
15. TCP retransmission có nằm retryBytes? Không, trường này đo tải lại body ở tầng ứng dụng.
16. FAILED 100% nghĩa gì? Nhận đủ chunk nhưng đầu ra còn có thể lỗi lưu/ghép/hash.
17. Nếu có file đích khác? Từ chối ghi đè, người dùng đổi tên hoặc xử lý đích.
18. SQLite thay checkpoint không? Không, checkpoint+journal vẫn kiểm tra dữ liệu trên đĩa.
19. Benchmark có phải LAN thật? Không, loopback với source emulator có kiểm soát và receiver JVM độc lập.
20. B06 so sánh công bằng thế nào? Cùng bitmap nhưng Rarest đổi thứ tự khối; không kết luận source-score riêng.
21. Adaptive luôn thắng? Không; phải xem median, độ lệch, lỗi và trường hợp thua.
22. Có tắt TLS cho nhanh? Không; benchmark HTTP cô lập không đại diện throughput bảo mật.
23. Trace có vô hạn? Không, ring bounded và checkpoint cắt trace tùy chọn có đánh dấu.
24. CK06 dùng dữ liệu gì? Có thể dùng sự kiện thật REQUEST/VALID/ERROR/FAILOVER/RECOVERY và số chunk; chưa triển khai animation CK06, không giả lập thành công.
