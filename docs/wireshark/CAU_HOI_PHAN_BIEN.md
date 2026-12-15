# Hỏi đáp khi bảo vệ

**Tại sao chỉ có một IP?** Mỗi JVM có cổng và kho riêng, cả hai đầu cùng dùng loopback. Dùng cổng và TCP stream để phân biệt kết nối.

**Sao R dùng 58744 thay vì 19483?** 19483 là cổng server của R. Khi R làm client, hệ điều hành cấp cổng tạm.

**Vì sao 6 frame UDP chỉ tìm được 2 nguồn?** Có hai yêu cầu và bốn phản hồi, mỗi cặp phản hồi có cùng instance. Ứng dụng gộp theo instance. Không suy diễn nguyên nhân lặp.

**Nonce có bảo mật không?** Chỉ giúp ghép phản hồi với lượt tìm, không chứng thực người trả lời.

**Một GET có luôn cần bắt tay mới?** Không. Stream 0 của M mang cả index, manifest và chunk.

**Tại sao không thấy catalog?** Luồng Tìm tệp dùng index rồi remoteManifest. Có code phục vụ catalog không có nghĩa là client đã gọi.

**Tại sao TCP tin cậy vẫn cần hash?** TCP quản lý byte trên từng kết nối. R cần xác minh khối từ nhiều nguồn, dữ liệu đã lưu và tệp ghép cả sau khi kết nối cũ mất.

**Vì sao 17 GET nhưng chỉ có 12 khối?** F có các yêu cầu lặp lại. R có thể dừng khi byte đã đến TCP nhưng chưa kiểm hash và ghi xong.

**Tại sao không có TCP retransmission nhưng có 29 retry?** Retry là bộ đếm của DownloadJob. Một lần mở kết nối mới bị từ chối không phải truyền lại TCP trên luồng cũ.

**TCP RST có chứng minh WAITING?** Không. Đối chiếu các lần SYN/RST với journal.csv và timeline.csv mới xác định được trạng thái ứng dụng.

**R tự phục hồi hay cần người bấm?** Trong WAITING chương trình tự thử lại. Sau restart, R khôi phục PAUSED và cần Tiếp tục.

**Có thể kết luận tải hai nguồn nhanh gấp đôi không?** Chưa. Cần so sánh A, B và A+B trong cùng điều kiện, nhiều lượt với đầu nhận mới.

**Tại sao loại bản 04 đầu?** Dumpcap báo rơi 74 gói. Bản thu lại với bộ đệm 64 MiB ghép đủ 23 cặp HTTP và báo 0 gói rơi.

**SHA-256 có xác thực nguồn không?** Hash đối chiếu nội dung với manifest. Nếu manifest ban đầu không đáng tin, chỉ kiểm hash không đủ để xác thực nguồn. Phiên này không thử TLS.
