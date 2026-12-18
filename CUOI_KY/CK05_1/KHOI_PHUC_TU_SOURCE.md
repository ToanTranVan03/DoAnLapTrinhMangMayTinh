# CK05.1 — Khôi phục từ source và tái tạo kiểm thử

Ngày 18/12/2026. Windows x64, JDK đầy đủ21+, Maven3.9+, Git. Python3.12+ (đã thử3.13) chỉ dành cho công cụ phát triển; không phải dependency chạy ứng dụng.

## Clone, build, NetBeans
~~~powershell
git clone --branch feature/final-project https://github.com/ToanTranVan03/DoAnLapTrinhMangMayTinh.git
cd DoAnLapTrinhMangMayTinh
mvn -B clean package
~~~
Trên clone mới, target chỉ là đầu ra build. Trên thư mục phát triển có dữ liệu/log thử riêng trong target, không xóa cả target khi chưa xác minh; CK05.1 đã clean chọn lọc classes, test-classes, generated-sources, generated-test-sources, maven-status, maven-archiver, surefire-reports và JAR, giữ phần còn lại rồi chạy Maven package. Toàn bộ Java được biên dịch lại; không dùng class cũ.

pom.xml khai báo Bouncy Castle1.87 và SQLite JDBC3.55.0.0, Maven compiler release21, resourceUTF-8, main vn.doan.laptrinhmang.Main. .build/maven-repository chỉ là cache Maven đã dùng tại máy kiểm tra; bỏ tham số maven.repo.local thì Maven tự tải vào cache chuẩn của người dùng. Không có systemPath hoặc dependency vào JAR riêng ngoài source.

Có thể dùng build.ps1 -Test, script kiểm hash dependency tải từ Maven Central. JAR và target/lib phải đi cùng nhau. NetBeans mở project gốc; RunSourceA/B/RunReceiverR và .vscode dùng cấu hình đã tracked. Profile F6 cũ là HTTP loopback. Xem [README](../../README.md) về auto-secure và phân biệt cổng admin/peer/bootstrap.

## Kiểm thử Java
~~~powershell
mvn -B test
~~~
583 assertions =411 giữa kỳ +17 định danh +22 CK03 +27 CK03.2 +49 CK04 +57 CK05. Chúng chạy qua exec-maven-plugin. Surefire có thể báo0 JUnit; phải đối chiếu toàn bộ log các chương trình main và BUILD SUCCESS, không bỏ bài lỗi.

## Probe từ source — không cần ZIP riêng hoặc runtime sao chép
1. Đặt JAVA_HOME trỏ tới JDK21+ đang cài. Build bằng Maven package.
2. Chạy:
~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/portable/Prepare-TestProbe.ps1 -OutputDirectory target/portable-test-probe -JavaHome $env:JAVA_HOME
python -m pip install -r scripts/requirements-dev.txt
python scripts/ck051_smoke.py --probe target/portable-test-probe
~~~
Script chuẩn bị từ tools/portable/Launcher.java và RUN.ps1, chèn hash JAR hiện tại rồi biên dịch launcher; copy JAR/lib nhỏ. runtime là **junction tới JDK đã cài**, không nhân bản runtime, không phải gói Portable phát hành. Script từ chối output đã tồn tại hoặc nằm ngoài project/target. Probe chỉ quản lý các Process do nó tạo.

Smoke dùng admin23381–23383, peer33381–33383, bootstrap43381–43383. Chỉ chạy khi các cổng trống; không dừng ứng dụng khác để lấy cổng. Chỉ cần một probe mới/rỗng. 15 kiểm tra gồm J-PAKE, mTLS có xác minh chứng thư, SQLite/schema4, queue/history, Adaptive, checkpoint/restart, hash độc lập, accounting và revoke. Không ghi mã xác nhận/mật khẩu vào log.

Chạy lại smoke trên probe đã có trạng thái không phải bài kiểm tra sạch; dùng thư mục probe mới. Sau khi tự xác minh không có tiến trình sử dụng: **gỡ junction runtime bằng thao tác chỉ xóa liên kết**, rồi mới xóa kho thử còn lại. Không chạy recursive delete theo junction vào JDK. Không xóa dữ liệu chính thức.

Các bộ cũ có thể nhận cùng loại probe:
~~~powershell
python scripts/ck032_acceptance.py --package target/portable-test-probe
$env:LAN_TRANSFER_CK04_PROBE=(Resolve-Path target/portable-test-probe).Path
python scripts/ck04_secure_acceptance.py
$env:LAN_TRANSFER_CK05_PROBE=(Resolve-Path target/portable-test-probe).Path
python scripts/ck05_secure_acceptance.py
python scripts/ck05_tls_return_acceptance.py
~~~
Chạy đúng thứ tự, theo điều kiện trạng thái từng script; bộ secure kế thừa việc ghép nối từ acceptance. Không trỏ vào bộ Portable/dữ liệu thật. Acceptance51 có thời gian chờ121s/60s thật và có thể tạo capture nếu Wireshark được cài; chỉ chạy khi cần, raw capture không đưa Git.

## Benchmark và UI
~~~powershell
python scripts/ck05_benchmark.py --repeats 5
python scripts/ck05_analyze.py
python scripts/ck05_ui_acceptance.py
python scripts/ck05_bandwidth_acceptance.py
~~~
Python requirements-dev bao gồm requests/psutil/matplotlib và thư viện UI/media/crypto dùng cho các bộ khác; UI cần Chrome. java_tools.py tìm Java qua JAVA_HOME/PATH hoặc JDK Windows, không cố định thư mục jdk-21 trên máy tác giả.

Các script ghi bằng chứng cục bộ ignored, không tự push. Chạy tuần tự để tránh nhiễu UDP và đo hiệu năng. Benchmark ghi lại thư mục kết quả cùng tên: bảo toàn kết quả cần thiết trước khi chạy. HTTP loopback nguồn Python không phải LAN vật lý hay throughput mTLS.

## Phục hồi không bao gồm dữ liệu riêng
Clone chứa đủ Java, resourceWeb, cấu hình build/IDE, source test, launcher và script tái tạo. Clone không chứa khóa/chứng thư/truststore, database chạy thật, file tải/chia sẻ, Office/PDF riêng, capture, ghi âm, runtime hay ZIP. Các kho mới tự sinh identity; muốn phục hồi dữ liệu cá nhân phải dùng bản riêng của chủ sở hữu, không lấy từ Git.
