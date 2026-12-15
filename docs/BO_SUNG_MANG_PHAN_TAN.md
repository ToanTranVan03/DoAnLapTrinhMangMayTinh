> Cập nhật hiện hành 15/12/2026. Bộ mới đạt 282 assertion, dashboard mạng và slide V3 đã có. Các số kiểm tra trong nội dung dưới ghi theo giai đoạn lịch sử. Xem [tổng kết hiện hành](TONG_KET_HOAN_THIEN_GIUA_KY.md).

# Bổ sung mã nguồn theo đề tài — 13/12/2026

## Những phần đã bổ sung

### 1. Máy nhận đồng thời là nguồn cung cấp khối

Ngay khi nhận và xác minh được khối đầu tiên, node công bố ID/manifest qua `/peer/index` và `/peer/manifest`. Node khác có thể lấy các khối đã có, kể cả khi tệp chưa tải xong hoặc phiên đang tạm dừng. Khối chưa có trả 404 để máy nhận thử nguồn kế tiếp. Mỗi lần phục vụ, khối được kiểm tra lại độ dài và SHA-256; dữ liệu sai bị từ chối.

Tệp hoàn tất tự trở thành nguồn, không cần công bố lại. Nếu còn chunk trên đĩa thì phục vụ chunk; sau khi dọn chunk, đọc đúng đoạn trong tệp hoàn tất và vẫn xác minh hash. Khôi phục sau lần chạy đọc trạng thái trên đĩa và tự công bố các phần hợp lệ.

`GET /peer/availability?id=<ID>` trả danh sách chỉ số khối có thể cung cấp. Bộ tải hiện thử các nguồn theo vòng tròn và chuyển nguồn khi gặp 404; chưa dùng rarest-first hoặc lập lịch theo tốc độ.

### 2. Tìm node qua UDP IPv4

Trong UI, nhập cổng vào ô **Cổng của các node**, ví dụ `8080-8090` hoặc `8080,9000`, rồi nhấn **Tìm node**. Kết quả được đưa vào ô nguồn; nhấn **Lưu nguồn** rồi **Tìm tệp** để sử dụng. Không tự thay danh sách nguồn đang dùng khi vừa khám phá.

Mỗi node lắng nghe **UDP cùng số cổng với HTTP**. Ví dụ node dùng TCP 8080 để truyền tệp thì nhận discovery ở UDP 8080. Điều này cho phép nhiều node trên một máy dùng các cổng khác nhau, không tranh một cổng discovery cố định.

Client gửi datagram nhỏ tới loopback và broadcast của các giao diện IPv4 đang hoạt động, tối đa 32 cổng/lượt, chờ khoảng 1,2 giây nhận phản hồi. Không quét toàn bộ dải địa chỉ IP. Gói tin:

```text
LANFILE-DISCOVER/1 <nonce-32-hex>
LANFILE-NODE/1 <nonce-32-hex> <http-port> <instance-id-32-hex>
```

Client kiểm tra nonce, cổng phản hồi và instance ID, bỏ chính nó và gộp kết quả trùng của cùng tiến trình qua nhiều giao diện. Nonce/instance ID hỗ trợ ghép phản hồi và loại trùng, **không xác thực danh tính peer**. Nếu UDP bị Firewall/router/client isolation chặn, vẫn nhập URL thủ công. Chỉ các cổng đã chọn mới được tìm. Node có cổng tùy chỉnh nằm ngoài dải mặc định cần nhập cổng đó vào ô tìm.

Nếu cổng UDP đã bị chương trình khác sử dụng, HTTP vẫn hoạt động; API trạng thái ghi discovery không sẵn sàng. Kiểm tra LAN thật cần cho phép cả TCP và UDP theo cấu hình mạng Private đang dùng, không cần tắt Firewall.

### 3. Dọn khối tạm có kiểm tra

Khi phiên COMPLETED và không còn chạy, UI có nút **Dọn khối tạm**. `POST /api/cleanup` nhận `id`, yêu cầu token quản trị. Trước khi xóa chunk, kiểm tra lại kích thước và SHA-256 toàn tệp hoàn tất. Nếu sai hoặc mất tệp, giữ chunk để phục hồi.

Chỉ các file `<index>.chunk` thuộc đúng phiên được xóa. Không xóa tệp hoàn tất, manifest hoặc danh sách nguồn. Gọi lần nữa trả 0 khối đã xóa. Sau khi dọn, node vẫn chia sẻ từ tệp hoàn tất và khôi phục được sau lần chạy. Đọc khối và dọn khối của cùng phiên được đồng bộ để không xóa file trong lúc đang phục vụ nó.

### 4. Giới hạn phiên hoạt động nhất quán

Giới hạn 4 phiên đang chạy được kiểm tra cả khi tạo tải mới, nhấn **Tiếp tục**, và gửi lại yêu cầu tải cho ID đã tồn tại. Phiên WAITING vẫn chiếm một suất vì đang tự thử lại. Tạm dừng xong một phiên mới giải phóng suất.

## Cách kiểm tra

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1 -Test
```

Lệnh chạy bộ kiểm thử cũ và `NetworkExtensionTest`. Bộ mới kiểm tra discovery qua socket UDP, bỏ chính nó, giới hạn đầu vào, chuyển tiếp khối tải dở, khối hỏng, hai nguồn chỉ có các phần bổ sung với nguồn gốc tắt, auto-seed, khôi phục, dọn chunk và giới hạn phiên khi resume.

Kết quả xác nhận trên JDK 21: 35 assertion cũ và 55 assertion mở rộng đều đạt. Maven của NetBeans build thành công. Kết quả này là chạy socket trên cùng máy, chưa thay thế thử nghiệm LAN thật.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File demo.ps1 -SmokeTest -SizeMiB 4
```

Demo kiểm tra ba JVM riêng: UDP tìm hai node còn lại, tải từ hai nguồn, hash khớp, dọn khối và khởi động lại nguồn/máy nhận. Chạy không có `-SmokeTest` để điều khiển A/B/R/Q bằng terminal. Sau khi khởi động lại R, tải lại trang trình duyệt để lấy token mới.

Mã chính: `PeerDiscovery.java`, `LanNode.java`, `DownloadJob.java`, `web/index.html`. Không thay cấu trúc Maven, lớp Main hoặc cấu hình Run/Debug của NetBeans và VS Code. Không thêm thư viện runtime bên ngoài.

## Còn lại cho giai đoạn tiếp theo

- HTTPS/TLS và mTLS tùy chọn đã triển khai tiếp, cùng hủy/xóa phiên: xem TRIEN_KHAI_TIEP.md. Phần mô tả giao thức UDP phía trên là bản HTTP ban đầu; bản HTTPS thêm trường `https` cuối phản hồi.
- Kiểm thử và đo trên nhiều máy LAN thật, thao tác trực tiếp UI, mở PowerPoint desktop: chưa xác nhận bằng kết quả loopback.
- Giới hạn băng thông, rarest-first và chia sẻ qua Internet: chưa có, không coi là tính năng đã hoàn thành.
