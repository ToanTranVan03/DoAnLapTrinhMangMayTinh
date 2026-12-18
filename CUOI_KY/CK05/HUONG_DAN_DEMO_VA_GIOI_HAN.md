# CK05 — Hướng dẫn chạy và giới hạn

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).

## Chạy lại
Tại PowerShell ở thư mục project:
~~~powershell
.\build.ps1 -Test
python scripts/ck05_ui_acceptance.py
python scripts/ck05_bandwidth_acceptance.py
python scripts/ck05_benchmark.py --repeats 5
~~~
Chạy tuần tự, không chạy thêm benchmark hoặc các bộ UDP discovery song song. Python cần requests, psutil, websockets, Pillow; vẽ biểu đồ dùng matplotlib. Java 21+; Chrome cài cục bộ cho ảnh UI. Công cụ tạo dữ liệu mới trong target và chỉ dừng tiến trình con của nó. Benchmark ghi đè thư mục kết quả cùng tên, cần giữ kết quả trước nếu muốn đối chiếu.

## NetBeans
Mở pom.xml từ project chính; chọn cấu hình RunSourceA/RunSourceB/RunReceiverR, cổng 8081/8082/8083 và kho riêng theo nbactions hiện hành. Chưa nghiệm thu F6 giai đoạn CK05; các kiểm tra thực tế trong báo cáo là CLI và Chrome headless.
Để minh họa thuật toán: trên máy nhận lưu hai peer hợp lệ, chọn Adaptive trong cấu hình truyền; mở Hiệu năng. Quan sát EWMA/điểm/quyết định và số liệu nguồn. Có thể quay về Round-robin hoặc Rarest-first; không tắt xác thực để demo.
Chế độ học tập HTTP chỉ dùng môi trường thử nghiệm cô lập. Chế độ thường dùng giữ HTTPS/TLS/mTLS và ghép nối.

## Hai/ba laptop — cần tự xác minh
Chưa kiểm thử LAN vật lý CK05. Chạy source A/B trên một hoặc hai laptop, receiver trên laptop còn lại; dùng IP LAN thật của nguồn, không dùng localhost cho máy khác. Giữ quản trị truy cập cục bộ; ghép nối/đối chiếu mã trên cả hai máy, không chia sẻ khóa bí mật.
Công bố cùng tệp thử mới trên nguồn; đối chiếu fileId/hash; chọn thuật toán và quan sát. Khi ngắt nguồn, kiểm tra backoff/failover/WAITING; bật lại nguồn và kiểm tra thăm dò. Restart máy nhận rồi Resume; hash độc lập cuối cùng phải khớp.
Không tự mở firewall diện rộng. Chỉ cho phép ứng dụng/cổng thực dùng trên mạng riêng tin cậy; Wi-Fi cô lập thiết bị cần hotspot riêng hoặc mạng cho phép peer-to-peer.

## Các giới hạn
- Chưa nghiệm thu NetBeans GUI hoặc LAN nhiều máy. Có bắt gói Wireshark loopback thật trong bộ tương thích; không thay minh chứng giữa kỳ.
- Benchmark HTTP loopback dùng nguồn Python điều khiển lỗi, không đại diện Windows source Java trên LAN hoặc throughput mTLS.
- Mỗi lượt receiver JVM mới; warmup riêng chỉ làm nóng OS/fixture, không phải warmup JIT của cùng JVM.
- Adaptive thay pipeline completion-driven trong khi hai chế độ cũ giữ batch; phân tích không quy toàn bộ cải thiện cho điểm nguồn.
- Tệp benchmark 8 MiB có chi phí khởi tạo lớn so với dữ liệu; số lượt 5, không suy rộng mọi kích thước.
- Bitmap thiếu/peer cũ dùng chế độ cũ. Auth denial chỉ thử lại theo thao tác xác nhận, không tự bỏ kiểm tra.
- Source score học lại khi restart; bộ đếm lịch sử phục hồi khi checkpoint có metadata. Trace hữu hạn có thể bị cắt; không coi là audit trail đầy đủ.
- Peak và EWMA là chỉ số quan sát ứng dụng; tệp quá nhanh có thể chưa đủ cửa sổ đo.
- Không triển khai CK06; không đóng gói Portable/ZIP, không commit/push trong giai đoạn này.

## Phục hồi UI
Bản sao tối thiểu trước CK05 tại .build/ck05-source-before. Không chép toàn bộ ngược lên source khi có tiến độ mới; đối chiếu từng file cần phục hồi. Không ảnh hưởng tài liệu FINAL_V4 hay ZIP giữa kỳ.

## Các bước IDE chính xác theo cấu hình hiện tại
1. File > Open Project > thư mục project có pom.xml; đặt JDK21+ trong Project Properties > Java Platform, UTF-8.
2. RunSourceA/RunSourceB/RunReceiverR là Maven profile thực trong pom.xml, không phải tệp nbactions riêng. Cổng8081/8082/8083; kho data-netbeans-A/B/R. exec.mainClass=vn.doan.laptrinhmang.Main.
3. exec.appArgs mặc định chỉ có port/bind/data; Main mặc định auto-secure=false. Vì vậy các profile cũ là HTTP loopback học tập, **không gọi là bản bảo mật tự động**. Không dùng kho/bài demo đang chạy để thử CK05.
4. Để thử bảo mật với kho riêng: ghi lại cấu hình Run project hiện tại trong Project Properties > Actions, rồi thay exec.appArgs bằng một trong ba dòng sau khi bạn tự mở ba cửa sổ Output/terminal. Không sửa hoặc xóa cấu hình cá nhân cũ.
~~~text
--auto-secure true --port 21001 --bind 0.0.0.0 --data target/ck05-manual/A
--auto-secure true --port 21002 --bind 0.0.0.0 --data target/ck05-manual/B
--auto-secure true --port 21003 --bind 0.0.0.0 --data target/ck05-manual/R
~~~
5. Admin mở trên chính máy chạy node tại localhost:21001/21002/21003. Endpoint HTTPS/UDP peer31001/31002/31003; bootstrap41001/41002/41003. Không nhập cổng admin làm endpoint mTLS.
6. Chạy từng node bằng F6 nếu IDE cho phép nhiều Run; nếu IDE đề nghị dừng run cũ, không nhấn dừng khi còn cần node đó, dùng ba terminal với cùng args và java -jar target/lan-transfer.jar.
7. Ghép A-R, B-R và đối chiếu mã thật. Công bố tệp mẫu riêng cùng hash ở A/B, thêm peer đúng ở R, tìm tệp, thêm hàng đợi. Chọn Adaptive trong Cài đặt; quan sát Hiệu năng, mở thêm menu từng thẻ để đặt giới hạn riêng.
8. Chuyển RR/Rarest và kiểm tra thay đổi chính sách; thử mất nguồn/WAITING/nguồn trở lại, restart R cùng kho, rồi Tiếp tục. Đối chiếu Get-FileHash -Algorithm SHA256 nguồn và đích.
9. Xem Lịch sử > Chi tiết/nguồn: metadata, nguồn, timeline; Xem JSON kỹ thuật chỉ khi cần đối chiếu. FAILED do đích trùng phải giữ nguyên file đích, đổi tên an toàn rồi Retry.
10. Sau thử nghiệm khôi phục cấu hình Run đã ghi lại; không tự thay Firewall. Các bước trên là hướng dẫn theo source, **chưa nghiệm thu F6 GUI**.

## Chạy lại ca mTLS nâng cao
scripts/ck05_secure_acceptance.py và scripts/ck05_tls_return_acceptance.py chỉ nhận probe thử dưới target qua biến LAN_TRANSFER_CK05_PROBE; không trỏ vào Portable chính thức. Probe cần một runtime Windows có java.desktop/java.sql, launcher được build với hash JAR thử hiện tại, lib SQLite/Bouncy Castle và kho tạm riêng. Bộ thử không phân phối runtime/khóa sẵn; sau nghiệm thu probe đã dọn để tiết kiệm dung lượng. Log và JSON giữ ở evidence/validation, secure-active-results.json và tls-source-return.json.

### Công bằng không phải thu hồi request đang chạy
Cap theo file áp dụng khi cấp lease mới, không cắt request đã nhận. Nếu thêm tệp mới sau khi một tệp rất chậm đã chiếm hai lease/nguồn, tệp mới có thể phải chờ chunk đang đọc hoàn tất. Hàng đợi/token bucket không bảo đảm thời gian chờ tuyệt đối. Khi minh họa giới hạn cực thấp nên giảm worker hoặc tạm dừng/tiếp tục phiên có chủ đích; không gọi đó là tối ưu công bằng tuyệt đối. Các bài đo cửa sổ đã kiểm tra hai phiên cùng hoạt động, không đại diện mọi lịch đến bất lợi.

Nguồn benchmark Python áp dụng rate cho mỗi response body, không giả lập đầy đủ NIC/đĩa/CPU chung trên máy nguồn. Thời gian đo từ enqueue đến backend COMPLETED, không gồm boot JVM hay phép hash độc lập sau đo. RSS là đỉnh quan sát theo poll, CPU là receiver kể cả khởi tạo; không coi là tổng tài nguyên mọi máy.
