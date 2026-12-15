# Demo phục hồi 128 MiB trên NetBeans 22

**Toàn thao tác, Vũ giải thích ở slide 26–31.** Dành riêng 4–5 phút cho thao tác và chờ truyền. Mười hai phút nói và phần hỏi đáp tính riêng. Khi dùng ảnh, thông báo rõ đây là [lần chạy đã ghi nhận](THUC_NGHIEM_NETBEANS_F6.md).

## Chuẩn bị trước buổi báo cáo

1. Cắm nguồn, mở PDF dự phòng và thử máy chiếu. Mở PowerShell ở gốc dự án. Kiểm tra cổng bằng hai dòng sau. Nếu cổng đã có chủ, đối chiếu Output trước khi thao tác. Không dừng JVM không thuộc lượt trình diễn.

~~~powershell
Get-NetTCPConnection -State Listen -LocalPort 8081,8082,8083 -ErrorAction SilentlyContinue
Get-NetUDPEndpoint -LocalPort 8081,8082,8083 -ErrorAction SilentlyContinue
~~~

2. **Phiên gốc đã hoàn thành.** Giữ nguyên tệp, checkpoint và kho cũ. Để diễn lại bằng F6 trên máy này, chọn một bộ mẫu khác chưa có phiên ở R. Có thể dùng hai bản có sẵn tại `demo-data\product-live\source-A` và `demo-data\product-live\source-B` nếu kiểm tra thấy cùng băm và khác ID đã hoàn thành. Không khởi động thêm demo-control trên cùng cổng. Chỉ dùng hai bản đó cho lần diễn mới. Ở máy mới chưa có cả ba kho, chạy `.\prepare-netbeans-demo.ps1` một lần trước F6.
3. Mở Apache NetBeans 22 → File → Open Project → chọn thư mục có pom.xml. Trong Projects chọn DoAnLapTrinhMang làm Main Project. Mở Window → Output. Ghi lại đường dẫn Data của mỗi JVM. Xem [cấu hình F6](HUONG_DAN_NETBEANS_F6.md) nếu thanh cấu hình chưa hiện.

| Lần chạy | Chọn Set Configuration rồi nhấn F6 | Trang Web | Dòng Data kết thúc bằng |
|---|---|---|---|
| 1 | RunSourceA | http://127.0.0.1:8081 | data-netbeans-A |
| 2 | RunSourceB | http://127.0.0.1:8082 | data-netbeans-B |
| 3 | RunReceiverR | http://127.0.0.1:8083 | data-netbeans-R |

Giữ cả ba cửa sổ Output chạy. Khi dùng mẫu khác, ở Web A và B nhập đường dẫn tuyệt đối đến từng bản tương ứng vào Chia sẻ tệp → **Công bố tệp**. Xác nhận ID của mẫu sắp tải trước khi bấm. Không chọn bằng tên nếu hai mục trùng tên.

## Trong lúc trình bày

| Slide | Toàn thao tác | Vũ chỉ vào kết quả |
|---|---|---|
| 26 | Mở R. Kiểm tra hai URL ở Nguồn trong LAN. Nếu cần, nhập 8081-8082 vào Tự tìm node LAN → Tìm node. Giữ đúng hai URL loopback → Lưu nguồn → Tìm tệp. | Hai nguồn, một nội dung. Chỉ báo UDP thành công nếu thông báo hoặc log của lần diễn xác nhận. |
| 26 | Chọn **Theo thứ tự, luân phiên nguồn** (round-robin), nhập **1024** KiB/s → Lưu điều chỉnh → Tải tệp. | Đợi cả hai dòng Khối đã lưu tăng. |
| 27 | Stop tại Output A (8081). Đợi B tăng vài khối. Stop tại B (8082) khi vẫn còn nhiều khối thiếu. | Đợi **Chờ nguồn** (WAITING). Ghi tổng K và đóng góp a, b. Không đợi đúng 116 mới dừng. |
| 28 | Khi cả hai nguồn vẫn tắt, Stop tại R. Đợi 8083 trống. Chọn RunReceiverR → F6, so Data rồi F5 trên trang R. | **Tạm dừng** (PAUSED), dòng RECOVERY, nút Tiếp tục. So số khối và từng nguồn với mốc trước. |
| 29 | Chỉ chọn RunSourceB → F6. Đợi B công bố lại đúng ID. Ở R nhấn **Tiếp tục**. Giữ A tắt. | Đợi **Hoàn tất** (COMPLETED). Trong phiên sạch, B cấp thêm 128 − K khối. Mốc đã ghi là 86 → 98 và A giữ 30. |
| 30 | Chạy lệnh băm phía dưới. | So độ dài, tên và toàn bộ mã SHA-256. |
| 31–32 | Trở lại PowerPoint. Vũ nêu giới hạn, mời Toàn kết luận. | Phân biệt 7 + 5 khối của lượt F với 116 + 12 của ảnh NetBeans. |

## Đối chiếu tệp bằng PowerShell

Mở PowerShell tại gốc. Đoạn dưới mặc định kiểm tra đúng ba tệp đã ghi nhận. **Nếu vừa dùng mẫu khác**, đổi hai dòng đầu thành đường dẫn A và B đã công bố, rồi kiểm tra tên đầu ra hiển thị trên R. Mã tính tự động theo mẫu, không cố định số liệu của ảnh.

~~~powershell
$a = '.\data-netbeans-A\shared\sample-128MiB.bin'
$b = '.\data-netbeans-B\shared\sample-128MiB.bin'
$id = (Get-FileHash -LiteralPath $a -Algorithm SHA256).Hash.ToLowerInvariant()
$r = Join-Path '.\data-netbeans-R\downloads' ($id.Substring(0,12) + '-' + (Split-Path $a -Leaf))
$rows = foreach ($path in $a,$b,$r) {
    $file = Get-Item -LiteralPath $path -ErrorAction Stop
    $hash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
    [pscustomobject]@{File=$file.FullName; Bytes=$file.Length; SHA256=$hash; Match=($hash -eq $id -and $file.Length -eq 134217728)}
}
$rows | Format-List
~~~

Cần đủ ba dòng Match=True và đúng ID phiên vừa chạy. [CSV](SHA256_NETBEANS_F6.csv) chỉ dành cho phiên gốc.

## Đối chiếu JSON sau hoàn tất

Sau khi đã lưu kết quả băm, nếu muốn tái hiện lần mở lại thứ hai, dừng riêng R của buổi diễn, mở lại RunReceiverR đúng kho và nhấn F5. Kiểm tra trạng thái Hoàn tất. Ở mục Điều chỉnh tải, bấm **Xuất minh chứng JSON**. Lưu riêng tư vì JSON có thể chứa địa chỉ mạng và đường dẫn cục bộ.

So jobs theo ID, đối chiếu completedChunks, sources, received và thời điểm collectedAt. Trong bản đã ghi, R xác minh lại 116 khi đang tải dở, rồi xác minh lại 128 sau khi hoàn tất. Các trường process chỉ thuộc JVM hiện tại. Ở lần mở lại sau cùng, số byte mới bằng 0 trong khi tổng cả phiên vẫn đủ 128 MiB. Xem [bảng mốc thời gian](THUC_NGHIEM_NETBEANS_F6.md).

## Phương án dự phòng

| Tình huống | Cách xử lý |
|---|---|
| Cổng bận | Dùng đúng lượt đã xác định chủ sở hữu hoặc chọn ba cổng trống với demo.ps1. Nêu rõ nếu chuyển sang CLI. |
| Sai profile | Đóng rồi mở lại project, chọn ID không có khoảng trắng. Kiểm tra -PRunSourceA và Data trong Output. |
| Thiếu nguồn | Nhập mỗi dòng một URL http://127.0.0.1:8081 và http://127.0.0.1:8082. Lưu nguồn rồi Tìm tệp. |
| Chưa công bố | Kiểm tra Web từng nguồn và /peer/catalog. Công bố đúng đường dẫn, kiểm tra trạng thái chia sẻ và băm. |
| Tải quá nhanh | Lưu giới hạn trước khi tải, kiểm tra ô không bằng 0. Dừng sớm khi hai bên đã cấp khối. |
| Đã có phiên hoàn tất | Đổi sang bộ mẫu khác ID như mục chuẩn bị. Đổi tên cùng nội dung vẫn giữ nguyên ID. |
| Máy chiếu khó đọc | Mở PDF trang 26–30 và phóng to số liệu. Nếu mất tín hiệu, kiểm tra đầu vào và chế độ Duplicate. |
| Demo trực tiếp lỗi | Dừng thao tác khi sắp quá giờ. Nêu lỗi quan sát, dùng ảnh 01–06 và CSV đã lưu. Không gọi số liệu lưu trước là kết quả trực tiếp. |

Sau buổi trình diễn, chỉ dừng những phiên do nhóm vừa khởi động. Giữ nguyên dữ liệu để đối chiếu.
