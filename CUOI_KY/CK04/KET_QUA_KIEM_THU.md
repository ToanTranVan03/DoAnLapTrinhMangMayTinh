# CK04 — Kết quả kiểm thử thực tế

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).


Ngày 18/12/2026. Nhóm 6, feature/final-project. Các loại đơn vị ghi riêng, không cộng assertions với kịch bản tích hợp thành một số ca giả.

| Nhóm | Kết quả | Phạm vi |
|---|---:|---|
| Java hiện có | 477 PASS | 411 giữa kỳ + 17 Java CK02 + 22 CK03 + 27 CK03.2 |
| Java CK04 mới | 49 PASS | SQLite, migration, busy/rollback, intents, Unicode, tên đích, timestamp và clear race |
| Maven package cuối | 526 PASS | Toàn bộ Java, không skip test; BUILD SUCCESS |
| CK02 tích hợp | 3 PASS | định danh restart, danh bạ, truyền hai nguồn/recovery |
| CK04 queue/history | 66 PASS | 10/50 tệp, 1/2/4 phiên, mất nguồn, crash, SQLite busy, history, browser |
| Browser bổ sung | 9 PASS | checkbox 10 tệp thật, FAILED/đổi tên/retry, Origin/token, detail |
| mTLS đang tải/runtime | 8 PASS | thu hồi giữa hai tệp, thiếu chunk, runtime Windows, schema v3 |
| CK03.2 tương thích | 51 PASS | build CK04 trong quá trình tích hợp; J-PAKE/TLS/recovery/HTTP học tập |

Maven cuối chạy đủ 526; build.ps1 -Test đã chạy ở mốc 522 trước khi thêm bốn assertions cho clear race. Không báo 526 cho lượt build.ps1 đó. Bộ 51 và lượt 8 mTLS/runtime chạy trên các bản tích hợp trước transaction clear cuối; cơ chế bảo mật không đổi, transaction được kiểm riêng bằng Java/E2E. Không tuyên bố mọi lượt chạy cùng một byte JAR; [hash JAR cuối](evidence/build-validation.json) và JSON từng lượt giữ phạm vi.

## Bằng chứng và số liệu

- [JSON CK04](evidence/results.json): 97.359 giây, 10 tệp 2 MiB, tệp crash riêng 4 MiB, 50 tệp 32 KiB; SHA-256 độc lập cho từng tệp.
- [CSV hash cuối](evidence/sha256-files.csv): 64 tệp COMPLETED được hash lại độc lập, tất cả khớp. [SQL sau clear](evidence/final-history-crosscheck.json): {'CANCELLED': 1, 'COMPLETED': 64}. Một mục CANCELLED có chủ đích, không ép thành công.
- Khởi động lại giữ order/priority/PAUSED/CANCELLED; khối bị sửa không được công nhận. Tệp đầu ra thiếu chuyển RECOVERY, sửa bằng tải bù, không tải lại tệp còn hoàn chỉnh.
- [mTLS đang tải](evidence/secure-active-results.json): yêu cầu mới sau revoke trả 403; nguồn còn tin cậy hoàn tất hai tệp. Ca thiếu chunk: trước 1, sau 0, tải bù SHA-256 a9e2651f9a77e6c41afb81ccc6279a05adce65277d8336f34c5679fb85a10be1. Request đã được chấp nhận trước thu hồi có thể kết thúc.
- Windows runtime thực dùng JDBC SQLite 3.55.0, schema 3, integrity=ok. Python SQLite 3.50.4 chỉ là engine kiểm tra độc lập, không phải version JDBC.
- DB core 393216 byte, schema=3, integrity=ok; lịch sử còn 64 mục hiển thị sau thao tác ẩn một bản ghi.
- RSS đỉnh quan sát ba JVM 555.39 MiB. CPU tích lũy tại mẫu lớn nhất 11.219 giây; restart thay PID nên không phải tổng CPU toàn bài. [Mẫu đo](evidence/metrics.json).
- Thư mục của lượt core 216.18 MiB gồm browser profile. Thời gian bao gồm chờ/lỗi/thao tác/chụp, không phải benchmark LAN. Ảnh 12 ghi tổng tốc độ API tại một thời điểm có giới hạn 256 KiB/s, không phải công suất mạng.
- Core A/B/R: {'A': 59921, 'B': 59922, 'R': 59923}. Runtime UI 23081–23083, peer 33081–33083, bootstrap 43081–43083. Loopback một laptop, không phải ba laptop thật.
- CK02 cuối: nguồn 6/6, phục hồi 1, SHA f4711d2a37cd28c36b6d9eb0cbd8d9b624c7f15df75962ec23d39a30d2a12250.
- [Ảnh tổng hợp](evidence/Tong_hop.png), 01–14: sáng/tối, 1366x768, 1920x1080, checkbox/queue/WAITING/RECOVERY/history/FAILED/detail. Core không có lỗi browser không bắt được và không cuộn ngang; đã xem trực quan các ảnh chính.
- [51 kiểm tra tương thích](evidence/security/results.json): mẫu mới 32 MiB, 32/32, SHA khớp, capture UDP/HTTP/TCP/TLS 1.3. Nhãn Unicode package path kế thừa template đã đính chính: probe CK04 là đường dẫn ASCII; tên tệp Unicode có thử, không tuyên bố đường dẫn cài Unicode được kiểm mới.

## Thất bại và khắc phục

1. Test cũ đòi từ chối tệp thứ năm không còn đúng CK04. Giữ tổng 55 assertions NetworkExtensionTest, kiểm queue/cap thay thế; PAUSED chủ động vẫn giữ sau restart.
2. PowerShell coi stderr ca checkpoint hỏng có chủ đích là terminating error. Giữ stderr để xem và kiểm exit code từng Java program; lỗi Java thật vẫn throw, không bỏ bộ test.
3. Hai lượt Maven không cấp được cặp TCP/UDP cùng số: [log đầu](evidence/maven-first-failure.log), [log hai](evidence/maven-second-failure.log). Helper test kiểm cả TCP/UDP trong dải 20000–43999, retry tối đa 32; assertions UDP giữ nguyên. Không đổi Firewall/source giao thức; chưa xác định một dải excluded Windows cụ thể.
4. Script ảnh dùng token cũ sau restart, script crash đôi lúc chọn tệp đã hoàn tất. Sửa nạp lại trang và dùng tệp crash riêng rồi chạy lại toàn luồng. Không coi timeout là pass.
5. SQL đối chiếu phát hiện một phiên còn QUEUED dù đã hoàn tất và bị bỏ khỏi queue trước tick snapshot. Sửa snapshotAndRemove ghi snapshot cuối và DELETE queue cùng transaction. Bốn assertions mới và ca E2E kiểm states/SHA sau clear đều PASS; SQL cuối chỉ còn COMPLETED/CANCELLED như trên.

## Log, dọn dẹp và giới hạn

[Java CLI](evidence/java-regression-log.txt), [Maven cuối](evidence/maven-final-log.txt), [core](evidence/acceptance-log.txt), [mTLS](evidence/secure-active-log.txt), [UI](evidence/ui-extra-log.txt).

Đã dọn 6.89 GiB fixture Java tích lũy và dữ liệu/runtime thử. Đây không phải mức giảm thuần của toàn project: có cả kết quả cũ/tạo lại. [Dọn Java](evidence/java-fixture-cleanup.json), [dọn cuối](evidence/final-cleanup.json). Lượt core riêng dưới 500 MiB; không khẳng định tổng target ở mọi thời điểm luôn dưới 500 MiB. Ổ D sau dọn khoảng 11.44 GiB trống.

F6 GUI/LAN vật lý vẫn tạm hoãn, chưa nghiệm thu mất điện vật lý, tải ưu tiên liên tục dài ngày hay benchmark công suất. Mở Explorer qua Desktop có guard nhưng headless chưa quan sát cửa sổ. Nhật ký snapshot không là audit log đầy đủ. Không tạo Portable/ZIP/Office/PDF mới. [Giới hạn và video](GIOI_HAN_VA_VIDEO.md).
