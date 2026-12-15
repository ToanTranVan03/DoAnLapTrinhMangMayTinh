> Bản nghiệm thu mới đạt 342 assertion, có thống kê tích lũy và Word V3 kiểm tra cấu trúc. Các kết quả 282/329 bên dưới là mốc trước. Xem [nghiệm thu hiện hành](NGHIEM_THU_DO_AN_GIUA_KY.md).

# Tổng kết hoàn thiện giữa kỳ

## Kết quả đã kiểm tra

Đã rà soát source, UI, script, POM, cấu hình IDE và tài liệu. Kiểm tra Git trước sửa không có thay đổi chưa commit. Giữ tên/mục tiêu đề tài, Java 21 và cấu trúc Maven. Không commit hoặc push trong đợt này. Các bản slide cũ giữ nguyên.



| Hạng mục | Kết quả |

|---|---|

| Build bằng build.ps1 | Đạt |
| Maven offline test qua Maven NetBeans | BUILD SUCCESS, 282 assertion |

| Bộ kiểm thử trước sửa | 262 assertion, 5 suite |

| Bộ sau sửa | 282 assertion, 6 suite |

| Quan sát mới | 20 assertion đạt |

| Edge headless với node thật | Dashboard, log filter, bins, nguồn, pause/resume và SHA-256 đạt |

| Benchmark A/B/A+B | 9/9 lượt đạt, hash kiểm độc lập |
| Smoke ba nguồn đầy đủ | 13 khối từ cả 3 URL, SHA-256 toàn tệp khớp |

| Mermaid | 13/13 parse và render SVG đạt |

| V3 | 22 slide, render từng trang, kiểm cấu trúc/layout và HTML navigation đạt |

| LAN vật lý và Wireshark | Chưa thực hiện |

Assertion là điều kiện kiểm tra, không phải số test case. Kiểm thử fault injection dùng proxy chậm/sai/offline. Maven Surefire có thể in 0 test vì các suite là main độc lập, cần đọc phần exec plugin và thông báo assertion.



## Đã sửa và triển khai

DownloadJob có snapshot khối tối đa 256 bins, recovered/failed/active, nguồn quan sát từng khối, byte hợp lệ/lỗi theo URL và số yêu cầu lại/thử nguồn kế. finally xóa inFlight khi lỗi hoặc dừng. LanNode có bind/IP và log discovery/manifest giới hạn 60 dòng. UI tận dụng poll cũ, thêm dashboard, topology, bảng nguồn, tooltip và lọc nhật ký.

Giữ log phiên 25 dòng. Nguồn gốc khối, retry/failover và byte/lỗi theo nguồn mới chỉ có trong tiến trình. Số khối lịch sử giữ cơ chế lưu cũ. Không thu TCP SYN/ACK hoặc đo tốc độ tức thời từng nguồn.



## Thực nghiệm loopback

Tệp benchmark **3145745 byte**, 4 khối, 3 lượt mỗi cấu hình. Nguồn và receiver cùng một máy, địa chỉ localhost/cổng riêng. Không giới hạn tốc độ benchmark, rarest-first. Mỗi trial có node/thư mục mới.

| Trường hợp | Lượt đạt | Median giây | Median MiB/s |

|---|---|---|---|

| A | 3/3 | 0.084152 | 35.650 |

| B | 3/3 | 0.054850 | 54.695 |

| AB | 3/3 | 0.056004 | 53.568 |



Mọi lượt A+B nhận 2 khối A và 2 khối B. Tệp nhỏ, phép đo chịu ảnh hưởng khởi tạo JIT, cache và I/O. A+B không nhanh hơn B trong median lần này. Không suy rộng số liệu thành kết luận LAN hoặc luôn nhanh hơn một nguồn.

Bằng chứng máy đọc được tại [KET_QUA_BENCHMARK_LOOPBACK_V3.json](KET_QUA_BENCHMARK_LOOPBACK_V3.json). Dữ liệu và logs thô cục bộ trong .build/midterm-v3/benchmark/. Ảnh UI thử nghiệm thật tại images/ui-network-demo.png. Đây là ảnh loopback, không phải LAN vật lý hay Wireshark.



## Đối chiếu yêu cầu Excel và ghi âm

| Nội dung | Tài liệu đáp ứng | Phần còn nhóm xác nhận |

|---|---|---|

| Tên đề tài, lý do, thành viên | Báo cáo, V3 slide 1–4 | Thông tin trường/GV/MSSV chưa cung cấp |

| Phân công và timeline | KE_HOACH_NHOM, V3 slide 20 | Đóng góp/ngày thật |

| Phác thảo giao diện, chức năng | Ảnh UI và slide 5 | AI hỗ trợ phác giao diện, không thành tính năng AI |

| Công nghệ/kỹ thuật | KIEN_THUC, GIAI_THICH_SOURCE_CODE | Thành viên cần tự học và giải thích |

| Giao thức web, HTTPS | TCP/UDP/HTTP/TLS/mTLS, endpoint và sơ đồ | Demo phải nêu HTTP hay HTTPS thực tế |

| Luồng dữ liệu | SO_DO_HE_THONG, slide 15–16 | Thực hành demo trực tiếp |

| Ghi âm 00:21–00:41 | Giải thích công nghệ/giao thức | Không chỉ liệt kê nút UI |

| Ghi âm 00:41–01:35 | Cơ chế, vị trí áp dụng và số dòng code | Luyện phản biện |

Không tự chốt ngày báo cáo từ âm thanh chưa rõ. Mốc thời gian tương đối và phân công đều là đề xuất.



## Ma trận tình huống

| Tình huống | Kiểm chứng |

|---|---|

| Một/hai nguồn, tệp rỗng, Unicode, khối cuối ngắn | IntegrationTest và DeploymentTest |

| Nguồn sai hash, mất toàn nguồn, nguồn quay lại, restart và chunk đĩa hỏng | IntegrationTest |

| UDP, forwarding chunk, auto-seed, nhiều phiên | NetworkExtensionTest |

| HTTPS, mTLS, sai trust/SAN, hủy/xóa | SecurityLifecycleTest |

| Rarest-first, legacy, cap chung, settings và lịch sử | TransferOptimizationTest |

| Đóng góp nguồn, bins lớn, recovered, retry/failover | ObservabilityTest |

| Tải A/B/A+B lặp lại và hash độc lập | Benchmark, 9 lượt loopback |

| Capture gói tin, LAN vật lý, tắt máy vật lý | Chưa thực hiện |

Đã chạy thêm smoke ba nguồn HTTP đầy đủ với tệp 12582929 byte, 13 khối, cả 3 URL đóng góp và hash toàn tệp khớp. Đây là kiểm tra chức năng riêng, không cộng vào 282 assertion của sáu suite. Chưa có benchmark hiệu năng riêng ba nguồn. Tình huống nhiều nguồn cần thử thêm LAN thật bằng URL nhập thủ công hoặc UDP.



## Hướng dẫn chạy

Tại D:/DoAnLapTrinhMang chạy PowerShell.

~~~powershell

powershell -NoProfile -ExecutionPolicy Bypass -File .\build.ps1 -Test

powershell -NoProfile -ExecutionPolicy Bypass -File .\demo.ps1 -SizeMiB 64 -FirstPort 8081

~~~

Mở http://localhost:8083 cho R, chỉnh cap trước khi tải. Console demo có A/B/R bật tắt và Q kết thúc. Kịch bản ngắn 3–5 phút và đầy đủ 10–15 phút ở KICH_BAN_DEMO.md.

NetBeans F6 chạy Main. VS Code F5 chọn LAN Transfer :8080, hoặc cấu hình :8084 khi NetBeans đang dùng 8080. Cần dừng và chạy lại node cũ để nạp backend mới, sau đó reload trang lấy token mới. Không chạy hai node cùng cổng/data.



## Slide và tài liệu học

PowerPoint mở docs/slides/BAO_CAO_GIUA_KY_V3.pptx rồi F5. HTML mở docs/slides/BAO_CAO_GIUA_KY_V3.html offline, trái/phải đổi trang, N ghi chú, F toàn màn hình. Có lời thuyết trình trong KICH_BAN_THUYET_TRINH_V3.md.

Thành viên cần nắm TCP/UDP/HTTP/TLS, hash/checkpoint, ranh giới trách nhiệm OS/JDK/ứng dụng, phương pháp đo và giới hạn. Dùng 45 câu trong CAU_HOI_PHAN_BIEN.md và bản đồ số dòng để tự luyện.



## Chưa thực hiện được và hướng cuối kỳ

Chưa có Wireshark/tshark tại máy này nên chưa capture, không tạo PCAP hay ảnh giả. Chưa có các máy LAN độc lập để xác nhận. Chưa xuất DOCX được kiểm tra hiển thị vì không tìm thấy Word/LibreOffice dùng cho render, báo cáo hiện có bản Markdown.

Chưa lưu bền nguồn gốc từng khối, chưa có heartbeat hoặc tốc độ tức thời từng nguồn. Ưu tiên cuối kỳ đo LAN, tối ưu theo nút thắt, kiểm soát dung lượng và lịch sử quan sát. Không thêm framework hoặc đổi giao thức chỉ để tăng số tính năng.



## Tệp thay đổi và tệp mới

Danh sách sau được ghi từ Git, không bao gồm tệp build/dữ liệu thử nghiệm bị ignore.

~~~text
 M README.md
 M build.ps1
 M docs/BAO_CAO_GIUA_KY.md
 M docs/BO_SUNG_MANG_PHAN_TAN.md
 M docs/DO_LAN_VA_QUAN_LY_CHIA_SE.md
 M docs/KET_QUA_KIEM_THU.md
 M docs/KE_HOACH_NHOM.md
 M docs/KICH_BAN_DEMO.md
 M docs/MINH_CHUNG_THUC_NGHIEM.md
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
?? docs/CAU_HOI_PHAN_BIEN.md
?? docs/DANH_GIA_HIEN_TRANG.md
?? docs/DOI_CHIEU_GIAO_THUC_VA_CODE.md
?? docs/GIAI_THICH_SOURCE_CODE.md
?? docs/HUONG_DAN_WIRESHARK.md
?? docs/KET_QUA_BENCHMARK_LOOPBACK_V3.json
?? docs/KIEN_THUC_LAP_TRINH_MANG.md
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
?? src/test/java/vn/doan/laptrinhmang/ObservabilityTest.java
~~~
