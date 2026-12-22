# CK07.3.6-FINAL-VERIFY — nghiệm thu bản sửa cuối

Ngày thực hiện: 22/12/2026. Dự án LAN Transfer Pro – Nhóm 6 – HUTECH; nhánh `feature/final-project`.

## Mục tiêu và phạm vi

Tiếp tục FINAL-FIX, giữ kết quả cũ đủ bằng chứng, kiểm tra lại source cuối, hoàn thiện chứng cứ nguồn trở lại, rồi rà soát và công khai đúng phần source/test/tài liệu kỹ thuật được phép. Chỉ dùng một laptop Windows và loopback. Không tạo video, Portable, ZIP phát hành hoặc sửa hồ sơ Office. Không thay đổi thuật toán tải, giao thức, xác thực hoặc dữ liệu người dùng.

## Lỗi sản phẩm và cách khắc phục đã kiểm thử

| Vấn đề | Nguyên nhân/cách sửa | Minh chứng hồi quy |
|---|---|---|
| Discovery HTTPS trả body rỗng | JDK có thể giải phóng kết nối trước khi đọc chứng thư; giữ chứng thư đã xác thực lúc còn kết nối. Giữ kiểm tra hostname, TLS và pin | 393 assertions, 100 lượt tuần tự và 12 đồng thời; 13 ca discovery tích hợp |
| Đường dẫn chia sẻ không hợp lệ trả 500 | Phân loại tệp không tồn tại/không đọc được thành lỗi đầu vào 400 | FilePickerTest và luồng công bố thật |
| Replay phiên ngắn thiếu snapshot | Dashboard có thể chưa có job hoặc bỏ job ngoài tám hàng; ghi snapshot DTO thực của job được chọn khi bắt đầu/kết thúc; snapshot thiếu job không chiếm lượt sampling | 31 assertions archive; 20 phiên ghi/phát thực không có gap giả |
| Nhãn benchmark dài chồng nhau | Dùng số tham chiếu khi bề rộng không đủ, giữ tên đầy đủ trong tooltip và bảng | Kiểm tra nhập JSON/biểu đồ/bộ lọc/layout ở bước cuối |
| Lỗi quyền chỉ hiện đường dẫn | `AccessDeniedException` được diễn giải thành hướng dẫn tiếng Việt; giữ state ERROR và khối đã xác minh | ACL NTFS thật: tệp tạm, đổi tên, quyền thay đổi giữa lúc tải, tiếp tục và hash |
| Tệp bị khóa trả 500 tiếng Anh | Windows phát sinh `java.io.IOException` khi đọc nguồn; catch tổng quát biến thành 500. Chỉ lỗi đọc input trong `Manifest.create` được đổi thành 400 tiếng Việt; lỗi lưu cấu hình máy chủ vẫn giữ phân loại cũ | Test khóa Windows đã FAIL trên bản cũ, đạt 400 trên bản sửa và công bố thành công sau mở khóa |

Mã: [Wire](../../src/main/java/vn/doan/laptrinhmang/Wire.java), [LanNode](../../src/main/java/vn/doan/laptrinhmang/LanNode.java), [SessionArchive](../../src/main/java/vn/doan/laptrinhmang/SessionArchive.java), [DownloadJob](../../src/main/java/vn/doan/laptrinhmang/DownloadJob.java), [benchmark.js](../../src/main/resources/web/assets/pages/benchmark.js).

## Lỗi công cụ kiểm thử được giữ lịch sử

- Một số cổng Windows bị loại trừ; fixture cũ chỉ dựa vào block cổng cố định. Harness nay preflight cả TCP và UDP, gồm cổng quản trị, peer, ghép nối và forwarder. Không sửa Firewall hay dừng ứng dụng khác.
- `SecurityLifecycleTest` dùng TCP port 0 nhưng cùng số cổng UDP có thể đang bận. Fixture mới chọn cổng được cả TCP/UDP rồi vẫn kiểm tra discovery HTTPS thật; không tăng timeout, không giảm 47 assertions.
- Phép đối chiếu E phải hiểu `chunkBins.to` là chỉ số bao gồm; chỉ dùng nhật ký Java đã xác minh, không nhầm REQUEST là đã nhận thành công.
- Tiêu chí tệp khóa cũ chỉ yêu cầu khác 200, nên bỏ lọt lỗi 500. Tiêu chí mới bắt buộc 400 và thông báo tiếng Việt.
- Fixture Unicode cũ giữ hardlink tới inode build trước sau Maven clean. Harness nay chỉ thay liên kết tệp fixture sở hữu và kiểm tra `samefile` cho toàn bộ class/tài nguyên; 7 ca đã chạy lại, mỗi ca dùng đúng 74 backend classes hiện hành.
- Các lượt gián đoạn và log FAIL được giữ riêng; không đưa dòng thiếu bằng chứng hoặc lượt trước bản sửa vào nhóm E cuối.

## Kết quả đã hoàn thành trên source cuối

| Nhóm | Kết quả | Phạm vi |
|---|---|---|
| Maven clean package | PASS: 1.079 assertions + 17 ca DeviceRegistry, 22 lớp thực thi | JDK 21, bộ đếm Java riêng; không dùng Surefire 0 làm tổng |
| Disk / Engine | PASS: 10 / 8 | Fault injection và engine JavaScript |
| Web | PASS: 352 tổ hợp | 11 trang, dữ liệu backend thật, Chrome headless |
| Protocol Lab / Guided Demo | PASS: 12 bài / 67 bước; 20 chương | Chức năng tích hợp, không coi mô phỏng là packet capture |
| Recording / Replay | PASS: 20 phiên thường; fixture 32 MiB / 20.000 sự kiện | Byte equality, seek, tốc độ, cảnh báo, auth, giới hạn gateway |
| Launcher | PASS: 45 admin + 94 lifecycle checks; 30 chu kỳ F6 tương đương CLI | 30 lần đóng/mở view, 10 chu kỳ node; không thay PASS F6 GUI |
| Unicode / CPU hints | PASS: 7 đường dẫn; 12 TLS assertions ở mỗi cấu hình 1/2/4/default | Một JDK cố định, dữ liệu/cổng/PID tách biệt |
| Định dạng | PASS: 14 trường hợp | PNG/JPG/PDF/DOCX/TXT/MP3/MP4/ZIP, rỗng, biên khối, 256 MiB, đường dẫn thiếu, khóa; media giải mã bằng FFmpeg |
| ACL/khóa Windows | PASS: 27 kiểm tra | DACL thật chỉ trên sandbox mới; phục hồi ACL và hash |
| DPI Swing mô phỏng | PASS: 30 tổ hợp | 6 độ phân giải × 100/125/150/175/200%; không đổi DPI Windows |
| F6 GUI / FileDialog / Explorer / DPI native | BLOCKED-NATIVE | Kênh desktop không khả dụng; không dùng headless hoặc liệt kê thư mục thay Explorer |

45/45 E cuối và 147 kiểm tra nhập summary/biểu đồ/bộ lọc đã PASS; 360 dòng hợp lệ không trùng được tổng hợp thành 63 nhóm. Layout/zoom mô phỏng 2.112/2.112 PASS. Soak mới đã PASS; staged source đã build/smoke PASS; clone GitHub tại 8bedb87 đã clean build/smoke PASS.

## Quy tắc benchmark và nguồn gốc dữ liệu

Giữ 315 non-E cũ sau đối chiếu bytecode: mọi phương thức scheduler, truyền bytes, scoring, limiter, xác minh, ghép và checkpoint không đổi. Thay đổi chỉ ở nhánh thông báo lỗi và xử lý input `addShare`; phần thiết lập input non-E nằm ngoài khoảng đo. E có khởi động nguồn trong khoảng đo nên chạy lại trên JAR cuối.

45 E gốc thiếu timestamp backend; 45 E retime có cửa sổ nguồn trở lại nhưng thiếu bằng chứng đóng góp sau trở lại. Giữ cả hai tập lịch sử, không bổ sung timestamp giả. 27 lượt sơ bộ trước bản sửa tệp khóa cũng giữ riêng và không cộng vào bộ cuối. Warm-up và smoke không tính thành lượt đo chính thức.

E cuối: 3 thuật toán × 16/128/256 MiB × 5 lượt; đảo thứ tự thuật toán, restart receiver và warm-up 16 MiB trước từng lượt. Giới hạn receiver tương ứng 1/8/16 MiB/s để quan sát được nguồn trở lại khi phiên còn chạy. Đây là bài kiểm chứng phục hồi có giới hạn tốc độ; không dùng nó để khẳng định thuật toán nào luôn nhanh nhất.

Nguồn A/B và receiver là Java JVM thật. Profile HTTP dùng forwarder chỉ cho peer để điều khiển lỗi; baseline HTTPS/mTLS được tách riêng. Không có tự hạ cấp từ chế độ bảo mật. CPU/RSS lấy mẫu từ các JVM, không gồm forwarder Python. P95 không ước lượng ở nhóm chỉ có 5 hoặc 10 mẫu.

Thời điểm phát hiện có bằng chứng được định nghĩa là nhật ký Java xác minh khối đầu tiên từ A sau khi dịch vụ được công bố lại, đối chiếu với request generation mới và origin của khối cuối. Không suy diễn thời điểm kết nối TCP hay probe sớm hơn. Mỗi dòng có thời gian dừng/thoát/ready, tiến độ lúc ngắt, post-return indices/chunks/bytes, thời điểm hoàn thành, retry/failover, goodput/throughput và hash.

## Số liệu E cuối đã kiểm chứng

45/45 PASS, đúng 9 tổ hợp × 5 lượt, cả A/B đóng góp và A có khối được xác minh sau khi trở lại ở mọi lượt. Ít nhất 4 khối sau trở lại mỗi lượt. Bộ chính thức có 360 lượt hợp lệ = 315 non-E cũ + 45 E mới; không cộng 90 E thiếu chứng cứ, 27 sơ bộ, smoke hoặc warm-up. Raw và summary kỹ thuật đầy đủ giữ cục bộ, không đưa lên Git.

Thời gian tính bằng giây; SD mẫu (ddof=1), P95 không ước lượng với n=5. Receiver có giới hạn 1/8/16 MiB/s tương ứng ba kích thước, không dùng bảng này để suy ra ưu thế trên LAN vật lý.

| MiB | Thuật toán | n | Mean | Median | Min–Max | SD |
|---:|---|---:|---:|---:|---:|---:|
| 16 | round-robin | 5 | 16.316 | 16.149 | 16.115–16.621 | 0.253 |
| 16 | rarest-first | 5 | 16.250 | 16.156 | 16.112–16.630 | 0.216 |
| 16 | adaptive | 5 | 16.162 | 16.159 | 16.103–16.207 | 0.042 |
| 128 | round-robin | 5 | 17.772 | 17.713 | 17.647–18.041 | 0.158 |
| 128 | rarest-first | 5 | 17.816 | 17.836 | 17.731–17.902 | 0.070 |
| 128 | adaptive | 5 | 17.288 | 17.307 | 17.182–17.359 | 0.067 |
| 256 | round-robin | 5 | 19.842 | 19.702 | 19.469–20.346 | 0.370 |
| 256 | rarest-first | 5 | 19.673 | 19.709 | 19.545–19.752 | 0.082 |
| 256 | adaptive | 5 | 18.614 | 18.649 | 18.522–18.673 | 0.070 |

CPU lấy chênh lệch CPU-seconds từ các mẫu 75 ms, tổng hợp các JVM mỗi lượt; RAM là trung bình đỉnh RSS lấy mẫu của các JVM (MiB). Throughput/goodput là payload ứng dụng, không phải dung lượng packet Ethernet/TLS. Forwarder Python không nằm trong số CPU/RSS Java.

| MiB | Thuật toán | CPU (s·JVM) | Đỉnh RSS TB (MiB) | Throughput (MiB/s) | Goodput (MiB/s) | Khối sau trở lại |
|---:|---|---:|---:|---:|---:|---:|
| 16 | round-robin | 3.225 | 228.21 | 0.981 | 0.981 | 4–4 |
| 16 | rarest-first | 3.372 | 228.59 | 0.985 | 0.985 | 4–4 |
| 16 | adaptive | 3.425 | 228.99 | 0.990 | 0.990 | 4–4 |
| 128 | round-robin | 6.300 | 253.06 | 7.203 | 7.203 | 48–48 |
| 128 | rarest-first | 6.084 | 250.83 | 7.184 | 7.184 | 48–48 |
| 128 | adaptive | 6.075 | 251.55 | 7.404 | 7.404 | 44–45 |
| 256 | round-robin | 8.512 | 256.02 | 12.906 | 12.906 | 96–100 |
| 256 | rarest-first | 8.728 | 259.56 | 13.013 | 13.013 | 98–100 |
| 256 | adaptive | 8.122 | 259.63 | 13.753 | 13.753 | 94–97 |

JAR đo 45 E: `e0136f763e81f873b1a951296193d1182ccdd7359b67127e50b0141b2a4fefc9`. Summary ghi riêng hash JAR của 315 non-E cũ, không gán những lượt đó cho JAR mới.

## Soak cuối và phục hồi thực tế

Lượt mới liên tục **1801.340329 giây**, **576 mẫu**; không cộng thời gian của lượt cũ. JavaScript/Console errors: **0**, không quan sát HTTP 5xx trên browser, SSE đồng thời tối đa **1** (có 4 stream nối qua các lần reload/restart). Đã thực hiện pause/resume, A offline, cả hai nguồn offline/WAITING, nguồn trở lại, restart receiver/recovery, browser offline/reconnect, discovery định kỳ, Lab/Guided/Replay và điều hướng 11 trang.

| Tệp | Khối | A/B | SHA-256 A/B/R độc lập |
|---|---:|---|---|
| 16 MiB | 16 | 8 / 8 | Khớp `ab7e5e36daae18748da91b22c1fa10824bbe384ae30e81dca09b320e952b67e5` |
| 128 MiB | 128 | 60 / 68 | Khớp `7a2f9415115e26aff38cb834629dc7c125e0762e18ce59f31e163f78072fb82a` |
| 256 MiB | 256 | 128 / 128 | Khớp `500d9c6f797b53a17808f736f3929049ef97e85d7ef8e08a421471fdadc72920` |

Snapshot API trước dừng R: 32 khối (A12/B20); sau restart: 33 khối phục hồi (A12/B21), còn 95 khối. Đây là hai thời điểm quan sát khác nhau trong lúc có request đang xử lý; không sửa số để ép bằng nhau hoặc gán lại nguồn. Kết thúc 128 khối, A60/B68; dữ liệu, số khối, nguồn và hash thống nhất.

Tài nguyên quan sát: R RSS 110.71–184.05 MiB; JVM heap dùng 18.76–52.80 MiB qua 39 mẫu jstat/GC; thread 40–56, handle 500–594, socket 17–65. JS heap 1.61–23.23 MiB; listener 122–259. CPU host trung bình lấy mẫu khoảng 6.10%, không phải CPU riêng ứng dụng. D thấp nhất quan sát 8.87 GiB. Các số này mô tả lượt 30 phút; không suy ra không thể có memory leak ở thời gian dài hơn.

SQLite quick_check `ok`; phiên thật có 2514 frame, 20681746 byte, một marker `RECORDING_RESTART`, không có `RECORDING_GAP`. Cảnh báo gián đoạn do restart được giữ nguyên; không khẳng định chính xác số frame mất trong khoảng tiến trình dừng.

## Tái hiện và nghiệm thu thủ công

Build ứng dụng: `mvn clean package` với JDK 21+ và dependency khai báo trong [pom.xml](../../pom.xml). Không cần `.build` cũ, runtime riêng, database hoặc khóa từ máy khác.

QA bổ sung dành cho Windows: Python 3.12+, dependency [requirements-ck07.txt](../../scripts/requirements-ck07.txt), Node, Chrome và FFmpeg cho fixture định dạng. Đặt `JAVA_HOME`, tùy chọn `LAN_QA_MAVEN`; đặt `LAN_QA_FFMPEG` hoặc FFmpeg trên PATH. Chuẩn bị cache bằng Maven với `-Dmaven.repo.local=.build/maven-repository` trước khi dùng chế độ offline của harness.

- [Runner](../../scripts/ck0736_final_verify.py): `regression`, `acl`, `dpi`, `soak`, `completion`.
- [Benchmark](../../scripts/ck0736_final_fix_benchmark.py): đặt `CK_QA_VERIFY=1`, `CK_FINAL_BENCH_ONLY_E=1` để đo E.
- `completion` mặc định không cần dữ liệu lịch sử riêng; chỉ tái dùng 315 non-E khi opt-in `CK_QA_KEEP_HISTORICAL=1` và có audit fingerprint phù hợp.
- Tất cả fixture/TEMP/TMP/java.io.tmpdir ở D cho lượt này; kiểm thử tuần tự, giữ D trên 8 GiB, dọn payload đã lưu chứng cứ, không nhân bản runtime.
- NetBeans: Clean and Build → RunDefault → F6; chọn Loopback, chạy A/B/R, mở quản trị. Tự nghiệm thu chọn/hủy tệp, Explorer/default association và DPI native theo [hướng dẫn F6](../HUONG_DAN_NETBEANS_HIEN_HANH.md).

## Giới hạn và bước tiếp

Chưa nghiệm thu native GUI; file picker hiện chọn một tệp, không chọn thư mục. Không tuyên bố LAN vật lý. Cảnh báo restart/gap có thật trong bản ghi lịch sử được giữ nguyên, không tạo frame bù. Không triển khai CK07.3.7.

Tự động nghiệm thu loopback và staged source đã đạt; clone GitHub đã được kiểm chứng. Native vẫn BLOCKED-NATIVE. Chưa chuyển CK07.3.7.

## Danh sách tệp trong phạm vi công khai

- `.gitignore`
- `README.md`
- `PROJECT_STATUS.md`
- `build.ps1`
- `pom.xml`
- `docs/HUONG_DAN_NETBEANS_HIEN_HANH.md`
- `docs/progress/PROMPT_CK07_3_6_FINAL_VERIFY.md`
- `src/main/java/vn/doan/laptrinhmang/Wire.java`
- `src/main/java/vn/doan/laptrinhmang/LanNode.java`
- `src/main/java/vn/doan/laptrinhmang/SessionArchive.java`
- `src/main/java/vn/doan/laptrinhmang/DownloadJob.java`
- `src/main/resources/web/assets/pages/benchmark.js`
- `src/test/java/vn/doan/laptrinhmang/FilePickerTest.java`
- `src/test/java/vn/doan/laptrinhmang/SessionArchiveTest.java`
- `src/test/java/vn/doan/laptrinhmang/DiscoveryEmptyTlsTest.java`
- `src/test/java/vn/doan/laptrinhmang/WindowsAclTest.java`
- `src/test/java/vn/doan/laptrinhmang/SecurityLifecycleTest.java`
- `tools/portable-final/tests/ComponentLifecycle.java`
- `scripts/ck0736_final_fix.py`
- `scripts/ck0736_final_fix_benchmark.py`
- `scripts/ck0736_final_fix_extra.py`
- `scripts/ck0736_final_fix_launcher.py`
- `scripts/ck0736_final_fix_layout.py`
- `scripts/ck0736_final_verify.py`
- `scripts/ck0736nb_paths.py`

Chỉ danh sách này; giữ nguyên các chỉnh sửa/xóa Office cũ, tài liệu riêng và untracked ngoài phạm vi. PROJECT_STATUS được stage riêng phần tổng hợp công khai, giữ các ghi chú cục bộ có từ trước. Raw benchmark, ảnh QA, DB, khóa, video, backup và checkpoint cứu hộ không được stage.

## Kiểm chứng trước push

Đã lấy 296 tệp source/config/script trực tiếp từ Git index thành fixture riêng, không overlay source/JAR cũ. Clean Maven PASS; Launcher admin 45, component lifecycle 74, backend/UI smoke 4 MiB qua A/B/R mTLS PASS, hai nguồn cùng đóng góp và hash A/B/R độc lập khớp. So sánh đủ 74 backend class với bản đã đo: giống hệt. Chỉ cập nhật mô tả kết quả sau phép build; source/config/test không thay đổi.

25 tệp staged đúng danh sách, UTF-8 hợp lệ, diff --check sạch, không có file xóa hoặc bí mật được phát hiện. Remote trước commit bằng local c8e11cf; main và tag giữa kỳ giữ nguyên. Sau push đã kiểm chứng clone remote như phần dưới, không dùng bản build ứng dụng gốc.

## Kiểm chứng GitHub sau push

Commit source: `8bedb8745a3ee6ed930be960adbfa23f00ad0af3` — **Khắc phục phát hiện nguồn HTTPS, Replay và kiểm chứng CK07.3.6**. Push đúng feature/final-project; fetch đối chiếu local/remote trùng nhau, main và tag giữa kỳ không đổi.

Clone thực từ GitHub (không clone local), target chưa tồn tại trước build. Maven clean package chạy đủ suite Java PASS; Launcher admin 45/component 74, smoke backend/UI, A/B/R mTLS và tệp 4 MiB với hai nguồn đóng góp, hash A/B/R độc lập khớp. Toàn bộ 74 class backend clone giống bản đã đo. Cache Maven chỉ chứa dependency/plugin khai báo; không lấy source/classes/JAR/dữ liệu/khóa ứng dụng từ project chính để chạy.

Commit ghi nhận này chỉ thay README, PROJECT_STATUS phần công khai và tài liệu tiến độ, không sửa source/config/test. Kết luận **CONDITIONALLY READY**: toàn bộ phần nghiệm thu khả thi trên một laptop đã đạt; F6 GUI/FileDialog/Explorer/DPI native còn BLOCKED-NATIVE. Không tuyên bố LAN vật lý và chưa triển khai CK07.3.7.
