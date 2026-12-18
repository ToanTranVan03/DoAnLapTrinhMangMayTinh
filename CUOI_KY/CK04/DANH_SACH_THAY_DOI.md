# CK04 — Tệp thay đổi

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Chỉ liệt kê phạm vi CK04; working tree còn nhiều thay đổi CK03.2/tài liệu từ trước, không tự stage/commit/push.

## Java mới

- src/main/java/vn/doan/laptrinhmang/TransferStore.java: schema/migration v1–v3, JDBC, Unicode search, snapshot/history và snapshotAndRemove nguyên tử.
- src/main/java/vn/doan/laptrinhmang/TransferQueue.java: intents, queue/priorities/aging, admission 1–4, nhường WAITING, checkpoint recovery.
- src/main/java/vn/doan/laptrinhmang/TransferApi.java: queue/history/export và mở đúng thư mục cục bộ.

## Java sửa có phạm vi

- DownloadJob.java: giữ kiểm SHA/journal, thêm giới hạn worker/phiên, trả slot WAITING, tên đích an toàn, firstStartedAt/checkpoint tùy chọn, lưu bản khác/thay thế xác nhận.
- LanNode.java: ghép lớp mới vào startup/restore/shutdown, route API và queue; không thay giao thức peer hoặc nới quyền.
- Main.java, Wire.java, PairingService.java và các lớp bảo mật CK03.2 có diff từ trước, không phải tính năng mới được viết lại trong CK04. TrustedDevices.java không sửa ở CK04.

## Build và kiểm thử

- pom.xml: SQLite JDBC 3.55.0.0, chạy QueueStoreTest bằng Maven, copy dependency runtime.
- build.ps1: tải/ghim SHA SQLite, classpath/manifest và test mới; stderr ca âm giữ để xem, mọi exit code lỗi vẫn chặn.
- QueueStoreTest.java mới: SQLite thực, migrations, contention/rollback, an toàn tên, Unicode, ý định bền vững, timestamps và clear-history race.
- IntegrationTest.java: thêm Origin cho helper gọi queue/history có xác thực.
- NetworkExtensionTest.java: đổi kỳ vọng tệp thứ năm sang queue, giữ giới hạn active; cấp cặp cổng TCP/UDP thử riêng trên Windows.
- scripts/ck04_acceptance.py: bài thử HTTP cô lập ba JVM, 10/50 tệp, crash/corruption, lịch sử, trình duyệt và số đo.
- scripts/ck04_ui_acceptance.py: chọn nhiều tệp trên browser, FAILED/đổi tên/retry, Origin/token và chi tiết.
- scripts/ck04_secure_acceptance.py: thu hồi đang tải nhiều tệp, thiếu chunk, runtime Windows hiện có; không tạo ZIP.

## Web, tài liệu và dữ liệu

- src/main/resources/web/index.html: queue/history, checkbox nhiều tệp, tên khác, navigation, điều khiển/filters/export/detail; giữ dashboard/demo/sáng/tối/nhận diện Nhóm 6.
- .gitignore: evidence CK04, *.db, *.db-wal, *.db-shm.
- README.md: liên kết/tóm tắt CK04.
- CHATGPT_REVIEW.md: thêm tóm tắt CK04, giữ lịch sử cũ.
- PROJECT_STATUS.md, CUOI_KY/02_KIEN_TRUC/KIEN_TRUC_DE_XUAT.md: trạng thái/kiến trúc thực tế.
- CUOI_KY/01_KE_HOACH/KE_HOACH_8_TUAN_V2.md: V2 mới dựa kế hoạch có thật; không bịa một V2 cũ chưa có.
- CUOI_KY/CK04/: báo cáo, ERD, API, trạng thái, kiểm thử, hướng dẫn, giới hạn/video và ảnh/JSON thật.
- docs/progress/PROMPT_CK04_HANG_DOI_SQLITE.md: nhật ký giai đoạn theo AGENTS.

Sao lưu tối thiểu trước CK04 tại .build/ck04-source-before, gồm pom/build/status và ba tệp source/resource cần sửa; tệp tracked sạch khác có thể đối chiếu Git. Không sao lưu toàn project hoặc tạo worktree. Build/test/runtime/DB/capture/ảnh minh chứng không được stage.

Không sửa FINAL_V4, dữ liệu demo chính thức hoặc ZIP giữa kỳ/CK03.2. Không tạo Word/PDF/PowerPoint/Portable/ZIP mới. Không thay main/tag. Không sửa Firewall/Defender, không dừng JVM VS Code/người dùng.
