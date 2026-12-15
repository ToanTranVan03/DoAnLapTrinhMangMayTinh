# 14 · Đối chiếu minh chứng HTTPS, TLS và mTLS

15/12/2026 · **Đã xác minh một phần** · [Trạng thái chung](../../PROJECT_STATUS.md)

## 1. Mục tiêu

Xác định bằng chứng nào cho thấy ứng dụng truyền được tệp qua HTTPS, kiểm tra danh tính hai phía và giữ nguyên nội dung tệp.

## 2. Công việc thực hiện

Đọc kết quả demo HTTPS, đối chiếu mã kiểm thử với log Maven đã lưu và tính lại SHA-256 trực tiếp trên hai tệp của lần chạy đó. Chưa tìm thấy báo cáo hay bản thu gói riêng của Prompt 14 trong project. Các kết quả dưới đây thuộc các lần thử đã có, không phải một lượt capture mới.

## 3. Tệp thay đổi

Cập nhật PROJECT_STATUS.md và thêm nhật ký này. Giữ nguyên mã Java, cấu hình IDE, Word và slide. Dữ liệu thử, log gốc và vật liệu mật mã chỉ lưu cục bộ.

## 4. Kết quả kiểm thử đã ghi nhận

Log Maven ghi BUILD SUCCESS và SecurityLifecycleTest đạt 47 assertion trong tổng 342 assertion của 7 bộ. Con số 47 bao gồm cả vòng đời phiên. Không cộng thêm assertion khi đối chiếu lại.

| Tình huống | Kết quả | Bằng chứng |
|---|---|---|
| Dashboard HTTPS trên localhost cổng 8443 | HTTP 200, TLS 1.3, client độc lập xác minh chứng thư và tên máy | Trường https trong JSON demo |
| Chứng thư máy chủ ngoài phạm vi tin cậy hoặc sai tên máy | Kết nối bị từ chối | SecurityLifecycleTest |
| Client thiếu chứng thư hoặc dùng chứng thư không được B tin cậy | B từ chối | SecurityLifecycleTest |
| Client có chứng thư được B tin cậy | GET /peer/index trả 200 | SecurityLifecycleTest |
| B tải từ A qua HTTPS | Tìm thấy manifest, tải hoàn tất, kiểm tra tệp đầu ra | SecurityLifecycleTest và hai bản tệp trên đĩa |
| A lấy khối 0 từ B qua mTLS | Hash khối trả về trùng manifest | SecurityLifecycleTest |
| Chế độ HTTPS nhận nguồn HTTP | API trả 400, client từ chối truyền rõ | SecurityLifecycleTest |
| Khám phá nguồn | UDP giữ đúng tiền tố https của URL | SecurityLifecycleTest |
| API quản trị khi thiếu xác thực | HTTP 403 ngay cả khi dùng HTTPS | SecurityLifecycleTest |

## 5. Số liệu đối chiếu

Mẫu tls-transfer.bin có 4 khối 1 MiB và khối cuối 19 byte. Hai tệp đều dài 4.194.323 byte. Kết quả tính lại bằng Get-FileHash trên Windows cho cùng SHA-256.

~~~text
004994eab80fd84cf5a4566da37c05802258887156be8a2989c621ff8a2c2d23
~~~

Mã băm này chỉ nhận diện nội dung mẫu đã lưu. Mẫu mới có thể cho giá trị khác.

## 6. Minh chứng kỹ thuật

A phục vụ HTTPS, B yêu cầu chứng thư client khi đóng vai trò máy chủ. Chiều B tải từ A xác nhận truyền HTTPS. Chiều A đọc lại khối từ B kiểm tra mTLS. Hai phép thử có phạm vi khác nhau. Hàm băm cho biết nội dung hai tệp giống nhau, không tự chứng minh mã hóa.

## 7. Vấn đề phát hiện

Năm bản thu giai đoạn 13 thuộc kịch bản UDP và HTTP. Không dùng các frame đó để khẳng định đã quan sát bắt tay TLS hoặc mTLS. Ảnh dashboard dùng hồ sơ trình duyệt tạm có ngoại lệ SPKI đúng chứng thư demo.

## 8. Khắc phục

Tách minh chứng client độc lập khỏi ảnh giao diện và tách xác thực mTLS khỏi kiểm tra toàn vẹn SHA-256. Không phát hiện lỗi mã ứng dụng cần sửa khi rà soát.

## 9. Hạn chế

Chưa xác minh frame, bộ mã, thời lượng bắt tay hoặc chi phí TLS trên mạng vật lý. Bộ kiểm thử chấp nhận TLS 1.2 hoặc 1.3. Chỉ phiên dashboard độc lập ghi cụ thể TLS 1.3. Không có bằng chứng Windows tin cậy toàn hệ thống đối với chứng thư tự ký.

## 10. Kiểm tra thủ công

Khi có phiên thu riêng được cho phép, đối chiếu ClientHello và ServerHello trên đúng TCP stream với thời gian, trạng thái máy chủ và kết quả client. Với TLS 1.3, một phần bắt tay được mã hóa. Dùng kết quả thử có và không có chứng thư client để xác nhận mTLS.

## 11. Bước tiếp theo

Thu riêng phiên HTTPS và mTLS trên loopback, chỉ xuất thống kê đã lọc. Chưa đánh dấu nghiệm thu gói tin cho tới khi có bằng chứng đó.

## 12. Tài liệu và mã liên quan

- [JSON demo HTTPS](../MINH_CHUNG_DEMO_SAN_PHAM.json) · [Ảnh dashboard](../images/demo/17-giao-dien-https.png)
- [SecurityLifecycleTest](../../src/test/java/vn/doan/laptrinhmang/SecurityLifecycleTest.java) · [Cấu hình TLS](../../src/main/java/vn/doan/laptrinhmang/TlsSettings.java)
- [Máy chủ](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) · [Client](../../src/main/java/vn/doan/laptrinhmang/Wire.java) · [Bảng capture giai đoạn 13](../wireshark/captures.csv)
