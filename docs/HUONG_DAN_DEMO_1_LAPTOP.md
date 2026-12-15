# Trình diễn ba node trên một laptop

**Để tái hiện lần F6 đã ghi nhận**, dùng [demo V9](KICH_BAN_DEMO_V9.md). Quy trình cũ dưới đây bật B trước khi dừng R và bật cả A sau restart. Trong V9, dừng R trước, mở lại R rồi chỉ bật B.

Dành 4–5 phút. A và B chia sẻ cùng tệp. R tải, khôi phục và kiểm tra tệp. Đây là ba JVM trên loopback. [Phiếu nhanh](PHIEU_NHANH_DEMO.md) dùng khi chiếu.

## Chọn một cách chạy

**PowerShell** phù hợp khi cần bật tắt bằng một chữ. Mở hai cửa sổ, chuyển cả hai tới gốc dự án. Kiểm tra cổng theo [hướng dẫn F6](HUONG_DAN_NETBEANS_F6.md), dành ít nhất 1 GiB trống. Khi không có node chiếm cổng, chạy ở cửa sổ 1 với JAR đã cập nhật.

~~~powershell
Set-Location -LiteralPath 'D:\DoAnLapTrinhMang'
.\demo.ps1 -SizeMiB 128 -FirstPort 8081
~~~

Chờ dòng **Session data**, sao chép đường dẫn. [Script](../demo.ps1) tạo một phiên mới trong demo-data, kiểm tra UDP và danh mục rồi chờ A/B/R/Q. Mở [A](http://127.0.0.1:8081), [B](http://127.0.0.1:8082), [R](http://127.0.0.1:8083) tại máy này. Kiểm tra từng Web có đúng cổng và kho.

| Node | Cổng TCP và UDP | Kho trong phiên script | Kho F6 ở gốc |
|---|---:|---|---|
| A | 8081 | source-a | data-netbeans-A |
| B | 8082 | source-b | data-netbeans-B |
| R | 8083 | receiver | data-netbeans-R |

**NetBeans** dùng [ba profile F6](HUONG_DAN_NETBEANS_F6.md). Khi chọn F6, bỏ qua lệnh demo.ps1. Mỗi lần bảng dưới yêu cầu tắt, dùng Stop đúng Output. Khi bật, chọn lại đúng profile → F6. Với script, nhập chữ rồi Enter, chờ xác nhận trước khi nhập tiếp. Mỗi chữ đảo trạng thái một node.

<a id="web"></a>
## Thao tác tại tab R

| Bước | Thao tác | Quan sát và giải thích |
|---|---|---|
| 1–2 | Khởi động ba node, mở ba tab như trên. | Nhìn dòng Data của từng tiến trình. |
| 3 | Tự tìm node LAN → Cổng của các node → `8081-8082` → **Tìm node**. | Đọc số node tìm thấy trong thông báo. Ô nguồn có thể đã được điền sẵn. |
| 4 | Giữ hai dòng `http://127.0.0.1:8081` và `http://127.0.0.1:8082` → **Lưu nguồn** → **Tìm tệp**. | Một mục có hai nguồn. Tệp script là sample-demo.bin, F6 là sample-128MiB.bin. Ứng dụng gộp theo SHA-256. |
| 5 | Điều chỉnh tải → **Theo thứ tự, luân phiên nguồn** → nhập `1024` KiB/s → **Lưu điều chỉnh** → **Tải tệp**. | Đợi cột Khối đã lưu của cả hai lớn hơn 0. |
| 6–7 | Tắt A bằng `A`. | Chờ B tăng thêm vài khối. |
| 8–9 | Tắt B bằng `B` khi còn nhiều khối. | Chờ **Chờ nguồn** (WAITING). Ghi số khối, xem số yêu cầu thử lại tăng. |
| 10–11 | Bật lại B bằng `B`. | R tự trở về Đang tải. Ghi tổng, số khối A và B trước khi dừng R. |
| 12–13 | Nhập `R`, đợi dừng rồi nhập `R` lần nữa. Đợi Web hoạt động → F5. | **Tạm dừng** (PAUSED). Kiểm tra cùng kho, số khối hợp lệ và đóng góp. Có thể thêm khối giữa lúc đọc và lúc dừng. |
| 14 | Bật lại A bằng `A`. Tại R nhấn **Tiếp tục** của đúng phiên. | Đợi **Hoàn tất** (COMPLETED), 128/128. So SHA-256 ở dưới. |
| 15 | So hai dòng Khối đã lưu, Byte hợp lệ tích lũy và phạm vi lịch sử. | Với lượt sạch này, A + B = 128, tổng 134 217 728 byte, complete. Tỷ lệ mỗi nguồn có thể thay đổi. |

## Kiểm tra độc lập ở cửa sổ 2

Chọn **một** cặp biến. Với script, dán thư mục Session data, không thêm dấu nháy.

~~~powershell
$dir = Read-Host 'Session data'
$src = Join-Path $dir 'sample-demo.bin'
$dest = Join-Path $dir 'receiver\downloads'
~~~

Với F6, đứng tại gốc dự án.

~~~powershell
$src = '.\data-netbeans-A\shared\sample-128MiB.bin'
$dest = '.\data-netbeans-R\downloads'
~~~

Chạy chung đoạn sau. Đối chiếu đường dẫn đầu ra trên R nếu có nhiều bản.

~~~powershell
$files = @(Get-ChildItem -LiteralPath $dest -File -Filter ('*-' + (Split-Path $src -Leaf)))
if ($files.Count -ne 1) { throw 'Kiểm tra lại đúng tệp đầu ra của phiên' }
Get-FileHash -LiteralPath $src,$files[0].FullName -Algorithm SHA256
($files[0].Length -eq 134217728) -and ((Get-FileHash $src).Hash -eq (Get-FileHash -LiteralPath $files[0].FullName).Hash)
~~~

Đợi True. Lưu số liệu trước khi dọn khối. Nếu thiếu lịch sử, ghi nguyên chênh lệch và xem [báo cáo restart](BAO_CAO_KHAC_PHUC_RESTART.md). Kết thúc bằng `Q` rồi Enter tại script hoặc Stop từng Output F6. Giữ nguyên thư mục để đối chiếu.
