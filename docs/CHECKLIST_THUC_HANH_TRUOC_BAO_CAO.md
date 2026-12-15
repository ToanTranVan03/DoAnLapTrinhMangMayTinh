# Checklist thực hành trước báo cáo

Chưa đánh dấu hộ các việc cần nhóm thực hiện. Mỗi lần tập ghi người làm, thời gian, cấu hình và kết quả thật. Phương án thời lượng 10/15 phút là đề xuất, cần hỏi lại giảng viên.

## Chuẩn bị mẫu luyện tập ngắn

Demo-control mặc định là 128 MiB /1024 KiB/s /round-robin. Để tập trong 2–3 phút, tạo mẫu riêng 10 MiB và trên UI R đặt **256 KiB/s**, round-robin. Đây là cấu hình tập mới, không thay số liệu ảnh cũ.

Tại root project, chỉ tạo trong demo-data bị Git bỏ qua:

~~~powershell
New-Item -ItemType Directory -Force demo-data/defense-practice/source-A,demo-data/defense-practice/source-B | Out-Null
$practiceRoot=(Resolve-Path demo-data/defense-practice).Path
$practiceFile=Join-Path $practiceRoot 'source-A/sample-10MiB.bin'
if (Test-Path -LiteralPath $practiceFile) { throw 'Mau da co: dung lai file cu hoac chon thu muc moi, khong ghi de.' }
$practiceBytes=New-Object byte[] 10485760
$practiceRng=[Security.Cryptography.RandomNumberGenerator]::Create()
try { $practiceRng.GetBytes($practiceBytes) } finally { $practiceRng.Dispose() }
[IO.File]::WriteAllBytes($practiceFile,$practiceBytes)
Copy-Item -LiteralPath $practiceFile -Destination (Join-Path $practiceRoot 'source-B/sample-10MiB.bin')
Get-FileHash -LiteralPath $practiceFile -Algorithm SHA256
~~~

Công bố từng đường dẫn nguồn trên A/B. R chọn đúng sample-10MiB.bin và ID vừa tạo; không nhầm mẫu 128 MiB hay phiên đã hoàn tất. Tệp ngẫu nhiên mới có hash khác JSON kiểm chứng của lượt trước. Không công khai tệp mẫu dung lượng lớn.

## Một máy Windows

- [ ] Kiểm JDK 21+, java/javac/jar và Java Extension Pack nếu dùng F5.
- [ ] Chốt cấu hình đang dùng: dung lượng, hash, cap, scheduler, cổng, data.
- [ ] Dừng đúng tiến trình trước clean build nếu JAR bị khóa; không kill mọi java.exe.
- [ ] Chạy build/test khi tập kỹ thuật; xem kết luận đủ 7 suite, không đọc riêng chữ FAIL của trial cố ý.
- [ ] Start/Status bằng demo-control.ps1, xác nhận A8081/B8082/R8083.
- [ ] Mở ba tab đúng cổng; không khởi chạy thêm cùng cổng trong IDE.
- [ ] Công bố cùng nội dung ở A/B, kiểm ID bằng nhau.
- [ ] Tìm node UDP thật → Lưu nguồn → Tìm tệp.
- [ ] Chọn cap/lịch và bấm Lưu; kiểm phản hồi thành công.
- [ ] Bắt đầu tải, đợi cả hai hàng có byte >0 rồi mới nói đã tải đa nguồn.
- [ ] StopA khi còn thiếu, quan sát lỗi và B tiếp tục; StopB để WAITING.
- [ ] Giữ B tắt cho đến khi mọi người đã thấy WAITING; rồi StartB.
- [ ] Pause sớm khi vẫn còn thiếu, RestartR cùng data; chỉ khối đã rehash và PAUSED.
- [ ] Resume; đợi COMPLETED và đối chiếu hash đầu ra bằng Get-FileHash.
- [ ] Chia sẻ lại từ R bằng receiver chưa có phiên cũ; kiểm nguồn duy nhất và hash.
- [ ] Ghi rõ kết quả thật; nếu không kịp chạy hết thì ghi phần chưa làm.

Tập theo trạng thái, không bấm máy móc theo giây. Mẫu 10 MiB ở 256 KiB/s truyền khoảng hơn 40 giây khi mạng tốt, chưa tính chờ nguồn/pause. Không dùng con số đó làm bảo đảm thời gian.

## Ba máy LAN

- [ ] Ghi tên vai A/B/R, IP thật, JDK, loại kết nối và cap/lịch.
- [ ] Mỗi máy có kho riêng; bind 0.0.0.0 hoặc IP giao diện phù hợp.
- [ ] Kiểm không bị Wi-Fi client isolation; chỉ cho phép cổng cần thiết trên mạng Private.
- [ ] Không tắt toàn bộ firewall để né lỗi.
- [ ] Mỗi người mở UI qua localhost trên máy mình; R lưu URL IP nguồn.
- [ ] Thử UDP và lưu kết quả riêng. Nếu nhập IP thủ công, ghi discovery chưa đạt.
- [ ] Thử A/B cùng nội dung, nguồn tắt/bật, R restart, hash độc lập.
- [ ] Nếu dùng TLS, SAN đúng IP/DNS, truststore đúng, không chia sẻ private key.
- [ ] Điền PHIEU_KIEM_THU_LAN.md sau khi làm; không sao kết quả loopback vào phiếu.
- [ ] Benchmark A/B/A+B nhiều lượt, receiver sạch, đọc comparisonEligible và góp nguồn.

## Wireshark của chính ứng dụng nhóm

- [ ] Được phép bắt trên máy/mạng dùng thử; không thu lưu lượng người khác không cần thiết.
- [ ] LAN thật chọn adapter đang truyền; cùng máy chọn giao diện loopback phù hợp/Npcap đã cài.
- [ ] Bắt từ trước khi mở kết nối mới; không khẳng định mỗi GET có handshake mới.
- [ ] Dùng display filter tcp.port == 8081 || tcp.port == 8082 || tcp.port == 8083 cho demo HTTP.
- [ ] Dùng udp.port == 8081 || udp.port == 8082 || udp.port == 8083 rồi bấm Tìm node.
- [ ] Tìm SYN, SYN-ACK, ACK của cùng TCP stream; ghi seq/ack tương đối.
- [ ] Chỉ GET /peer/... và HTTP response ở HTTP; TLS thì không đọc được plaintext nếu chưa có cơ chế giải mã hợp lệ.
- [ ] Chỉ nonce discovery trong payload thực tế; phân biệt yêu cầu/đáp và port.
- [ ] Với HTTPS dùng cổng thật (ví dụ 8443), chụp handshake/certificate khi quan sát được, không gán dữ liệu minh họa là capture.
- [ ] Che token, path cá nhân và dữ liệu không liên quan khi chia sẻ ảnh. Không push PCAP thô chưa rà.
- [ ] Đối chiếu hướng dẫn Wireshark của repository; chưa thấy đủ thì ghi chưa kiểm chứng.

## PowerPoint và HTML

- [ ] Dùng V3 hiện hành, 22 slide; không nhầm V2/archive.
- [ ] Chạy F5 từ đầu đến cuối trong PowerPoint thực trên máy báo cáo.
- [ ] Kiểm font tiếng Việt, khung chữ, ảnh nhúng và sơ đồ không tràn.
- [ ] Slide 14: nói rõ mặc định rarest-first nhưng demo dùng round-robin.
- [ ] Slide 17: phân biệt ảnh cũ 2048 với live mặc định 1024 KiB/s.
- [ ] HTML offline mở cùng cấu trúc thư mục ảnh; thử không có Internet.
- [ ] Thử phím chuyển slide, notes, full screen và thoát ra tab demo.
- [ ] Chạy đồng hồ cả hai phương án; cắt câu phụ thay vì nói quá nhanh.

## Word

- [ ] Mở Word/LibreOffice thật; Ctrl+A rồi F9 để cập nhật trường nếu phù hợp.
- [ ] Kiểm từng trang: font, dấu tiếng Việt, lề, TOC, page number, hình/caption, bảng.
- [ ] Kiểm ảnh cao không bị tách caption hoặc đẩy trang bất thường.
- [ ] Ghi cấu hình ảnh và mặc định demo rõ ràng; 342 assertion/22 slide/13 SVG/45+15 câu.
- [ ] Phân biệt đề xuất phân công với đóng góp thật.
- [ ] Nếu xuất PDF, xem lại từng trang PDF; không coi XML valid là kiểm trực quan.
- [ ] Môi trường hiện thiếu Word/LibreOffice nên các ô này chưa được tự động đánh đạt.

## Máy chiếu và thiết bị

- [ ] Thử đúng cáp/adapter, tỉ lệ 16:9, độ phân giải và chế độ duplicate/extend.
- [ ] Nhìn từ cuối phòng: byte nguồn, trạng thái, chữ chú giải có đọc được không?
- [ ] Giữ trình duyệt 100% để bố cục đúng; phóng vùng cần nói khi chữ nhỏ.
- [ ] Tắt thông báo cá nhân bằng cài đặt của mình trước buổi; đóng tab không liên quan.
- [ ] Cắm nguồn, không để sleep giữa demo; kiểm màn hình khóa theo quy định máy.
- [ ] Có bản slide/HTML/Word offline và ảnh thật dự phòng.

## Kiến thức của từng thành viên

- [ ] Toàn: giải thích route, bind/localhost, mô hình tầng và UDP so với HTTP.
- [ ] Huy: vẽ đúng handshake, HTTP response, manifest/hash, TLS/mTLS.
- [ ] Tú: phân biệt order/candidates, 4 worker, retry/failover/WAITING và phục hồi.
- [ ] Vũ: chứng minh đóng góp thật, đọc cap/trung bình, log khác PCAP và loopback khác LAN.
- [ ] Cả bốn: đi được một chunk từ request đến đĩa, tìm đúng method và nói rõ phần chưa kiểm chứng.
- [ ] Mỗi người trả lời ít nhất ba câu ngoài phần mình; đổi vai điều khiển demo một lần.

## Dự phòng khi LAN không hoạt động

1. Ghi đúng lỗi: không tìm được UDP hay không kết nối HTTP; kiểm IP/cổng/bind/firewall có giới hạn.
2. Nếu discovery lỗi, nhập URL peer thủ công. Nói rõ phần UDP chưa chứng minh.
3. Nếu các máy không liên lạc được, chuyển demo loopback đã chuẩn bị. Nói rõ đang chạy cùng máy, không gọi đó là LAN thật.
4. Dùng ảnh/video thật của lượt đã chạy nếu có; ghi ngày/cấu hình, không đóng giả đang truyền.
5. Không thay kiến trúc, tắt kiểm TLS hoặc vô hiệu hóa firewall toàn máy ngay trong giờ báo cáo.

## Dự phòng khi demo lỗi

| Triệu chứng | Xử lý và lời giải thích |
|---|---|
| Address already in use | Dừng đúng phiên đang giữ cổng hoặc dùng cấu hình khác; không chạy lặp F5 |
| Không có tệp | Kiểm nguồn đã công bố, Lưu nguồn, Tìm tệp và ID |
| Không có hai đóng góp | Đợi đủ khối, kiểm cả hai nguồn; chưa chứng minh thì không tuyên bố |
| WAITING không hiện ngay | Đợi timeout/poll và một lượt không tiến triển; không sửa chữ trên ảnh |
| Tệp xong quá sớm | Dùng dữ liệu mới/kho nhận sạch hoặc cap thấp trước lượt tiếp; không giả mất nguồn |
| Restart thấy 0 khối | Kiểm cùng data/ID và hash chunk; giữ log để điều tra |
| TLS lỗi | Kiểm SAN/trust/thời hạn/client cert; không tắt hostname verifier |
| Hết thời gian | Dừng thao tác, giải thích kết quả đã thấy và mở bằng chứng trước; nêu phần chưa làm |
| Hash không khớp | Không đánh hoàn tất bằng lời; giữ dữ liệu/log, chuyển sang giải thích cơ chế kiểm lỗi |

Sau buổi tập, ghi ba mục: điều đã quan sát thật, điều chưa làm được, việc cần kiểm lại. Không tự push tài liệu hay dữ liệu thử khi chưa có yêu cầu mới.
