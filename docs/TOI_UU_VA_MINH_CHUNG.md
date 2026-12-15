> Cập nhật hiện hành 15/12/2026. Bộ mới đạt 282 assertion, dashboard mạng và slide V3 đã có. Các số kiểm tra trong nội dung dưới ghi theo giai đoạn lịch sử. Xem [tổng kết hiện hành](TONG_KET_HOAN_THIEN_GIUA_KY.md).

# Tối ưu tải và minh chứng thực nghiệm — 13/12/2026

**Bổ sung sau đợt tối ưu:** đã có benchmark nhiều lượt A/B/A+B, hash độc lập và điều khiển bật/ngừng chia sẻ; bộ kiểm thử hiện 262 assertion. Xem [hướng dẫn mới](DO_LAN_VA_QUAN_LY_CHIA_SE.md). Các số 203 bên dưới là mốc kiểm tra trước đó.

Đợt này bổ sung bốn phần chạy được: ưu tiên khối hiếm, giới hạn băng thông tổng của node, lưu thống kê qua lần khởi động lại và xuất minh chứng JSON/CSV. HTTP, HTTPS/mTLS, khôi phục tiến độ và cấu hình hai IDE vẫn được giữ.

## Dùng ngay trên giao diện

Chạy Main bằng F5 trong VS Code hoặc F6 trong NetBeans, mở địa chỉ localhost được in ra. Trong **03 / Điều chỉnh tải**:

- **Ưu tiên khối hiếm:** mặc định; hỏi các nguồn về khối đang có, tải khối có ít bản sao trước. Trong nhóm nguồn cùng có một khối, luân phiên nguồn để chia việc.
- **Theo thứ tự, luân phiên nguồn:** duyệt khối theo chỉ số, dùng cơ chế luân phiên/failover như bản trước; dùng để so sánh thuật toán.
- **Tổng tốc độ tải tối đa (KiB/s):** 0 là không giới hạn; ví dụ 1024 là khoảng 1 MiB/s cho tổng các phiên tải trên node, không phải mỗi phiên. Chấp nhận số nguyên từ 0 đến 1048576.
- Nhấn **Lưu điều chỉnh**. Tốc độ được đổi trong lúc chạy; đổi thuật toán hoặc danh sách nguồn có hiệu lực từ đợt khối kế tiếp. Cấu hình được lưu trong `data/settings.properties` của node.
- **Xuất minh chứng JSON:** tải ảnh chụp trạng thái hiện tại, gồm môi trường Java/OS/IP, nguồn, thuật toán, giới hạn, byte đã nhận, thời gian, lỗi và nhật ký. Không chứa token điều khiển hoặc khóa riêng TLS.

Tốc độ trên UI khi đang chạy là tốc độ trung bình của lần Tiếp tục hiện tại. Dòng **Trung bình** dùng byte đã tải và tổng thời gian chạy đã lưu qua các lần khởi động. Thời gian gồm chờ nguồn, giới hạn tốc độ, ghi/ghép/hash; không gồm thời gian ứng dụng đóng hoặc phiên tạm dừng. Đây không phải tốc độ đường truyền thuần.

## Cơ chế chọn khối

Nguồn hỗ trợ `GET /peer/availability?id=<ID>&format=bitmap`, trả UTF-8:

```text
LANFILE-AVAIL/1
<SHA-256 toàn tệp>
<tổng số khối>
<Base64 của BitSet.toByteArray()>
```

Có ký tự xuống dòng kết thúc. Dữ liệu bit theo quy ước BitSet của Java; một bit bằng 1 nghĩa là khối tương ứng đang sẵn sàng. Client giới hạn phản hồi 33000 byte, kiểm tra ID, tổng số khối và chỉ số bit. Format này đủ cho giới hạn tệp 100 GiB. Endpoint không có format vẫn trả JSON như trước.

1. Hỏi các nguồn song song; snapshot là gợi ý để lập lịch, không chứng minh dữ liệu đúng.
2. Đếm các nguồn đã biết có từng khối còn thiếu; ưu tiên số bản sao dương nhỏ nhất, hòa thì theo chỉ số khối.
3. Chỉ hỏi nguồn đã thông báo có khối đó. Các nguồn chưa hỗ trợ snapshot hoặc trả snapshot lỗi vẫn được thử như nguồn cũ, sau các nguồn đã biết.
4. Tải tối đa 4 khối/đợt, kiểm tra độ dài và SHA-256 như trước. Snapshot không thay thế việc xác minh.
5. Làm mới thông tin khi hết lượt, khi không tiến triển hoặc sau đợt kéo dài tổng cộng khoảng 2 giây. Nếu đợt đang chậm, chờ đợt đó kết thúc mới làm mới. Khi thiếu nguồn, giữ chunk và thử lại theo cơ chế WAITING.

Nguồn cũ hoặc snapshot hỏng không được coi là đã có mọi khối; trạng thái thể hiện số nguồn có thông tin hợp lệ. Không cam kết nhanh hơn trong mọi điều kiện. Chưa có lập lịch theo tốc độ đo từng nguồn hoặc DHT.

## Giới hạn băng thông

Một token bucket dùng chung cho các kết nối nhận chunk của node, kể cả các phiên tải khác nhau và HTTPS. Đọc khối theo bộ đệm 16 KiB và điều tiết lượng dữ liệu được ứng dụng nhận. Hủy/tạm dừng được kiểm tra trong lúc chờ token; đổi giới hạn đánh thức các luồng đang chờ.

Phần này giới hạn tải xuống chunk, không giới hạn upload, truy vấn manifest/discovery hoặc API điều khiển. Có độ dao động ngắn hạn do bộ đệm ứng dụng/TCP; đây không phải cơ chế QoS ở card mạng/router. Không giữ khóa của phiên khi chờ băng thông.

## Lịch sử và checkpoint

`transfers/<id>/statistics.properties` lưu:

- Thời điểm tạo/hoàn tất, tổng byte tải thành công và tổng thời gian hoạt động.
- Số yêu cầu chunk lỗi, đóng góp khối của từng nguồn, bộ đếm chia sẻ và 25 dòng nhật ký gần nhất.

Ghi nguyên tử sau từng đợt khối và khi dừng phiên/node. Khi mở lại, tiến độ vẫn được kiểm tra từ hash của chunk/tệp; thống kê được đọc độc lập. Thống kê hỏng không làm bỏ tệp đã tải đúng. Khi tắt cưỡng bức, số đo có thể mất phần sau checkpoint gần nhất; không dùng thống kê để quyết định nội dung tệp hợp lệ. Số 0 có thể là chưa có lịch sử đo ở các phiên được tạo từ bản cũ.

Dọn chunk vẫn giữ thống kê. Xóa phiên dọn cả thống kê và metadata của đúng phiên; giữ nguyên tệp hoàn tất.

## Thu thập minh chứng trên máy nhận

Với node đang chạy ở localhost:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\collect-evidence.ps1 -Label lan-two-sources -VerifyFiles
```

Nếu dùng cổng khác:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\collect-evidence.ps1 -Url http://localhost:8083 -Label lan-two-sources -VerifyFiles
```

Kết quả nằm trong `evidence/<nhãn>-<thời điểm>-<id>/evidence.json` và `transfers.csv`. Mỗi lần tạo thư mục riêng, không ghi đè lượt trước. `-OutputDirectory` cho phép chọn chỗ lưu khác. Chỉ kết nối API quản trị localhost. Với HTTPS, chứng thư phải được hệ điều hành/client PowerShell tin cậy; script không bỏ kiểm tra TLS. Bản script chưa chọn chứng thư khách riêng cho endpoint bắt buộc mTLS; khi đó dùng UI/trình duyệt đã có chứng thư khách để xuất JSON, hoặc chuẩn bị môi trường PowerShell có chứng thư khách trước khi mở rộng script.

`-VerifyFiles` đọc lại tệp COMPLETED tại đường dẫn do node cung cấp, so kích thước và SHA-256 thực với ID:

| Trạng thái | Ý nghĩa |
|---|---|
| Match | Kích thước/hash tệp thực đang khớp |
| Mismatch | Tệp đã khác nội dung/kích thước kỳ vọng |
| ReadError | Không đọc được tệp để kết luận |
| NotCompleted | Phiên chưa hoàn tất |
| NotRequested | Không dùng -VerifyFiles; không được coi là đã kiểm tra hash tệp hiện tại |

CSV có tên tệp được xử lý để tránh tên bắt đầu bằng ký tự công thức bị Excel diễn giải thành công thức. File evidence.json giữ nguyên dữ liệu gốc.

## Kết quả kiểm chứng

- `build.ps1 -Test`: 35 + 55 + 47 + 66 = **203 assertion đạt** trên socket thật.
- 66 kiểm tra mới: khối cuối chỉ có một nguồn xuất hiện trong đợt tải đầu; không hỏi khối thiếu ở nguồn có snapshot hợp lệ; nguồn cũ vẫn tải được; hai phiên cùng chia giới hạn tổng; đổi giới hạn khi đang tải; hủy khi giới hạn thấp; cấu hình/thống kê phục hồi; thống kê hỏng không làm mất tệp; API minh chứng yêu cầu token.
- Maven đi kèm NetBeans 22 chạy `test` bằng JDK 21: cả bốn chương trình main kiểm thử được gọi và BUILD SUCCESS. Các execution mới gắn với phase test; -DskipTests bỏ qua chúng. Số assertion xem trong log từng chương trình, không lấy từ dòng 0 JUnit test của Surefire.
- Collector chạy thật với một node/JAR: xuất JSON/CSV đúng, nhận diện tệp đúng hash, phát hiện tệp bị sửa sau hoàn tất, không ghi là Match nếu không yêu cầu kiểm tra, từ chối URL quản trị từ xa.
- Cú pháp JavaScript và PowerShell đã được kiểm tra. Chưa xác nhận bấm nút trực tiếp bằng công cụ trình duyệt trong môi trường hiện tại.

Các lượt này chạy trên cùng máy. Chưa có kết quả đo nhiều máy LAN thật.

## Hướng triển khai tiếp của nhóm

| Ưu tiên | Công việc | Bằng chứng hoàn tất |
|---|---|---|
| 1 | Hai máy nguồn và một máy nhận trên LAN thật | Mỗi máy ghi IP/JDK; nguồn có cùng ID; máy nhận đủ hash; JSON/CSV và ảnh UI |
| 2 | Rút mạng/tắt một nguồn, tắt toàn bộ nguồn, khởi động lại máy nhận | Không quay về 0; có WAITING; tải tiếp; hash khớp; thu minh chứng từng tình huống |
| 3 | So sánh một nguồn/hai nguồn và hai thuật toán | Nhiều lượt tệp mới, cùng điều kiện; ghi rõ giới hạn băng thông, khối từng nguồn, khoảng thời gian đo |
| 4 | Chốt hồ sơ giữa kỳ | Phân công/timeline thực tế; bổ sung HTTPS, hủy phiên và các phần tối ưu vào slide V2 hoặc bản slide mới |
| 5 | Nâng cao nếu còn thời gian | Lập lịch theo tốc độ/độ trễ nguồn, giới hạn upload, quản lý chứng thư và phân quyền |

Khi đo, dùng thư mục dữ liệu/phiên mới hoặc xóa phiên thử rồi tải lại để tránh tái sử dụng tệp hoàn tất. Thu minh chứng sau mỗi lượt. Không dùng số loopback để kết luận hiệu năng LAN; không mặc định hai nguồn nhanh gấp đôi.
