# Mô phỏng quá trình truyền tệp 10 MiB

Phần đầu là **ví dụ lý thuyết để học**, không phải log hay số đo thật. Giả sử A/B ban đầu đều giữ đủ cùng tệp 10485760 byte; R chưa có gì. Manifest có 10 khối 1 MiB, index 0..9. Ký hiệu H là SHA-256 toàn tệp, h0..h9 là hash khối; đây là ký hiệu, không phải hash thực nghiệm.

## Từ công bố tới request đầu tiên

1. A/B bấm Công bố tệp: LanNode.addShare gọi Manifest.create, đọc byte và hash. ID H giống nhau vì cùng nội dung.
2. R bấm Tìm node: PeerDiscovery.find gửi nonce UDP; listener trả cổng/instance/scheme. URL được kiểm và đưa vào ô nguồn. Bấm Lưu nguồn mới cập nhật danh sách.
3. R bấm Tìm tệp: discover gộp danh mục theo H. R hỏi manifest, kiểm định dạng, ID, số khối và các giới hạn.
4. Bấm Tải tệp: download tạo DownloadJob, run tìm các index thiếu. round-robin dùng thứ tự thiếu; rarest-first còn hỏi availability.
5. Worker gọi GET /peer/chunk?id=H&index=0. Trong request thật phải thay H bằng 64 hex hợp lệ. Nguồn trả status/header/body, R kiểm độ dài và h0 rồi ghi 0.chunk bằng atomicWrite.
6. Sau batch tối đa bốn worker, checkpoint lưu thống kê. Nhiều request có thể dùng lại TCP connection; không mặc định một handshake cho mỗi khối.

## Bảng thời điểm minh họa lý thuyết

Các mốc T là thứ tự sự kiện, không phải giây đo. Tập chunk được chọn để dễ học; lịch thực có thể khác do thread, timeout và thứ tự hoàn thành.

| Mốc | A / B / R | Đã xác minh ở R | Còn thiếu | Method/diễn giải |
|---|---|---|---|---|
| T0 | A/B chạy, R chưa tải | ∅ | 0..9 | addShare → Manifest.create |
| T1 | Ba node chạy | ∅ | 0..9 | PeerDiscovery.find/listen: tìm URL, không truyền tệp |
| T2 | R bắt đầu phiên | ∅ | 0..9 | download → remoteManifest → run |
| T3 | Batch đầu đang chạy | ∅ | 0..9 | candidates → fetchObserved → Wire.Client.get |
| T4 | Batch đầu hợp lệ | 0,1,2,3 | 4..9 | size/hash → atomicWrite → checkpoint |
| T5 | A mất kết nối; B còn chạy | 0..3, rồi 4,5 | 6..9 | Request khối 4/6 tới A có thể lỗi; thử B cho cùng khối |
| T6 | B cũng mất khi 6/7 chưa được chấp nhận | 0..5 | 6..9 | Yêu cầu đang chờ có thể đợi timeout; chưa kết luận WAITING ngay |
| T7 | A/B tắt; lượt tiếp không tiến triển | 0..5 | 6..9 | count không tăng → WAITING → sleep 2 giây |
| T8 | B hoạt động lại cùng dữ liệu | 0..5 | 6..9 | Lượt thử tiếp theo có thể lấy lại từ B |
| T9 | R nhận thêm 6/7 rồi được Pause | 0..7 | 8,9 | pause flag; đợi worker dừng; khối chưa chấp nhận không được đánh done |
| T10 | R dừng tiến trình | 0..7 trên đĩa | 8,9 | checkpoint/close; không giả thiết transaction/fsync tuyệt đối |
| T11 | R mở lại cùng data | 0..7 nếu hash vẫn đúng | 8,9 | constructor → validateSaved/restoreStatistics → PAUSED |
| T12 | B chạy, R bấm Tiếp tục | 0..7 | 8,9 đang lấy | start/run lại kiểm chunk và chỉ lấy phần thiếu |
| T13 | Đủ 10 khối | 0..9 | ∅ | assemble copy 0→9 vào assembled.tmp |
| T14 | Hash toàn tệp khớp H | 0..9 | ∅ | move output → COMPLETED → có thể chia sẻ lại |

**Điểm cần hiểu:** nếu chunk 3 hỏng sau restart, validateSaved sẽ loại 3; bảng lý thuyết phải đổi phần thiếu thành 3,8,9. Nếu các nguồn đều tắt trước khi tạo phiên và chưa lấy được manifest, download có thể báo không có nguồn cung cấp, khác với WAITING của phiên đã tạo.

## Khi một khối đi qua mạng

~~~text
run chọn index 6
  → candidates cho khối 6
  → fetchObserved đánh dấu REQUESTING
  → Wire GET /peer/chunk?id=<ID>&index=6
  → nguồn kiểm ID/index và khả năng chia sẻ
  → HTTP 200 + body
  → Wire đọc có giới hạn và chờ limiter
  → so length(6), SHA-256(body)==hashes[6]
  → atomicWrite 6.chunk
  → done[6]=true, byte/source counters cập nhật cùng monitor
  → checkpoint sau batch
~~~

HTTP 404, timeout hoặc hash sai đi nhánh lỗi và thử ứng viên tiếp theo. Hash đúng chỉ chứng minh phù hợp manifest đang dùng; độ tin cậy manifest cần được xem xét riêng và kết nối TLS có vai trò khác.

## Bằng chứng chạy thật tách riêng

Trong lượt kiểm chứng mới, tệp cũng là 10 MiB nhưng nguồn một phần được tạo bằng **tải thật từ B rồi pause**, không điền bitmap giả. A giữ khối [0, 1, 2, 3]; B đủ 0..9. Hai cấu hình tải dùng receiver sạch riêng, cap 4096 KiB/s:

- round-robin: thứ tự yêu cầu ghi được [0, 1, 2, 3, 4, 5, 6, 7, 4, 6, 8, 9, 9]; lỗi 3; hash khớp=True.
- rarest-first: thứ tự yêu cầu ghi được [4, 5, 6, 7, 0, 8, 9, 1, 2, 3]; lỗi 0; hash khớp=True.

Thứ tự trong cùng batch không ổn định vì nhiều worker. Chỉ so tập khối ưu tiên/batch, không học thuộc một permutation. Số đo và nhật ký đầy đủ: [JSON thật](MINH_CHUNG_THUAT_TOAN_VA_TOC_DO.json); giải thích: [kiểm chứng kỹ thuật](KIEM_CHUNG_KY_THUAT_TRUOC_BAO_VE.md). Không gán các lần mất cả nguồn/restart trong bảng lý thuyết thành sự kiện của lượt đo thuật toán này; bằng chứng đó thuộc phiên demo 128 MiB trước.
