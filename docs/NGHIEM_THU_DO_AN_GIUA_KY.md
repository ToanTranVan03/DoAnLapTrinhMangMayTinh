> Ghi nhận của giai đoạn kiểm tra trước khi công khai. Việc commit/push được thực hiện riêng theo yêu cầu sau đó; xem [README hiện hành](../README.md). Các câu “chưa commit/push” bên dưới mô tả thời điểm lập biên bản.

# Nghiệm thu đồ án giữa kỳ
Ngày kiểm định 15/12/2026. Đề tài của Nhóm 1 là Xây dựng hệ thống truyền tệp phân tán đa nguồn trong mạng LAN có khả năng phục hồi khi mất kết nối.

## 1 Tổng quan và mức sẵn sàng
**Sẵn sàng báo cáo và demo trong môi trường loopback đã kiểm chứng, có điều kiện trước khi kết luận LAN vật lý.** Chưa có bằng chứng ba máy Windows độc lập hoặc PCAP. Nhóm cần xác nhận phân công, luyện phản biện và thử mạng/phần cứng sẽ dùng. Điểm tham khảo theo thang người dùng đưa là **8,0/10**, không phải điểm chính thức hay đánh giá năng lực cá nhân.

Đã giữ toàn bộ thay đổi chưa commit trước nghiệm thu, tạo bản trước sửa trong .build/acceptance/before. Deck trước nghiệm thu nằm tại slides/archive/V3_truoc_nghiem_thu. Không commit hoặc push GitHub trong lần này.

## 2 Đối chiếu yêu cầu giảng viên
| Yêu cầu | Mức đáp ứng | Minh chứng | Điểm còn thiếu | Ưu tiên | Khắc phục |
|---|---|---|---|---|---|
| Tên đề tài và thành viên | Đáp ứng theo Excel | BAO_CAO_GIUA_KY, slide1–2 | Chưa có thông tin trường/GV/MSSV | P0 | Nhóm bổ sung khi có thông tin thật |
| Lý do, mục tiêu và phạm vi | Đáp ứng | Slide3–4, báo cáo | Cần người trình bày giải thích theo ngữ cảnh lớp | P0 | Luyện trình bày bài toán và giới hạn LAN |
| Phân công và timeline | Có bản đề xuất | KE_HOACH_NHOM, slide20 | Chưa xác nhận đóng góp/ngày thật | P0 | Nhóm xác nhận, gắn commit/review thực tế |
| Phác thảo giao diện và chức năng | Có UI và ảnh E2E thật | Slide5, UI, KICH_BAN_DEMO | Không có yêu cầu tích hợp AI vào runtime | P1 | Giới thiệu gọn, chuyển sang cơ chế |
| Công nghệ và kỹ thuật | Đáp ứng bằng tài liệu/code | KIEN_THUC, GIAI_THICH_SOURCE_CODE | Chưa quan sát khả năng giải thích trực tiếp của thành viên | P0 | Mỗi người đọc code phần phụ trách |
| Giao thức và cơ chế theo ghi âm | Đáp ứng nội dung đã xác nhận | TCP/UDP/HTTP/TLS, slide7–16 | Chưa có packet capture minh chứng tại máy này | P0 | Dùng HUONG_DAN_WIRESHARK, không gọi log là SYN/ACK |
| HTTPS và luồng dữ liệu theo Excel | Đáp ứng kỹ thuật/tài liệu | SecurityLifecycleTest, SO_DO_HE_THONG | HTTP mặc định, HTTPS/mTLS cần đúng store/trust/SAN | P0 | Demo chế độ nào nói đúng chế độ đó |
| Vị trí áp dụng trong source | Đã có bản đồ method/dòng | DOI_CHIEU_GIAO_THUC_VA_CODE | Số dòng sẽ đổi nếu sửa tiếp | P1 | Cập nhật theo source cuối |
| Nội dung âm thanh chưa rõ | Không suy diễn | DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15 | Không chốt hạn nộp/tỷ lệ từ đoạn nhiễu | P0 | Xác nhận trực tiếp với lớp khi cần |

Căn cứ là Excel và phần đầu âm thanh đã phân tích, không dùng đoạn nhiễu để tự đặt lịch. Bản nhận dạng ghi âm là diễn giải có sai số, không phải biên bản nguyên văn.

## 3 Các vấn đề phát hiện và sửa
Không phát hiện lỗi mức Critical trong phạm vi đã kiểm. Điều này không phải chứng minh không còn lỗi hoặc bảo đảm an toàn Internet. Các mức bên dưới đánh giá ảnh hưởng tới độ đúng, khả năng phục hồi và demo hiện tại.
| Mã | Mức | File và method | Nguyên nhân | Tình huống và ảnh hưởng | Khắc phục | Kiểm chứng |
|---|---|---|---|---|---|---|
| H1 | High | LanNode.download/close | Giữ monitor node khi chờ manifest hoặc await shutdown | Nguồn chậm giữ request khác chờ, status kém phản hồi | Network I/O ngoài monitor, kiểm lại job/giới hạn trong đoạn khóa cuối | AcceptanceRegressionTest.responsiveManifest, status trả trong 2s |
| H2 | High | Wire.atomicWrite | Đổi tên đích có thể gặp AccessDenied ngắn hạn trên Windows | Đã gặp ERROR trong test phục hồi dù chunk hợp lệ còn giữ | Thử lại tối đa 5 lần với chờ tăng ngắn, interrupt vẫn được truyền | transientFileLock khóa đích thật, kiểm byte và dọn tệp tạm |
| H3 | High | LanNode.handle peer | Virtual threads không tự giới hạn số byte[] phản hồi đồng thời | Nhiều client có thể tăng bộ nhớ của phần phục vụ chunk | Semaphore 16 phản hồi peer, quá tải trả 503, luôn release trong finally | peerBudget kiểm busy, admin status, recovery và nhánh lỗi; chưa phải kiểm tải/DoS thực tế |
| M1 | Medium | DownloadJob.restoreStatistics/checkpoint | sourceBytes, failures, retries, failovers mới chỉ có RAM | Restart làm mất đóng góp chi tiết dù tổng nền còn | TelemetryVersion2 trên format nền1, giữ đọc legacy và tách process counters | history/retryAcrossRestart, dữ liệu cũ và hỏng |
| M2 | Medium | DownloadJob.fetchObserved/json | done/byte và sourceBlocks cập nhật ở hai vùng khác nhau | Snapshot có thể thấy khối/byte mới nhưng nguồn chưa tăng | Cùng monitor cho trạng thái và bộ đếm lưu thành công | Kiểm snapshot tổng source chunks bằng khối hoàn tất, E2E hash |
| M3 | Medium | renderNetwork/log | Kết quả nguồn phụ thuộc thứ tự job, log trộn UTC với giờ thiếu ngày | Nguồn cũ có thể che kết quả mới và thứ tự log gây hiểu nhầm | observedAt, ưu tiên in-flight, log mới ISO UTC và sắp thời gian | Browser kiểm timestamp hai job, ảnh E2E từ dữ liệu thật |
| M4 | Medium | index.html CSS | Grid con giữ min-width tự động của bảng 650px | Tràn ngang được tái hiện ở viewport980 | minmax(0,1fr), min-width0 và table-scroll | E2E phát hiện lần đầu, sau sửa pass980 và390 |
| M5 | Medium | DownloadJob.remove | Đánh dấu removed trước khi filesystem xóa xong | Lỗi khóa file làm job bị chặn dù vẫn còn dữ liệu | Chỉ đặt removed sau xóa thành công, giữ manifest đến cuối | removalRetry khóa chunk, kiểm còn đọc được và xóa lại |
| M6 | Medium | validateSaved/constructor | Hash cả phiên dưới monitor và hoàn tất sau cleanup không tô recovered | Tệp lớn làm status chờ I/O, ảnh phục hồi thiếu chính xác | Hash ngoài monitor, cập nhật trạng thái ngắn; tệp cuối hợp lệ đánh recovered | Integration repair, restart/cleanup history; chưa benchmark100GiB |
| M7 | Medium | NetworkExtensionTest fixture | TCP port0 không bảo đảm UDP cùng số cổng trống | Đã gặp failure UDP listener bound khi chạy lại | Cấp fixture tối đa8 lần và kiểm UDP sẵn sàng, vẫn giữ kiểm discovery/nonce | Build sạch sau sửa giữ55 assertion của suite, không bỏ qua test |
| L1 | Low | Slide18/19/21, câu41 và tài liệu | Số kiểm tra và phạm vi thống kê cũ | Báo cáo không khớp mã nghiệm thu | Đồng bộ số cuối, median mới, giữ archive trước sửa | Kiểm PPTX/HTML/Markdown/notes cùng dữ liệu |
| L2 | Low | Git ignore và hướng dẫn | Dữ liệu TLS/data-* có thể phát sinh ngoài thư mục đã loại | Có nguy cơ đưa nhầm store hoặc dữ liệu chạy vào commit sau | Ignore key/store/env/data-*, rà soát đường dẫn Downloads không cần thiết | Quét tệp candidate không thấy mẫu bí mật, build bản sao tệp Git |

Các lỗi được giữ bằng log hoặc test hồi quy. Có một lần build thất bại do khóa ghi checkpoint ngắn hạn Windows và một lần do giả định cấp cổng UDP của fixture, đều được điều tra. Không bỏ qua assertion hay chuyển thành PASS giả. Các lỗi import/BOM trong quá trình thêm test cũng đã sửa trước build cuối.

## 4 Rà soát kiến trúc và mã nguồn
| Thành phần | Nội dung rà soát | Kết luận và giới hạn |
|---|---|---|
| Main | CLI, lựa chọn TLS, shutdown hook | Không đổi công nghệ, giữ release21; Main là entry IDE |
| LanNode | Guard loopback/Host/token, endpoint, admission, server lifecycle | Đã sửa khóa và budget peer; chưa có ACL người dùng/WAN |
| Wire | Timeout, bounded response, resource close, TLS hostname, atomic write | Đã thêm retry AccessDenied; timeout đọc không phải deadline toàn phiên |
| PeerDiscovery | Nonce/instance/port, broadcasts, socket close | Discovery best effort; UDP lỗi không làm HTTP mất khả năng chạy |
| Manifest | ID/hash, size/chunks, tên, encode/decode | Giới hạn100GiB là ràng buộc metadata, chưa truyền100GiB thực |
| Availability | Clone BitSet, bounds và identity | Chỉ là gợi ý lập lịch, luôn kiểm hash khi nhận |
| ChunkPlanner | Rarest-first snapshot, rotate, unknown legacy | Không khẳng định tối ưu toàn mạng |
| DownloadJob | State, atomic chunks, restart, counters, snapshot, lifecycle | Đã sửa thống kê và removal; checkpoint chưa transaction/fsync chung |
| TlsSettings | PKCS12, KeyManager, TrustManager, SSLContext | TLS1.2/1.3 và mTLS được suite kiểm; chưa có triển khai chứng thư tổ chức |
| BandwidthLimiter | Token bucket chung, cancellation và live config | Áp dụng chunk tải vào, không giới hạn toàn NIC/upload |
| TransferPolicy | Validate, immutable volatile, save before apply | Đã kiểm live settings và restart |
| SharingPreferences | Disabled ID/path, publish lại, store legacy | Đã kiểm không tự bật đường dẫn đổi nội dung |
| Benchmark | Fresh receiver/trial, độc lập hash, median và eligibility | 9/9 đo mới cùng máy; URL không chứng minh số máy |
| Frontend | Escape, token, bins<=256, labels, responsive, errors | Đã xem trạng thái thật; nguồn là quan sát gần nhất, chưa heartbeat |
| Scripts/tests | JDK21, NetBeans Maven, Java mains, TLS và evidence | Maven/PowerShell đều chạy được; Surefire0 không đại diện số assertion |

Đã kiểm trách nhiệm OS/JDK/ứng dụng, kết nối/stream đóng trong finally, giới hạn phản hồi, kiểm hash trước công bố, điều khiển đồng thời và các nhánh phục hồi. Không có dịch vụ AI trong luồng byte. Giới hạn 16 phản hồi peer là lựa chọn triển khai kiểm soát phần byte phản hồi, không phải biện pháp chống mọi kiểu DoS hay yêu cầu của giảng viên.

## 5 Kết quả kiểm thử mới nhất
| Suite | Assertion đạt |
|---|---|
| IntegrationTest | 35 |
| NetworkExtensionTest | 55 |
| SecurityLifecycleTest | 47 |
| TransferOptimizationTest | 66 |
| DeploymentTest | 59 |
| ObservabilityTest | 20 |
| AcceptanceRegressionTest | 60 |

Tổng **342 assertion trong 7 suite** trên Windows. Mốc đầu đợt là 282, có thêm 60 assertion hồi quy. Maven clean package báo BUILD SUCCESS. Script build.ps1 -Test cũng đã chạy, các lần trước đạt 333 ở giai đoạn chưa bổ sung budget/removal cuối. Log cuối là .build/acceptance/maven-final.log. Không gán 333 là kết quả cuối.

Đây là các main kiểm thử được exec-maven-plugin gọi trong phase test. Surefire có thể in 0 JUnit test. Một tình huống chứa nhiều assertion. Các bộ tích hợp dùng socket thật trên cùng máy và fault injection. Một số bài thuần xử lý manifest/bitmap/planner là unit checks nằm trong cùng suite. E2E tạo JVM riêng và trình duyệt thật headless. Benchmark đo thời gian, không thay cho correctness tests. Loopback có thể chứng minh cơ chế nhưng chưa chứng minh hiệu năng/routing LAN.

## 6 Kết quả demo đầu cuối
Tệp E2E có **25165841 byte**, SHA-256 **e901779fa65b20f85fb3934253769ec40b0ec7ff3f871169753af7a2d8f74673**. Các nguồn đã thực sự đóng góp khối. Đã thực hiện discovery UDP, index/catalog/manifest, tải hai nguồn, dừng A, dừng B, WAITING giữ tiến độ, mở B, tạm dừng và restart R, kiểm checkpoint/counters, resume, hash toàn tệp, cleanup rồi tải lại từ R ở node khác.

Ảnh thật trong .build/acceptance/screens gồm chưa nguồn, một nguồn, hai nguồn, đang tải, A lỗi, WAITING, khôi phục PAUSED, hoàn tất, viewport980/390, lỗi nhập và receiver ngắt. Dùng MINH_CHUNG_E2E_NGHIEM_THU.json để tra tóm tắt. Test timestamp dùng fixture xác định riêng để kiểm logic tổng hợp, không dùng fixture làm ảnh minh chứng.

HTTPS/mTLS được SecurityLifecycleTest kiểm với TLS store riêng, gồm trust/SAN/client certificate. E2E trình duyệt vừa mô tả là HTTP, không gọi lượt đó là truyền mã hóa.

## 7 Phép đo benchmark
Tệp **3145745 byte**, 3 lượt mỗi A/B/A+B, receiver và thư mục riêng từng trial. Cả 9 lượt thành công, kiểm hash độc lập. Mọi trial A+B có cả hai nguồn đóng góp 2 khối mỗi nguồn.
| Cấu hình | Lượt đạt | Median giây | Median MiB/s |
|---|---|---|---|
| A | 3/3 | 0.082956 | 36.164 |
| B | 3/3 | 0.055602 | 53.955 |
| AB | 3/3 | 0.055220 | 54.328 |

Dữ liệu ở KET_QUA_BENCHMARK_NGHIEM_THU.json. File nhỏ, polling 25 ms, JIT/cache/CPU/đĩa có ảnh hưởng. Không suy ra LAN hoặc tốc độ tăng tuyến tính. Đọc cả baseline A và B, không chọn riêng baseline chậm để quảng bá lợi ích.

## 8 Giao diện slide và Word
Network Dashboard đã kiểm từ request thật, có trạng thái nguồn theo timestamp, log UTC, thống kê tích lũy và process, lưới<=256, thanh tỷ lệ byte và bảng cuộn ngang. Tốc độ là trung bình phiên, ở WAITING vẫn có thể khác0, không phải đo tức thời.

V3 có 22 slide, đã nhập lại PPTX để sửa đối tượng, giữ thiết kế và bản cũ, render từng trang và kiểm HTML. Bảng từng slide tại DANH_GIA_22_SLIDE_V3.md, giải thích thêm client/server/seq/ack ở slide 8, cập nhật kết quả và hạn chế ở 18/19/21. Không tuyên bố mở PowerPoint desktop.13 Mermaid/SVG đã parse/render; sơ đồ là mô hình, không phải capture.

BAO_CAO_GIUA_KY_V3.docx được tạo bằng python-docx, có mục lục trường TOC, số trang PAGE, bảng và hai sơ đồ. ZIP/XML và đọc lại bằng python-docx đạt. Render bị chặn bởi thiếu soffice.exe và không tìm thấy Word. **Chưa kiểm tra trực quan bố cục Word**, cần cập nhật mục lục/số trang khi mở Word và rà trang trước khi nộp.

## 9 Điểm tham khảo
| Tiêu chí | Tối đa | Điểm hiện vật | Lý do chưa tối đa |
|---|---|---|---|
| Đáp ứng yêu cầu giữa kỳ | 1 | 0.9 | Phân công/timeline cần nhóm xác nhận |
| Kiến thức giao thức mạng | 2 | 1.6 | Chưa có PCAP và chưa quan sát nhóm giải thích trực tiếp |
| Kiến trúc và kỹ thuật mạng | 2 | 1.6 | Chưa có transaction/fsync chung và kiểm tải dài hạn |
| Chức năng và phục hồi | 1.5 | 1.3 | Đã kiểm socket/tiến trình thật, chưa có ba máy vật lý |
| Kiểm thử và minh chứng | 1 | 0.8 | Có hồi quy và benchmark, thiếu LAN/capture thực tế |
| Giao diện và demo | 1 | 0.8 | E2E và responsive đạt, chưa kiểm máy chiếu/mạng buổi báo cáo |
| Slide và tài liệu | 1 | 0.8 | PPT/HTML đã render, DOCX chưa kiểm bố cục bằng Word |
| Khả năng phản biện | 0.5 | 0.2 | Có 45 câu/15 trọng tâm, chưa đánh giá thành viên nói trực tiếp |

Tổng8,0/10. Đây là thang tự đánh giá người dùng cung cấp, không thay tỷ trọng chính thức trong Excel. Chỉ chấm theo code/tài liệu/bằng chứng quan sát, không suy ra cả nhóm đã hiểu. Để cải thiện cần thử LAN, có packet capture đúng ngữ cảnh, kiểm Word/máy chiếu và tập trả lời bằng code.

## 10 Hạn chế còn lại
- Chưa thử ba máy vật lý, mạng buổi báo cáo, Wi-Fi isolation/VLAN hay WAN/NAT.
- Chưa có Wireshark/PCAP. Đã có hướng dẫn card/loopback/filter/cách giải thích ảnh.
- Thống kê chỉ bền đến checkpoint, chưa transaction/fsync chung với chunk. Có thể thiếu đuôi sau crash, không phải lúc nào cũng phát hiện hết. Dữ liệu cũ/hỏng có historyCoverage, không tự bù nguồn.
- Chưa lưu bền nguồn gốc từng chỉ số chunk, chưa heartbeat hay tốc độ tức thời từng nguồn.
- Không stress 100 GiB hoặc tải kéo dài nhiều máy.16 slot peer không bảo đảm chống mọi DoS và chưa có timeout ghi riêng cho mọi client chậm.
- Byte tích lũy có thể gồm lần nhận lại chunk hỏng, khác received hiện tại. Trạng thái RESPONDED là kết quả yêu cầu cuối, không bảo đảm hiện online.
- Dọn/kiểm tệp cuối và ghép còn I/O nặng. Chưa quota/dọn tự động, ACL người dùng hay quản lý chứng thư tổ chức.
- Log giới hạn25/60 dòng và polling có thể mất trạng thái ngắn. Log legacy thiếu ngày không được sắp lại chính xác hoàn toàn.

## 11 Việc nhóm cần thực hiện trên máy thật
Làm theo HUONG_DAN_LAN_BA_MAY_WINDOWS.md, ghi IP/card/cổng/hash JAR, dùng cùng tệp ổn định tại A/B và chạy R. Xác nhận UDP hoặc nhập URL, thử cắt nguồn/restart và lưu JSON/CSV/hash. Thu PCAP trên mạng được phép theo HUONG_DAN_WIRESHARK.md. Mở Word/PowerPoint trên máy sẽ trình chiếu để kiểm font, mục lục, bố cục và tốc độ thao tác. Xác nhận công việc thật của từng người, không trình bày bảng đề xuất như đóng góp đã hoàn thành.

## 12 Checklist trước ngày báo cáo
- [ ] Xác nhận ngày/thời lượng với lớp, không lấy ngày từ đoạn âm thanh chưa rõ.
- [ ] Cùng phiên bản JDK/JAR trên máy demo và đủ dung lượng đĩa.
- [ ] Dừng node cũ, kiểm cổng/data riêng, reload khi token đổi.
- [ ] Chạy script test hoặc Maven và đọc thông báo assertion thực.
- [ ] Thử mạng/máy chiếu, chọn tệp/cap đủ thời gian cắt nguồn.
- [ ] Có ảnh/JSON/CSV/hash thật, ghi rõ loopback hay LAN vật lý.
- [ ] Bật TLS thì kiểm SAN/trust/mTLS, nói đúng HTTP hay HTTPS của lượt demo.
- [ ] Mỗi thành viên luyện 15 câu và mở được method minh chứng.
- [ ] Mở Word cập nhật TOC/PAGE, kiểm font và các trang trước khi nộp.
- [ ] Giữ phương án demo loopback nếu LAN bị chặn, nói rõ phạm vi.

## 13 Checklist trước khi push GitHub
- [x] Đã xem git status/diff và giữ thay đổi trước nghiệm thu.
- [x] Đã bổ sung ignore data-*/env/private key/store và giữ .build/target/demo/evidence ngoài Git.
- [x] Quét mẫu token/private key trên tệp candidate, không thấy mẫu khớp. Đây là kiểm tra mẫu, không chứng minh không có mọi loại bí mật.
- [x] Đã build và chạy đủ 342 assertion trong bản sao chỉ chứa tệp dự kiến Git, không cần thư mục dữ liệu cá nhân; JAR Java 21 khởi động, UI/API và token guard đạt.
- [ ] Nhóm rà lại ảnh và dữ liệu chẩn đoán LAN muốn chia sẻ.
- [ ] Xác nhận phân công/timeline và thông tin cá nhân cần công khai.
- [ ] Chỉ commit/push khi có yêu cầu mới. Lần này chưa thực hiện.

## 14 Hướng cuối kỳ
Ưu tiên đo LAN/PCAP và làm rõ nút thắt trước tối ưu. Khảo sát quota, checkpoint bền hơn, nguồn gốc từng khối, heartbeat, kiểm tải và chính sách trust. Không đổi sang framework hoặc Socket thuần chỉ để thêm công nghệ. Giữ các quyết định tham số như1MiB/4worker/16 slot là lựa chọn triển khai có thể đánh giá lại.

## 15 Danh sách tệp thay đổi và bằng chứng
Danh sách đầy đủ theo Git bên dưới gồm cả phần chưa commit từ giai đoạn trước. Phân biệt với snapshot .build/acceptance/before để xác định phần riêng của nghiệm thu. Chưa tạo commit/push.

~~~text
 M .gitignore
 M README.md
 M build.ps1
 M docs/BAO_CAO_GIUA_KY.md
 M docs/BO_SUNG_MANG_PHAN_TAN.md
 M docs/DOI_CHIEU_GHI_AM_GIUA_KY_2026-12-15.md
 M docs/DO_LAN_VA_QUAN_LY_CHIA_SE.md
 M docs/KET_QUA_KIEM_THU.md
 M docs/KE_HOACH_NHOM.md
 M docs/KICH_BAN_DEMO.md
 M docs/MINH_CHUNG_THUC_NGHIEM.md
 M docs/PHIEU_KIEM_THU_LAN.md
 M docs/THIET_KE.md
 M docs/TOI_UU_VA_MINH_CHUNG.md
 M docs/TRIEN_KHAI_TIEP.md
 M docs/YEU_CAU_GIUA_KY.md
 M docs/slides/README.md
 M pom.xml
 M src/main/java/vn/doan/laptrinhmang/BandwidthLimiter.java
 M src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java
 M src/main/java/vn/doan/laptrinhmang/DownloadJob.java
 M src/main/java/vn/doan/laptrinhmang/LanNode.java
 M src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java
 M src/main/java/vn/doan/laptrinhmang/Wire.java
 M src/main/resources/web/index.html
 M src/test/java/vn/doan/laptrinhmang/NetworkExtensionTest.java
?? docs/15_CAU_HOI_QUAN_TRONG_NHAT.md
?? docs/BAO_CAO_GIUA_KY_V3.docx
?? docs/CAU_HOI_PHAN_BIEN.md
?? docs/DANH_GIA_22_SLIDE_V3.md
?? docs/DANH_GIA_HIEN_TRANG.md
?? docs/DOI_CHIEU_GIAO_THUC_VA_CODE.md
?? docs/GIAI_THICH_SOURCE_CODE.md
?? docs/HUONG_DAN_LAN_BA_MAY_WINDOWS.md
?? docs/HUONG_DAN_WIRESHARK.md
?? docs/KET_QUA_BENCHMARK_LOOPBACK_V3.json
?? docs/KET_QUA_BENCHMARK_NGHIEM_THU.json
?? docs/KIEN_THUC_LAP_TRINH_MANG.md
?? docs/MINH_CHUNG_E2E_NGHIEM_THU.json
?? docs/SO_DO_HE_THONG.md
?? docs/TONG_KET_HOAN_THIEN_GIUA_KY.md
?? docs/diagrams/01.svg
?? docs/diagrams/02.svg
?? docs/diagrams/03.svg
?? docs/diagrams/04.svg
?? docs/diagrams/05.svg
?? docs/diagrams/06.svg
?? docs/diagrams/07.svg
?? docs/diagrams/08.svg
?? docs/diagrams/09.svg
?? docs/diagrams/10.svg
?? docs/diagrams/11.svg
?? docs/diagrams/12.svg
?? docs/diagrams/13.svg
?? docs/diagrams/README.md
?? docs/images/ui-network-demo.png
?? docs/slides/BAO_CAO_GIUA_KY_V3.html
?? docs/slides/BAO_CAO_GIUA_KY_V3.pptx
?? docs/slides/KICH_BAN_THUYET_TRINH_V3.md
?? docs/slides/NOI_DUNG_SLIDE_V3.md
?? docs/slides/archive/V3_truoc_nghiem_thu/BAO_CAO_GIUA_KY_V3.html
?? docs/slides/archive/V3_truoc_nghiem_thu/BAO_CAO_GIUA_KY_V3.pptx
?? docs/slides/archive/V3_truoc_nghiem_thu/KICH_BAN_THUYET_TRINH_V3.md
?? docs/slides/archive/V3_truoc_nghiem_thu/NOI_DUNG_SLIDE_V3.md
?? docs/slides/archive/V3_truoc_nghiem_thu/README.md
?? src/test/java/vn/doan/laptrinhmang/AcceptanceRegressionTest.java
?? src/test/java/vn/doan/laptrinhmang/ObservabilityTest.java
~~~

Kiểm tra giao nộp cuối xác nhận 97 tệp candidate Git không có mẫu bí mật khớp, bao gồm quét XML Office. Có 45 câu hỏi tổng và 15 câu trọng tâm, 22 slide, 13 SVG. Số này không thay thế rà soát nội dung thủ công trước khi công khai. Không commit/push.
