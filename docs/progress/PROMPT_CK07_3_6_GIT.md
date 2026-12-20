# CK07.3.6-GIT — kiểm kê và tái tạo source, 21/12/2026

Mục tiêu: bảo toàn source mới nhất sau cứu hộ, xử lý index và kiểm chứng source dự kiến công khai; không phát triển nghiệp vụ hoặc đóng gói Portable.

## Kiểm kê và bảo toàn

- Repository: ToanTranVan03/DoAnLapTrinhMangMayTinh, nhánh feature/final-project. Commit nền2c862fe4cedd0ce2784a40e27063150d963ca94e. Main/tag giữa kỳ được giữ nguyên.
- 87 staged deletions được đối chiếu từng đường dẫn:85tệp baseline nguyên bản,2tệp sửa hợp lệ sau cứu hộ;0thiếu,0chưa xác định. Chỉ restore --staged đúng NUL-path allowlist, hash working tree không đổi. Không có deletion sản phẩm trong tree mới.
- Backup source/index/binary diff/bundle ngoài repository đã xác minh trước thao tác Git; index không có blob riêng khác HEAD. Backup108 nguyên bản và nguồn RECOVERY-FINAL được giữ. Không công khai backup, key, database, raw evidence hoặc dữ liệu người dùng.
- Bảo toàn đủ backend/Web, DesktopMain, Launcher Swing, bootstrap Unicode, build/run/test và cấu hình Maven/NetBeans. Không giới hạn kiểm kê ở108tệp baseline; nguồn test và script mới cũng được rà soát. Các thay đổi hồ sơ giữa kỳ ngoài phạm vi không được stage.

## Thay đổi phục vụ tái tạo

- [pom.xml](../../pom.xml),[nbactions.xml](../../nbactions.xml),[DesktopMain](../../src/main/java/vn/doan/laptrinhmang/DesktopMain.java),[Launcher](../../tools/portable-final/Launcher.java),[bootstrap](../../tools/portable-final/RUN.ps1) dùng source hiện hành, không JAR/runtime sandbox cũ.
- Giữ nguyên sửa Replay nguyên khối và nhật ký sau RECOVERY-FINAL. Không thay Java nghiệp vụ trong checkpoint Git này.
- [build.ps1](../../build.ps1) bổ sung PortablePathTest/DesktopEntryPointTest còn thiếu để đồng bộ danh sách với Maven. Chuẩn hóa khoảng trắng ở7script, không đổi nghiệp vụ.
- [verify_source_tree.py](../../scripts/verify_source_tree.py) tái sử dụng test source đã commit; có full/smoke và --cases để tiếp tục nhóm độc lập. Fixture/profile/temp ở target, runtime JDK dùng chung. ComponentLifecycle được giữ dạng Java source trong tools/tests.
- Catalog API là best-effort và có health từng peer. Harness chờ quan sát cả hai nguồn online trước khi assert hai ID cùng tên; catalog online nhưng sai ID vẫn FAIL. Lượt FAIL đầu không giữ response nên chưa xác định được nguyên nhân cụ thể; giữ nguyên lịch sử, không khẳng định đã tìm ra lỗi sản phẩm.
- .gitignore bổ sung đúng evidence/checkpoint/backup và artifact sinh tự động; không ignore toàn tools/scripts/JSON/JAR. Tệp allowlist được kiểm check-ignore và Git blob so với working tree có tính line ending.

## Kiểm thử source tree trước commit

Xuất trực tiếp staged Git tree ra sandbox ngoài project. Không sao chép target, database, khóa hoặc JAR ứng dụng cũ. Cho phép JDK/Maven/dependency cache cài sẵn.

- Clean Maven build: **681** assertions, tính riêng19Realtime và17DeviceRegistry; không lấy Surefire0làm tổng.
- Engine8, fault injection hết dung lượng10, Launcher component74checks,7UnicodeDevRoot(check/start/stop từng root)PASS.
- Web352/352; truyền16MiB đa nguồn, failover, WAITING, restart/recovery, hash A/B/R;12ProtocolLab/67bước,20Guided và benchmark JSON import PASS.
- Replay: các mốc8MiB±1,32MiB,20.000frame;413quá hạn mức; phân trang,seek,restart,GET-only và xác thực PASS.20lượt catalog cùng tên/khác nội dung trên hai nguồn PASS.
- Giữ soak RECOVERY-FINAL1.802,728s/576mẫu và benchmark132phép đo vì không đổi logic runtime. Không chạy lại soak không cần thiết.

Có FAIL khi ép2CPU cho fixture TLS nhiều node chung một JVM. Dump cho thấy2carrier bị giữ trong SSLStreams handshake. Suite CPU thực PASS, heap vẫn giới hạn, không tăng timeout hoặc sửa sản phẩm để che lỗi. Profile ép2CPU cho fixture này chưa được xác nhận hỗ trợ. Ba JVM ứng dụng là topology khác; không dùng kết quả đó để xóa FAIL lịch sử.

## Phạm vi và bước xác minh tiếp

Đây là CLI/component/Chrome headless trên Windows loopback; không thay native NetBeans GUI hoặc LAN vật lý. Người dùng báo F6/Launcher/A-B-R đã chạy được; agent không quan sát lại GUI. Không quay video, sửa Office, tạo ZIP/Portable/Release, sửa main/tag hoặc triển khai CK07.3.7.

Sau commit, chỉ push refspec feature/final-project không force; đối chiếu local/remote và clone thật từ GitHub để build/smoke. Hash/receipt thực tế của các bước công khai được lưu trong checkpoint Git local, không suy diễn thành PASS trước khi chạy. Không coi GitHub là backup dữ liệu cá nhân/khóa/SQLite.


## Rà soát tái tạo sau push

Fresh clone thật xác nhận cùng commit/source;50tệp chỉ khác LF/CRLF theo core.autocrlf, không mất nội dung. Build và smoke từ remote PASS. Rà soát thêm phát hiện script ma trận QA lịch sử đọc đường dẫn tệp yêu cầu riêng và giả định main/tag có sẵn. Đã thay bằng đặc tả kỹ thuật trong docs, cấu hình override rõ ràng, tạo target cha khi cần và ghi null cho refs không có trong shallow clone. Đây là sửa harness tái tạo, không đổi ứng dụng; kiểm lại setup từ clone Git sạch trước khi hoàn tất. Không viết lại commit đã push.
