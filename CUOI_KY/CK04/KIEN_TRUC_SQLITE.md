# CK04 — Kiến trúc SQLite và điều phối

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. LAN Transfer Pro – Nhóm 6. Nhánh feature/final-project.

## Thành phần và trách nhiệm

- [TransferStore](../../src/main/java/vn/doan/laptrinhmang/TransferStore.java): JDBC, migration, transaction, snapshots và truy vấn lịch sử. Mỗi root dữ liệu có transfers.db riêng; không lưu tệp/chunk vào DB.
- [TransferQueue](../../src/main/java/vn/doan/laptrinhmang/TransferQueue.java): ý định người dùng bền vững, ưu tiên, concurrency, nhường lượt WAITING và retry. Không thực hiện I/O chunk.
- [TransferApi](../../src/main/java/vn/doan/laptrinhmang/TransferApi.java): quản trị hàng đợi/lịch sử, CSV/JSON và mở đúng thư mục tải cục bộ.
- [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java): tải/kiểm SHA-256, checkpoint/journal, chunk và ghép tệp; giữ checkpoint format 1/telemetry 2. Thêm firstStartedAt tùy chọn và output.properties lưu lựa chọn tên/thay thế.
- LanNode chỉ tích hợp và lấy manifest qua Wire.Client hiện có. Mọi peer API vẫn qua PairingService. SQLite không trở thành căn cứ cấp quyền.

## ERD

~~~mermaid
erDiagram
 TRANSFERS ||--o| QUEUE : scheduled
 TRANSFERS ||--o{ SOURCES : observed
 TRANSFERS ||--o{ EVENTS : records
 TRANSFERS {
  TEXT id PK
  TEXT name
  INTEGER size
  TEXT manifest
  TEXT state
  INTEGER created_at
  INTEGER started_at
  INTEGER updated_at
  INTEGER completed_at
  INTEGER active_ms
  INTEGER received
  INTEGER chunks
  INTEGER recovered
  INTEGER retries
  INTEGER failovers
  TEXT output
  TEXT message
  INTEGER sha_valid
  INTEGER history_visible
 }
 QUEUE {
  TEXT id PK,FK
  INTEGER priority
  INTEGER position
  INTEGER enqueued_at
  TEXT intent
  INTEGER limit_kib
  INTEGER workers
 }
 SOURCES {
  TEXT transfer_id PK,FK
  TEXT endpoint PK
  INTEGER blocks
  INTEGER bytes
  INTEGER failures
 }
 EVENTS {
  INTEGER seq PK
  TEXT transfer_id FK
  INTEGER time
  TEXT kind
  TEXT detail
 }
 PREFERENCES {
  TEXT key PK
  TEXT value
 }
 NODE_METADATA {
  TEXT device_id PK
  TEXT name
  INTEGER updated_at
 }
~~~

transfers là phiên logic theo SHA-256. Nhấn nhiều lần/tiếp tục không tạo phiên trùng. queue độc lập lịch sử: bỏ mục hoàn tất vẫn giữ bản ghi và tệp. sources lưu endpoint và thống kê quan sát, không suy nguồn từ IP/UUID. events có UNIQUE(transfer_id,detail), time lấy timestamp gốc khi có. preferences chứa maxConcurrent. node_metadata chỉ lưu định danh/tên node cục bộ; quyền, pin và khóa tiếp tục do CK03.2 quản lý.

## Migration và độ bền

PRAGMA user_version: v1 tạo transfers/queue/sources/events/preferences; v2 thêm index lịch sử và node_metadata; v3 thêm started_at. Migration trong transaction; từ chối version tương lai và giữ DB. Startup chạy quick_check. Mỗi kết nối bật foreign_keys, synchronous=FULL, busy_timeout=1000 ms; WAL hỗ trợ đọc khi đang ghi. Writer nội bộ tuần tự hóa; SQLITE_BUSY/LOCKED thử tối đa ba lượt với backoff ngắn. Lỗi trả rõ, không xóa database để che lỗi.

Dữ liệu SQL dùng PreparedStatement; sort dùng allowlist. Snapshot tiến độ/nguồn/sự kiện nằm trong một transaction. Scheduler lưu thay đổi khoảng 500 ms, bỏ snapshot giống hệt, không kéo ngày cập nhật của tệp đứng yên về hiện tại. Sau crash checkpoint có thể mới hơn DB: SHA-256 trên đĩa là căn cứ cuối.

created_at là lúc tạo phiên; started_at là lần bắt đầu tải đầu tiên thực sự, được checkpoint qua restart. Lịch sử cũ không có timestamp xác thực giữ 0/Chưa có, không suy từ ngày tạo. active_ms không cộng thời gian xếp hàng/tạm dừng và backoff WAITING của scheduler. Tốc độ lịch sử là byte hợp lệ hiện có chia thời gian hoạt động, không phải tốc độ đường truyền tức thời.

## Tài nguyên và ưu tiên

Mặc định hai tệp, cấu hình 1–4; mỗi tệp 1–4 tác vụ chunk, tổng tối đa 16. Limiter toàn node dùng chung qua Wire.Client. Limiter từng phiên độc lập sau khi nhận khối; có thể burst tới kích thước khối trước khi chờ, không hứa shaper chính xác từng packet. Không đọc toàn tệp vào RAM.

Ưu tiên 0=Cao, 1=Bình thường, 2=Thấp. position bền vững; Đưa lên đầu chuyển Cao và đặt trước mục hiện tại. Aging giảm điểm sau mỗi 30 giây chờ, tránh tệp mới ưu tiên cao liên tục đẩy mục cũ vô hạn. Không giành ngắt khối đang chạy. WAITING kết thúc lượt worker, giữ dữ liệu và chờ khoảng 2,5 giây trước khi cấp slot lại; tệp sẵn sàng khác có thể chạy.

## Bảo toàn giao thức

Giữ HTTP học tập trong kho/môi trường mẫu cô lập. Secure mode tiếp tục J-PAKE rồi HTTPS/TLS 1.3/mTLS và pin/quyền đối ứng; không hạ cấp HTTP khi lỗi hoặc bị thu hồi. UDP Discovery, TCP/bắt tay ba bước, HTTP Request/Response, Manifest/Bitmap, Round-robin/Rarest-first, đa luồng, Retry/Failover/Checkpoint/Recovery và Wireshark tiếp tục áp dụng CK05–CK08.

Tham khảo: [SQLite PRAGMA](https://www.sqlite.org/pragma.html), [Xerial JDBC 3.55.0.0](https://github.com/xerial/sqlite-jdbc/releases/tag/3.55.0.0). Driver Maven Central có SHA-256 ghim trong build.ps1, chứa Windows x64 native. Không phân phối khóa hoặc truststore dùng chung.


Khi bỏ mục hoàn tất, snapshot cuối và DELETE queue nằm trong cùng transaction snapshotAndRemove, không chờ tick nền. Thống kê nguồn là số khối/byte mạng đã chấp nhận tích lũy; sau sửa khối hỏng trên đĩa có thể tải lại và tổng khối mạng lớn hơn số khối duy nhất của manifest. Cần đối chiếu riêng received/completedChunks, recovered và contribution, không sửa cứng số liệu cho bằng nhau.
