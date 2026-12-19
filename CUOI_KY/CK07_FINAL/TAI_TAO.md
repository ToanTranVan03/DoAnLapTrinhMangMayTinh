# Tái tạo từ repository

## Java và dependency

JDK21 đầy đủ, Maven trên PATH. JAVA_HOME trỏ JDK, MAVEN_CMD hoặc MAVEN_HOME có thể chỉ định Maven cho các script Python; không có đường dẫn IDE cố định. `java_tools.py` chỉ chọn JDK có release metadata, tránh đo nhầm Oracle javapath launcher. `mvn clean package` tự lấy BC1.87, SQLite JDBC3.55.0.0 theo pom.xml. Build không lấy dependency từ .build và không cần tài liệu Office/dữ liệu cá nhân.

## Runtime phân phối

Cung cấp archive **Temurin21 JRE Windows x64 sạch** bằng `--runtime-archive`, hoặc LAN_TRANSFER_RUNTIME_ARCHIVE. Tải và đối chiếu SHA-256 theo [hướng dẫn Adoptium](https://adoptium.net/installation/archives/). Runtime phải có bin/java.exe, javaw.exe, keytool.exe, java.desktop, java.sql, java.net.http, jdk.httpserver, jdk.crypto.ec và legal. Không dùng archive chứa danh tính, keystore cá nhân hoặc data của thiết bị đã chạy.

```
python scripts/ck073_package.py --runtime-archive "<archive-da-kiem-tra>.zip"
```

Script nhận runtime vendor độc lập, không mặc định tìm ZIP CK03.2; root runtime có thể có tên vendor bất kỳ, được xác định qua release metadata. JDK dùng compile launcher lấy từ JAVA_HOME/PATH hoặc CK073_JDK. Giữ license BC/SQLite và runtime/legal. Từ chối ghi đè ZIP hiện có, không đóng gói .git/.m2/target/backup/data. Không tuyên bố output ZIP byte-identical giữa các máy vì thời gian build và công cụ có thể khác; kiểm tra nội dung/hash bản mới riêng.

`--stage-only` chuẩn bị distribution ở target/ck073-package nhưng không tạo hoặc đổi ZIP. Dùng chế độ này khi kiểm toán tooling; dừng node trước khi dọn đúng sandbox này. Không xóa dữ liệu thật. Tên ZIP sinh mới là LAN_TRANSFER_PRO_NHOM_6_FINAL_PORTABLE.zip tại CUOI_KY/RELEASE.

## Kiểm thử tùy chọn

Python3.13 đã dùng tại mốc đo. Cài scripts/requirements-ck07.txt; Chrome lấy ở vị trí mặc định Windows hoặc CHROME_BINARY cho runner chọn phiên. Node trên PATH cho CJS. Luôn build Java trước. Các nhóm tạo dữ liệu trong target và receipt dưới CUOI_KY/CK07_*/evidence (Git ignored).

| Lệnh | Phạm vi và lưu ý |
|---|---|
| node scripts/ck071_selection_unit.cjs | Hồi quy ordering/snapshot chọn phiên, không mở browser |
| python scripts/ck071_session_selection.py --runs 1 | Smoke browser hai phiên liên tiếp; mặc định20 lượt độc lập nếu bỏ --runs |
| python scripts/ck071_final_restart.py | Restart thật và kiểm tra chunk/hash trên JVM riêng |
| python scripts/ck071_final_faults.py | Sự cố chức năng bằng sandbox riêng |
| python scripts/ck071_final_storage.py | ENOSPC test-only provider, không làm đầy ổ thật |
| python scripts/ck071_stability.py | Soak30phút theo thời gian thực; không chạy mặc định khi build |
| python scripts/ck071_final_mp3.py | MP3 sóng sin tổng hợp, cài lameenc1.9 vào sandbox; không giọng đọc/video |
| python scripts/ck071_final_browser.py | Cần CK07_MP4_FILE trỏ tệp MP4 được phép thử; không dùng media cá nhân mặc định |
| python scripts/ck072_benchmark.py | 105 lượt+warm-up; nguồn Python, receiver JVM, HTTP loopback |
| python scripts/ck072_load.py | 20 ô tải JVM; tự tiếp tục ô còn thiếu từ receipt riêng |
| python scripts/ck072_security.py | Chứng thư/ghép nối test riêng, không đổi Windows trust/firewall |
| python scripts/ck072_ui_cost.py | Chi phí UI với backend thật và Chrome riêng |
| python scripts/ck072_analyze.py | Cần receipts do các nhóm CK07.2 tạo; CSV Recording CK06_FINAL là dữ liệu lịch sử công khai |
| python scripts/ck073_acceptance.py | Cần ZIP đã tự tạo, CK07_PORTABLE_SHA256 để đối chiếu hash mong đợi; không tạo ZIP |
| python scripts/ck073_runtime_checks.py | Chạy sau acceptance, dùng receipt cùng lần; không dùng receipt riêng của tác giả |

Các harness Portable cố ý để node được supervisor giữ sau integration để chạy kiểm tra runtime tiếp theo. Khi dừng bài, chạy STOP.bat của đúng bản thử hoặc RUN.ps1 -Action stop-all; giữ receipt trước khi dọn sandbox. Không dùng taskkill theo tên java.exe. Không tự chạy các lệnh lâu/tạo media ở giai đoạn kiểm toán Git.

Ngưỡng: D còn ít nhất8GiB nếu có thể, dữ liệu test đồng thời ưu tiên dưới3GiB. Không benchmark/soak lại khi source liên quan không đổi. Artifact Excel/Word/PDF không phải điều kiện build sản phẩm; công cụ author workbook riêng không nằm trong luồng tái tạo Java/Portable.
