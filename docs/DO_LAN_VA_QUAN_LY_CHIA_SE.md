> Cập nhật hiện hành 15/12/2026. Bộ mới đạt 282 assertion, dashboard mạng và slide V3 đã có. Các số kiểm tra trong nội dung dưới ghi theo giai đoạn lịch sử. Xem [tổng kết hiện hành](TONG_KET_HOAN_THIEN_GIUA_KY.md).

# Đo nhiều lượt và quản lý chia sẻ — 13/12/2026

Mã mới bổ sung công cụ so sánh A, B và A+B bằng các node nhận độc lập, cùng điều khiển bật/ngừng chia sẻ theo từng tệp. VS Code/NetBeans vẫn chạy lớp Main như trước.

## Ngừng hoặc bật lại chia sẻ

Trong mục **02 / Chia sẻ tệp**, mỗi tệp có trạng thái và nút **Ngừng chia sẻ / Bật chia sẻ**. Phiên tải có khối hợp lệ cũng có nút này trong vùng tiến độ.

- Ngừng chia sẻ chặn ID trên danh mục, manifest, availability và endpoint chunk. Các yêu cầu đã bắt đầu có thể hoàn tất; các yêu cầu mới không lấy được tệp.
- Không xóa tệp nguồn, chunk hoặc tệp tải hoàn tất. Phiên tải vẫn có thể tiếp tục nhận dữ liệu nếu chưa xong.
- Lựa chọn được lưu trong `data/sharing.properties` của node. ID bị tắt và đường dẫn tệp nguồn bị tắt được giữ qua lần khởi động. Tệp ở cùng đường dẫn vẫn tắt khi nội dung bị sửa rồi ứng dụng mở lại.
- Áp dụng cho cả công bố thủ công và auto-seed của cùng ID. Nút Bật chia sẻ hoặc công bố lại tệp là hành động bật lại rõ ràng.
- Khi công bố lại một đường dẫn đã đổi nội dung, metadata công bố cũ của đường dẫn đó được thay bằng metadata mới. Không sửa/xóa byte trong tệp nguồn. Một phiên tải độc lập còn giữ bản cũ đúng hash vẫn là một bản dữ liệu riêng.
- API quản trị: `POST /api/sharing`, form `id`, `enabled=true|false`, yêu cầu localhost/Host đúng và token như các API khác. ID phải tồn tại trên node.

## Chuẩn bị hai nguồn

Trên A và B, công bố **cùng nội dung tệp**; SHA-256/ID phải giống nhau. Tên tệp có thể khác. Mỗi nguồn phải cho máy nhận truy cập được endpoint peer. Dùng tệp có ít nhất vài khối, chẳng hạn 16–64 MiB, để quan sát đóng góp từ hai nguồn.

Trước khi chạy, hai nguồn phải hoạt động và đang chia sẻ ID đó. Công cụ đọc manifest từ cả hai để kiểm tra kích thước/hash khối nhất quán. Không tự công bố tệp hoặc thay cấu hình các máy nguồn.

Trên máy nhận, mở PowerShell tại thư mục project; thay IP ví dụ và chuỗi ID bằng giá trị thật:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\benchmark-lan.ps1 -SourceA http://192.168.1.10:8080 -SourceB http://192.168.1.11:8080 -FileId "THAY_BANG_SHA256_64_KY_TU" -Runs 3
```

Mặc định chạy ba điều kiện:

| Case | Nguồn được cấu hình |
|---|---|
| a | Chỉ A |
| b | Chỉ B |
| ab | A và B |

Mỗi điều kiện lặp 3 lần, tổng 9 lượt. Thứ tự được xoay giữa các lần lặp: A/B/AB, B/AB/A, AB/A/B. Đây là cách giảm lệch do thứ tự, không loại bỏ hoàn toàn ảnh hưởng cache hoặc nhiễu Wi-Fi.

Mỗi lượt dùng một node nhận mới, cổng localhost ngẫu nhiên và thư mục dữ liệu mới; không chạm `data/` của ứng dụng đang mở. Sau mỗi lượt node thử được dừng. Không cần đóng giao diện chính để chạy công cụ; không build lại JAR đang được tiến trình khác sử dụng.

## Các lựa chọn

| Tham số PowerShell | Mặc định / ý nghĩa |
|---|---|
| -Runs | 3, cho phép 1–20 lần mỗi điều kiện |
| -Cases | 'a,b,ab'; có thể chọn 'a,ab' hoặc một điều kiện để chạy thử |
| -TimeoutSeconds | 300, thời gian chờ hoàn tất mỗi lượt; việc xử lý timeout mạng/dừng node có thể kéo dài thêm |
| -Scheduler | rarest-first hoặc round-robin |
| -DownloadLimitKiB | 0 = không giới hạn; dùng cùng giá trị cho mọi lượt |
| -OutputDirectory | benchmark-results; tạo thư mục con run-* mới, không ghi đè lượt cũ |
| -TlsKeyStore / -TlsTrustStore | PKCS12 của máy nhận khi dùng HTTPS/mTLS |

Ví dụ chỉ so sánh A với A+B bằng thuật toán cũ, 2 lượt mỗi điều kiện:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\benchmark-lan.ps1 -SourceA http://192.168.1.10:8080 -SourceB http://192.168.1.11:8080 -FileId "THAY_BANG_SHA256_64_KY_TU" -Cases 'a,ab' -Runs 2 -Scheduler round-robin
```

Khi dùng HTTPS, cả hai URL phải là https nếu cấp cấu hình TLS riêng. Thêm `-TlsKeyStore .tls/receiver/node.p12 -TlsTrustStore .tls/receiver/trusted.p12`; script hỏi mật khẩu ẩn hoặc dùng LAN_TLS_PASSWORD. Truststore cần tin chứng thư nguồn, SAN phải khớp IP/DNS trong URL. Nếu nguồn yêu cầu mTLS, khóa/chứng thư máy nhận cần được nguồn tin cậy. Đã kiểm tra công cụ với một nguồn bắt buộc mTLS. Không bỏ kiểm tra trust/hostname.

Công cụ cần JDK 21+, không thêm thư viện runtime. Có thể gọi trực tiếp:

```powershell
java -cp target/lan-transfer.jar vn.doan.laptrinhmang.Benchmark --source-a http://IP_A:8080 --source-b http://IP_B:8080 --id SHA256_TEP --runs 3 --out benchmark-results
```

## Kết quả và cách đọc

Đường dẫn thực được in ở dòng **Benchmark results**. Trong mỗi `benchmark-results/run-*/`:

- `report.json`: cấu hình, nguồn, metadata tệp, số lượt dự kiến/đã thực hiện, trạng thái complete, kết quả từng lượt và tổng hợp median.
- `trials.csv`: bảng số liệu để mở Excel; tên tệp bắt đầu bằng ký tự công thức được xử lý an toàn trong CSV.
- `01-a/trial.json`, `02-b/trial.json`, ...: kết quả hash độc lập và snapshot môi trường/thống kê/nhật ký của lượt đó.
- `*/node/`: dữ liệu nhận thật của từng lượt; được giữ để nhóm kiểm tra. Công cụ kiểm tra dung lượng trống trước khi chạy, dự trù cả chunk và tệp ghép của các lượt.

Điểm bắt đầu đo là trước yêu cầu tải; kết thúc khi COMPLETED và checkpoint đã lưu. Bao gồm lấy manifest trong yêu cầu tải, truyền, giới hạn tốc độ, ghép và hash của ứng dụng. Không gồm khởi tạo node, cấu hình ban đầu, bước đọc manifest kiểm tra hai nguồn trước toàn bộ thí nghiệm hoặc lần hash độc lập sau hoàn tất. Poll 25 ms gây sai số lượng tử nhỏ, rõ nhất với tệp rất nhỏ.

Mỗi tệp hoàn tất được đọc lại để kiểm tra kích thước và SHA-256 độc lập. Lượt thất bại/timeout không có throughput thành công và không được đưa vào median so sánh. JSON phân biệt không thực hiện hash với hash sai.

`comparisonEligible` chỉ đúng khi lượt thành công và đúng nguồn dự kiến đã cung cấp khối: A cho case a, B cho case b, **cả A và B** cho case ab. Nếu A hỏng và B tải hết tệp trong case ab, tệp vẫn hợp lệ nhưng lượt không được tính là phép đo hai nguồn cùng đóng góp. Báo cáo giữ kết quả đó thay vì tự gán tăng tốc.

`twoSourceSpeedupVsA` là tỷ số median MiB/s của các lượt ab hợp lệ so với a hợp lệ; null nếu thiếu nhóm số liệu đủ điều kiện. Giá trị có thể nhỏ hơn 1. Không mặc định hai nguồn nhanh gấp đôi. Khởi chạy mới tạo thư mục khác; báo cáo trước đó không bị ghi đè. Có lượt thất bại thì lệnh trả mã khác 0, nhưng vẫn ghi các kết quả đã thu được; lỗi preflight đầu vào/nguồn có thể dừng trước khi tạo thư mục lượt đo.

`scope=loopback-addresses` khi cả hai URL là loopback; trường hợp còn lại chỉ ghi user-configured-addresses. `physicalHostsVerified` vẫn false: công cụ không thể suy ra số máy vật lý từ URL. Nhóm cần ghi topology/IP thật và ảnh minh chứng. Kết quả cùng máy không phải benchmark LAN nhiều máy.

## Kiểm chứng đã thực hiện

- Đã chạy đủ 35 + 55 + 47 + 66 + 59 = **262 assertion đạt**, exit code 0 trên JDK 21.
- Kiểm thử mới dùng HTTP/node thật: ngừng chia sẻ, giữ tệp gốc, giữ trạng thái qua khởi động, nội dung ở đường dẫn thay đổi không tự bật, auto-seed bị chặn, công bố lại loại metadata cũ.
- Benchmark: nhiều lượt, thứ tự xoay, thư mục nhận riêng, hash độc lập, CSV, giữ thư mục cũ, timeout vẫn ghi báo cáo, một nguồn thực sự đóng góp không bị ghi là tăng tốc hai nguồn.
- Script PowerShell đã chạy qua JAR trên HTTP, HTTPS/mTLS và timeout; đã kiểm tra đường dẫn có dấu cách. Lượt thử CLI: `target/benchmark-cli-check-61b29d5e`.
- Cú pháp JavaScript/PowerShell hợp lệ. Chưa xác nhận bấm nút trực tiếp bằng công cụ trình duyệt hoặc thử giữa các máy vật lý khác nhau.

## Hoàn tất đồ án theo đề tài

1. Chuẩn bị A/B/R trên LAN thật. Kiểm tra IP, Java, cổng TCP/UDP và cùng ID. Dùng ngừng/bật chia sẻ để minh họa việc thiếu một nguồn; sau đó thử mất kết nối mạng thật.
2. Chạy benchmark nhiều lượt trên cùng điều kiện. Ghi Wi-Fi/Ethernet, kích thước tệp, tốc độ giới hạn, thuật toán và số khối mỗi nguồn. Dùng số thực, kể cả khi hai nguồn không nhanh hơn.
3. Thử tắt toàn bộ nguồn, mở lại một nguồn, khởi động lại máy nhận. Thu JSON/CSV bằng collect-evidence.ps1 -VerifyFiles cùng ảnh UI; dùng PHIEU_KIEM_THU_LAN.md.
4. Chốt đóng góp/timeline thật và cập nhật slide. PPTX/HTML V2 vẫn là bản cũ; khi trình bày phải bổ sung HTTPS, hủy phiên, tối ưu và minh chứng mới.

Các chức năng nâng cao như chọn nguồn theo tốc độ đo, giới hạn upload hay quản lý cấp/thu hồi chứng thư có thể làm sau; không tự coi chúng là yêu cầu bắt buộc của Excel.
