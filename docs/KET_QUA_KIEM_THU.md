> Đạt 25/25 kịch bản trên loopback với tối đa 10 JVM, 352/352 phép hồi quy và 44/44 tệp đúng SHA-256 trong bảng kết quả chính. So sánh riêng 18 lượt chính và 6 lượt thăm dò. Chưa đo LAN vật lý. [Báo cáo](BAO_CAO_THUC_NGHIEM_NHIEU_NODE.md) · [Demo](HUONG_DAN_DEMO_NHIEU_NODE.md) · [Mức sẵn sàng](DANH_GIA_SAN_SANG_BAO_CAO.md) · [Nhật ký](progress/PROMPT_32_NHIEU_NODE.md) Các số liệu dưới đây thuộc giai đoạn trước.

> Bản nghiệm thu mới đạt 342 assertion, có thống kê tích lũy và Word V3 kiểm tra cấu trúc. Các kết quả 282/329 bên dưới là mốc trước. Xem [nghiệm thu hiện hành](NGHIEM_THU_DO_AN_GIUA_KY.md).

> Cập nhật hiện hành 15/12/2026. Bộ mới đạt 282 assertion, dashboard mạng và slide V3 đã có. Các số kiểm tra trong nội dung dưới ghi theo giai đoạn lịch sử. Xem [tổng kết hiện hành](TONG_KET_HOAN_THIEN_GIUA_KY.md).

# Kết quả kiểm thử bản giữa kỳ

## Đợt benchmark và quản lý chia sẻ — 13/12/2026

Bộ kiểm thử hiện gồm **35 + 55 + 47 + 66 + 59 = 262 assertion**. Mốc mới thêm kiểm tra chia sẻ bền vững, nội dung đường dẫn thay đổi, metadata công bố lại, đo nhiều lượt với dữ liệu mới, hash độc lập, timeout và số nguồn thật sự cung cấp khối. Mỗi bộ đều là chương trình main, chạy qua build.ps1 -Test hoặc năm execution của Maven test.

Maven của NetBeans 22/JDK 21 đã chạy thành công cả năm bộ ở mốc 260 assertion trước hai kiểm tra metadata bổ sung. Lượt script cuối dùng JDK 21: **262/262 assertion đạt, exit code 0** sau bản sửa metadata. Dữ liệu: `target/integration-7111659349839593512`, `target/network-extension-18041462608168381930`, `target/security-lifecycle-17907442591035492613`, `target/optimization-174260828427754135`, `target/deployment-8827692403651793872`. Script benchmark được kiểm tra qua JAR với HTTP, HTTPS có nguồn yêu cầu mTLS, timeout và đường dẫn có khoảng trắng tại `target/benchmark-cli-check-61b29d5e`. Các JVM thử đã dừng. Kết quả benchmark này chỉ trên cùng máy; chưa xác nhận thao tác UI trực tiếp hay mạng nhiều máy vật lý.

Hướng dẫn mới nhất: DO_LAN_VA_QUAN_LY_CHIA_SE.md. Các mục bên dưới là lịch sử trước đợt này.

## Đợt tối ưu tải và thu thập minh chứng — 13/12/2026

- Đã chạy đủ 35 + 55 + 47 + 66 = **203 assertion**, exit code 0.
- Maven tích hợp NetBeans 22, JDK 21: `test` gọi đủ bốn execution main và BUILD SUCCESS. Các thư mục lượt Maven: `target/integration-7097894211491384108`, `target/network-extension-12767462348044632337`, `target/security-lifecycle-12793761262836027008`, `target/optimization-4352116764697923833`.
- 66 assertion mới xác nhận ưu tiên khối hiếm ngay đợt đầu, tránh nguồn thiếu khối, tương thích nguồn cũ, giới hạn tổng khi tải hai phiên, đổi tốc độ/thuật toán trong lúc chạy, hủy nhanh khi giới hạn thấp, phục hồi lịch sử/cấu hình, hỏng thống kê không làm mất tệp, bảo vệ API export.
- Collector kiểm thử qua JAR/node thật: `target/collector-check-3bc4cf26`. JSON/CSV và hash đúng; sửa tệp hoàn tất được phát hiện Mismatch; không yêu cầu hash ghi NotRequested; tên bắt đầu bằng dấu bằng được xử lý trong CSV; URL quản trị từ xa bị từ chối. Node thử đã dừng.
- Cú pháp JavaScript và PowerShell đạt. Chưa kiểm tra bấm UI trực tiếp hoặc truyền giữa nhiều máy vật lý; không coi các số đo cùng máy là benchmark LAN.

Các mục bên dưới là lịch sử của các đợt trước. Hướng dẫn mới nhất: TOI_UU_VA_MINH_CHUNG.md.

## Lượt kiểm tra triển khai tiếp trên máy hiện tại — 13/12/2026

- Windows, JDK 22.0.2; build.ps1 biên dịch release 21.
- build.ps1 -Test: **35 + 55 + 47 = 137 assertion đạt**, exit code 0.
- Lượt mới: `target/integration-18030584005895781255`, `target/network-extension-7761784734220512221`, `target/security-lifecycle-5942778364455299474`.
- 47 kiểm tra mới xác nhận TLS thật, trust/hostname, mTLS thiếu/sai chứng thư khách, tải HTTPS đúng hash, discovery HTTPS; hủy trong lúc tải, checkpoint CANCELLED, xóa có kiểm soát và giữ tệp hoàn tất.
- Maven tích hợp NetBeans 22: package với JDK 21, release 21, 7 lớp nguồn chính, BUILD SUCCESS. Dùng -DskipTests cho lượt đóng gói; không lấy kết quả này làm kết quả kiểm thử.
- Cú pháp JavaScript UI đã kiểm tra bằng Node.js.
- Chạy lại SecurityLifecycleTest bằng JDK 21 sau khi hoàn thiện chốt xóa: **47/47 đạt**, dữ liệu `target/security-lifecycle-2234861613196665179`.
- setup-tls.ps1 tạo đủ PKCS12/chứng thư công khai, từ chối ghi đè khóa cũ; Main trong JAR chạy HTTPS và trả status đúng khi client tin chứng thư, kiểm tra SAN vẫn bật. Chứng thư thử riêng của lượt kiểm tra script đã được dọn.
- Cú pháp build.ps1, run.ps1 và setup-tls.ps1 đạt.
- Công cụ trình duyệt không kết nối được native pipe; chưa xác nhận bấm nút UI trực tiếp. Node localhost thử đã dừng, không giữ cổng ứng dụng của người dùng.
- Chưa đo tốc độ/truyền trên nhiều máy LAN thật; slide PPTX/HTML V2 vẫn là bản trước HTTPS. Các mục bên dưới là lịch sử kiểm tra từ các lượt trước, không phải trạng thái chức năng mới nhất.


## Cập nhật mạng phân tán ngày 13/12/2026

Đã chạy `build.ps1 -Test` bằng JDK 21: **35 kiểm tra cũ + 55 kiểm tra mở rộng = 90 assertion đạt**. Dữ liệu lượt này: `target/integration-14635895263532815450/` và `target/network-extension-721389417744441383/`.

Các hành vi mới đã kiểm chứng:

- UDP IPv4 tìm hai node qua socket thật, loại chính node nhận, yêu cầu token cho API tìm, giới hạn tối đa 32 cổng, bỏ request sai nonce, đóng socket khi node dừng.
- Node đang tải/tạm dừng công bố manifest và phục vụ các chunk đã xác minh; chunk chưa có trả 404, chunk lưu sai trả 409.
- Máy nhận ghép đủ tệp từ hai nguồn chỉ giữ các phần bổ sung trong khi nguồn gốc đã tắt. Một nguồn có dữ liệu tải dở qua HTTP, nguồn còn lại dùng checkpoint thử nghiệm tạo từ tệp mẫu. Toàn bộ byte tới máy nhận vẫn đi qua HTTP và được kiểm tra hash.
- Tệp nhận hoàn tất tự làm nguồn cho node kế tiếp, kể cả khi nguồn gốc và relay đầu đã tắt; mở lại relay vẫn chia sẻ được phần hợp lệ.
- Dọn khối chỉ khi tệp hoàn tất đúng hash; gọi lặp lại được, tệp sai hash giữ nguyên các khối phục hồi. Sau khi dọn, node vẫn cấp đầy đủ dữ liệu từ tệp hoàn tất.
- Giới hạn 4 phiên hoạt động giữ nguyên cả qua `/api/resume` và gửi lại `/api/download` cho ID đã có.

Maven đi kèm NetBeans 22 đã chạy `package` với JDK 21, **BUILD SUCCESS**, biên dịch 6 lớp nguồn chính. Các kiểm thử là chương trình main nên con số 90 lấy từ `build.ps1 -Test`, không lấy từ Surefire (mặc định báo 0 JUnit test).

Đã kiểm tra cú pháp JavaScript cho UI tìm node, chia sẻ lại và dọn khối. Bản slide V2 được render; các trang thay đổi được xem trực tiếp, kiểm tra cấu trúc/bố cục đạt không có finding. Chưa mở bằng PowerPoint desktop; không lặp lại bước nhập bằng Artifact Tool đã timeout ở phiên trước.

Demo ba JVM phiên mới đã đạt cả discovery UDP, nhận từ hai nguồn, dọn chunk và khởi động lại sau khi dọn: `demo-data/20261213-004113-5cf03c/smoke-result.json`. Sau khi làm kiểm tra discovery tương thích với trường hợp LAN có thêm node khác, script được chạy lại thành công tại `demo-data/20261213-004817-81faa6/`. Script kết thúc exit code 0; các cổng TCP 8081–8083 đã được kiểm tra giải phóng. Phép đo một nguồn/hai nguồn trên mã mới được lưu tại `target/midterm-evidence-1767924813922477049/` và cập nhật `MINH_CHUNG_THUC_NGHIEM.md`/CSV; vẫn chỉ là đo loopback một lượt.

## Bổ sung hồ sơ và demo giữa kỳ

Đã chạy `midterm-check.ps1` trên JDK 21.0.7: toàn bộ **35 kiểm tra đạt** và công cụ minh chứng một nguồn/hai nguồn chạy thành công. Dữ liệu kiểm thử: `target/integration-5708829003966620648/`; dữ liệu đo: `target/midterm-evidence-3931462763137133952/`.

Xem số đo và điều kiện trong `MINH_CHUNG_THUC_NGHIEM.md`, CSV cùng tên. Tệp gồm 17 khối; ca hai nguồn thực nhận 9 khối từ A, 8 khối từ B, cả hai tệp đầu ra khớp SHA-256. Đây là phép đo một lần trên loopback, không phải LAN thật.

Đã chạy `demo.ps1 -SmokeTest -SizeMiB 4` thành công với **3 tiến trình JVM riêng**, hai nguồn cùng cấp chunk, hash tệp nhận đúng, nguồn và máy nhận được tắt/mở lại bằng process handle của script và khôi phục dữ liệu. Lượt có kiểm tra khởi động lại lưu tại `demo-data/20261212-234113-6667fe/smoke-result.json`. Script trả exit code 0 sau khi dừng các tiến trình demo. Hai script PowerShell đã qua kiểm tra cú pháp.

Hồ sơ tổng hợp: `BAO_CAO_GIUA_KY.md`. Phiếu để nhóm ghi kết quả LAN thật: `PHIEU_KIEM_THU_LAN.md`, giữ trạng thái chưa kiểm tra đến khi có chạy thực tế. Cấu hình Maven, NetBeans/VS Code và mã nguồn ứng dụng chính được giữ nguyên trong lần bổ sung này.

## Bổ sung kiểm tra tương thích NetBeans và VS Code

Sau khi bổ sung `nbactions.xml` và cấu hình chạy Maven:

- Dùng Maven đi kèm **NetBeans 22** với **JDK 21**: `mvn package` đạt **BUILD SUCCESS**, biên dịch với `release 21` và tạo `target/lan-transfer.jar`.
- Chạy bộ kiểm thử bằng `org.codehaus.mojo:exec-maven-plugin:3.1.0:exec`, classpath scope `test`, lớp `vn.doan.laptrinhmang.IntegrationTest`: **35/35 kiểm tra đạt**, Maven trả **BUILD SUCCESS**. Dữ liệu lượt này: `target/integration-15012983688755514683/`.
- XML của `pom.xml`, `nbactions.xml` và JSON cấu hình VS Code đã được đọc kiểm tra hợp lệ; các cấu hình cùng dùng `vn.doan.laptrinhmang.Main`.
- Lệnh `process-classes org.codehaus.mojo:exec-maven-plugin:3.1.0:exec` với cấu hình mặc định đã khởi động `Main` thành công trên JDK 21, dùng đúng `D:\DoAnLapTrinhMang\data` và cổng 8080. Kiểm tra HTTP của dashboard, JavaScript, token và JSON trạng thái đều đạt. Phiên chạy thử đã được dừng để IDE có thể dùng lại cổng.

Quá trình xác nhận dùng cache Maven riêng trong `.build/maven-repository` để giữ nguyên cache người dùng. Lượt chạy Maven đầu bị môi trường công cụ chặn mạng tải plugin; lượt được cấp quyền mạng đã tải dependency và build thành công. Khi mở IDE lần đầu, Maven có thể tải plugin vào cache mặc định của IDE/người dùng.

Đây là kiểm tra qua Maven đi kèm NetBeans, chưa phải kiểm thử thao tác trực tiếp trên cửa sổ NetBeans hoặc VS Code. Hướng dẫn mở cùng project nằm trong `docs/MO_BANG_NETBEANS_VSCODE.md`.

## Build và kiểm thử tích hợp

Đã chạy thành công trên Windows với JDK 24, biên dịch tương thích Java 21:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1 -Test
```

Kết quả lượt cuối quan sát được:

```text
Built target/lan-transfer.jar
PASS: two-source transfer, discovery, UTF-8, control guards, chunk bounds
PASS: reject corrupt source and switch to healthy source
PASS: all sources offline, persisted progress, restart, repair bad saved chunk, resume
PASS: empty file and modified source detection
ALL TESTS PASSED (35 assertions)
```

Dữ liệu của lượt này: `target/integration-6709474914964916564/`. Các kiểm tra dùng HTTP server thật trên cổng loopback, các nguồn chậm/sai dữ liệu giả lập, và thư mục tạm riêng trong project. Nội dung đầu ra được đối chiếu kích thước và SHA-256 với tệp gốc.

| Tình huống | Kết quả quan sát |
|---|---|
| Một tệp lấy từ hai node | Cả hai nguồn đóng góp khối, tệp đích đúng hash |
| Một nguồn trả dữ liệu sai | Loại khối sai và tải từ nguồn còn lại |
| Tắt toàn bộ nguồn | Chuyển WAITING và giữ các khối đã nhận |
| Nguồn trở lại khi phiên còn chạy | Tự tiếp tục mà không cần nhấn resume |
| Tạm dừng chủ động | Chuyển PAUSED và lưu khối |
| Mở lại node nhận | Khôi phục phiên PAUSED từ đĩa |
| Một khối lưu bị hỏng | Loại khối hỏng khi khôi phục, tải lại và hoàn tất đúng hash |
| Tệp rỗng, khối cuối ngắn, tên Unicode | Truyền và kiểm tra thành công |
| ID không hợp lệ, chỉ số khối vượt giới hạn | Từ chối yêu cầu |
| API quản trị thiếu token | HTTP 403 |
| Danh mục peer | Không xuất đường dẫn nguồn trên đĩa |
| Tệp nguồn thay đổi sau khi công bố | Không phục vụ khối cũ như dữ liệu hợp lệ |

Lượt thử ban đầu có giới hạn chờ 20 giây đã timeout. Bản kiểm thử hiện tại cho tối đa 60 giây ở bước chờ hoàn tất và in trạng thái khi lỗi; timeout mạng của ứng dụng vẫn là 2 giây kết nối và 6 giây đọc. Lượt cuối chạy tuần tự, không có node khóa JAR trong khi build, và đạt đầy đủ.

## Giao diện và slide

Đã kiểm tra qua HTTP: trang HTML được phục vụ, chữ tiếng Việt có trong nội dung, cú pháp JavaScript hợp lệ, token được chèn vào trang, API trạng thái trả JSON và từ chối yêu cầu không có token.

Đã render và xem từng trang trong bộ 18 slide PowerPoint: tiêu đề, tên thành viên, sơ đồ, nội dung và tiếng Việt hiển thị rõ, không thấy cắt chữ hoặc chồng nội dung. File PowerPoint được kiểm tra cấu trúc gói và hình học bố cục trước khi giao. Bước nhập lại bằng Artifact Tool không hoàn tất vì tiến trình kiểm tra bị timeout, nên không coi bước đó là đã đạt.

Chưa xác nhận thao tác giao diện trực tiếp trong trình duyệt vì công cụ điều khiển trình duyệt bị timeout. Chưa kiểm thử bằng PowerPoint desktop, trên nhiều máy LAN thật hoặc đo tốc độ truyền thực tế. Các kiểm tra trên không thay thế buổi chạy thử trong điều kiện mạng của lớp.
