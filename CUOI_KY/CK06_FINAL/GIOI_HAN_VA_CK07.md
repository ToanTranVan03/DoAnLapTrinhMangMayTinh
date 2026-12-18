# Giới hạn và kế hoạch nghiệm thu CK07
Ngày 18/12/2026. Đây là kế hoạch, chưa triển khai CK07.

- Chưa nghiệm thu F6 GUI, LAN nhiều máy, máy chiếu/browser khác hoặc soak dài. Benchmark hiện tại chỉ HTTP loopback, không đại diện mTLS/LAN vật lý.
- Không chứng minh zero overhead hoặc CPU giảm. Giữ số đo bất lợi, CI và phạm vi CPU tới COMPLETED, flush đo riêng.
- Observer nhanh có thể bỏ lỡ sự kiện ngắn; snapshot giữ đúng tiến độ. Có một timeout case fast-transfer trong lượt đầu, giữ log; nguyên suite chạy lại đạt. Cần soak/reconnect/burst trước CK07; không coi timeout là PASS.
- Recording opt-in có gap/crash/overflow; committed frame giữ FULL, queue chưa ghi không có bảo đảm exactly-once. Không suy diễn dữ liệu thiếu. Archive cũ không đủ alias mapping không tự gộp.
- Mapping UUID qua UDP chỉ là quan sát; không cấp quyền, không chắc cùng máy khi endpoint bị thay chủ mà thiếu quan sát định danh mới. Counter process khác lũy kế.
- Replay response hiện tải cả record; gateway mTLS giới hạn8MiB trong khi quota archive lớn hơn. Cần paging/streaming có kiểm thử trước khi dùng record lớn; không nới bảo mật để vượt giới hạn.
- legacy.js còn lớn, các phép đo ngắn chưa chứng minh không memory leak. Render đo riêng trong app, không trộn CPU encoder/video vào benchmark.

## Cổng nghiệm thu CK07
1. Nhóm xác nhận NetBeans F6 thật từ clone sạch, RunSourceA/B/ReceiverR và nguồn dữ liệu riêng.
2. Hai rồi ba laptop vật lý: ghép nối/mTLS, UDP hoặc nhập IP, truyền128MiB, mất từng nguồn/cả hai, WAITING/restart/resume, hash độc lập và thu hồi quyền.
3. Soak/burst/SSE reconnect, record giới hạn/đầy đĩa/corruption/seek; đối chiếu snapshot/SQL và quyền sau restart.
4. Benchmark lặp với giới hạn tài nguyên và môi trường mạng ghi rõ; tách scheduler wait, transfer, recorder flush và render. Không chọn bỏ mẫu bất lợi.
5. Rà soát bảo mật/diff và phạm vi trước thay đổi lớn. Không quay/xuất video, không giọng hoặc kịch bản video trong CK07; chỉ test chuyển động trong app và ít ảnh cần thiết. Giữ media cũ; CK08 sản xuất video riêng.

Sẵn sàng chuyển sang CK07 có điều kiện trên cơ sở hồi quy CLI/loopback, chưa tương đương nghiệm thu triển khai thực tế.
