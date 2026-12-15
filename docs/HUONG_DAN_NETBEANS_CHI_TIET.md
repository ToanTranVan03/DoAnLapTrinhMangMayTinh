# Chạy LAN Transfer bằng Apache NetBeans 22

Dùng chung thư mục chứa [pom.xml](../pom.xml) với VS Code. Chỉ mở một project. Mỗi lần Run Project tạo một JVM. A và B công bố cùng tệp, R tải các khối từ cả hai. Cả ba chạy trên một laptop qua loopback.

**Trước khi chạy**, nếu 8081–8083 đang thuộc bộ demo PowerShell, bạn có thể dùng ngay phương án C. Muốn chuyển sang A hoặc B, kiểm tra chủ sở hữu rồi tự dừng đúng bộ cũ khi không còn lượt tải cần giữ. Đừng chạy Clean khi đang dùng JAR trong target.

## 1. Mở NetBeans

Mở Start, gõ Apache NetBeans IDE 22, chọn ứng dụng. Xem Help → About để kiểm tra phiên bản IDE và Java đang dùng.

## 2. Mở project Maven

Chọn File → Open Project, chọn thư mục DoAnLapTrinhMang trên ổ D có pom.xml, bấm Open Project. Chờ quét xong, chọn DoAnLapTrinhMang trong Projects (Ctrl+1). Không chọn src, target hay thư mục con trong .build. Nếu đã mở từ trước, lưu các tab đang sửa, đóng rồi mở lại project khi chưa chạy node để IDE đọc lại POM.

## 3. Chọn JDK

Tools → Java Platforms liệt kê các JDK. Nếu thiếu, dùng Add Platform → Java Standard Edition và chọn thư mục gốc JDK, không chọn bin. Trong Properties của project, kiểm tra Java Platform ở Sources nếu có. Chọn JDK 21 hoặc giữ JDK 22 đang hoạt động. Kiểm tra JDK thực tế ở dòng JAVA_HOME hoặc lệnh Java trong Output. Maven biên dịch với release 21. Không cần thay đổi biến môi trường Windows.

## 4. Kiểm tra cổng và Clean and Build

Chạy các lệnh PowerShell trong thư mục gốc project. Lệnh đầu chỉ dùng khi đã có phiên demo-control.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Status
Get-NetTCPConnection -State Listen -LocalPort 8080,8081,8082,8083,8084 -ErrorAction SilentlyContinue | Format-Table LocalAddress,LocalPort,OwningProcess
Get-NetUDPEndpoint -LocalPort 8080,8081,8082,8083,8084 -ErrorAction SilentlyContinue | Format-Table LocalAddress,LocalPort,OwningProcess
~~~

Nếu A/B/R thuộc demo-control và bạn muốn chuyển sang NetBeans, tự dừng bộ này bằng lệnh sau khi đã lưu công việc.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Stop
~~~

Kiểm tra lại cổng. Dừng các phiên khác dùng target bằng chính IDE hoặc terminal đã mở chúng trước khi Clean. Nhấp phải project → Clean and Build. Chờ BUILD SUCCESS. POM chạy bảy lớp kiểm thử qua exec-maven-plugin, xem các dòng PASSED và số assertion ngay cả khi Surefire ghi Tests run: 0. Kết quả build có target/lan-transfer.jar.

## 5. Tìm lớp chính

Projects → Source Packages → vn.doan.laptrinhmang → [Main.java](../src/main/java/vn/doan/laptrinhmang/Main.java). Lớp chạy là **vn.doan.laptrinhmang.Main**. Benchmark.java cần tham số đo riêng. Không dùng Run File (Shift+F6) để chọn node.

## 6. Chọn cấu hình chạy

Chọn project, tìm hộp **`<default config>`** trên thanh công cụ cạnh nút tam giác xanh hoặc menu Set Configuration của project. Chọn đúng một profile mỗi lần. NetBeans có thể hiển thị thêm tiền tố cho Maven profile. Nếu hộp bị ẩn, kiểm tra View → Toolbars hoặc menu Run → Set Project Configuration. Nếu chưa thấy profile, mở lại project và kiểm tra bốn ID trong pom.xml. Nếu IDE tắt tùy chọn hiển thị Maven profiles làm cấu hình, kiểm tra Tools → Options → Java → Maven. Dùng phương án B hoặc C nếu IDE không nhận cấu hình.

| Profile | Cổng | Thư mục riêng |
|---|---:|---|
| Run Default | 8080 | data |
| Run Source A | 8081 | data-netbeans-A |
| Run Source B | 8082 | data-netbeans-B |
| Run Receiver R | 8083 | data-netbeans-R |

Không chọn profile cũng dùng 8080. Mọi profile ở đây bind 127.0.0.1. [nbactions.xml](../nbactions.xml) lấy lan.port, lan.bind và lan.data từ Maven cho cả Run và Debug. Muốn debug, đặt breakpoint, chọn profile có cổng đang trống rồi chọn Debug Project. Không debug chồng lên node đang chạy. Khi thực hành LAN vật lý, dùng riêng run.ps1 với -Bind và -Data phù hợp, không dùng cấu hình loopback cho máy khác.

## 7. Chuẩn bị và mở từng node

Máy đã chuẩn bị dữ liệu thì bỏ qua lệnh tạo. Trên bản clone mới chưa có ba thư mục data-netbeans-*, chạy đúng một lần trước khi khởi động.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\prepare-netbeans-demo.ps1
~~~

Script tạo hai bản 128 MiB giống nhau trong shared của A và B, kiểm tra SHA-256, ghi peers.txt và settings.properties của R. Script không mở cổng. Nếu thư mục đã tồn tại, script dừng để bảo toàn dữ liệu. Khi đó kiểm tra tệp hiện có, không xóa thư mục. Có thể kiểm tra lại bằng lệnh dưới đây.

~~~powershell
Get-FileHash .\data-netbeans-A\shared\sample-128MiB.bin, .\data-netbeans-B\shared\sample-128MiB.bin -Algorithm SHA256
Get-Content .\data-netbeans-R\peers.txt, .\data-netbeans-R\settings.properties
~~~

1. Chọn Run Source A → nhấp phải project → Run. Chờ 8081 sẵn sàng.
2. Chọn Run Source B → Run. Chờ 8082 và kiểm tra lại A.
3. Chọn Run Receiver R → Run. Chờ 8083 và kiểm tra cả ba URL.

Dùng F6 nếu đúng project đang được chọn làm project chạy. Nếu IDE hỏi có kết thúc phiên cũ hay không, chọn Cancel và chuyển sang B hoặc C. Không bấm chạy lần nữa khi chưa rõ cổng nào đang dùng.

## 8. Đọc Output

Mở Window → Output → Output hoặc Ctrl+4. Tìm dòng LAN Transfer, số cổng và dòng Data. Ví dụ kỳ vọng cho A là http://localhost:8081 và đường dẫn kết thúc bằng data-netbeans-A. Nếu thấy 8080 khi đã chọn A, kiểm tra profile, tham số -P và Run Project. Khi server đang phục vụ, Maven còn chạy là bình thường. Việc dừng chủ động có thể làm lệnh exec báo mã thoát khác 0.

## 9. Mở ba tab

- [A – nguồn 1](http://127.0.0.1:8081)
- [B – nguồn 2](http://127.0.0.1:8082)
- [R – máy nhận](http://127.0.0.1:8083)

Đối chiếu cổng, đường dẫn dữ liệu trong Output và tệp mẫu. HTTP 200 một mình chưa phân biệt được bộ PowerShell với bộ NetBeans.

## 10. Công bố tệp

LanNode.restore tự công bố tệp trong shared khi khởi động. Xem danh sách chia sẻ tại A và B. Nếu cần công bố thủ công, lấy đường dẫn từ lệnh dưới, dán từng đường dẫn vào đúng giao diện nguồn rồi bấm **Công bố tệp**. Kiểm tra chia sẻ đang bật.

~~~powershell
Resolve-Path .\data-netbeans-A\shared\sample-128MiB.bin
Resolve-Path .\data-netbeans-B\shared\sample-128MiB.bin
~~~

## 11. Tải từ hai nguồn

Tại R, kiểm tra danh sách nguồn gồm hai dòng dưới. Có thể dùng **Tìm node** với dải 8081-8082 hoặc nhập thủ công rồi bấm **Lưu nguồn**.

~~~text
http://127.0.0.1:8081
http://127.0.0.1:8082
~~~

Đặt 1024 KiB/s và round-robin → **Lưu điều chỉnh**. Bấm **Tìm tệp**, kiểm tra tệp 128 MiB có hai nguồn rồi bấm **Tải tệp**. Quan sát lưới khối, nhật ký và số khối từ mỗi nguồn. 128 MiB ở 1 MiB/s cần khoảng 128 giây trở lên. Hai nguồn phải cùng có đóng góp để chứng minh lượt tải đa nguồn, không yêu cầu chia đều. Sau COMPLETED, so sánh SHA-256 tệp nhận với A/B.

~~~powershell
Get-ChildItem .\data-netbeans-R\downloads -File | Get-FileHash -Algorithm SHA256
~~~

Nếu đã có tệp hoàn tất, dùng một tệp mới có nội dung khác, sao chép giống nhau lên A/B và công bố lại. Chỉ đổi tên chưa tạo ID mới.

## 12. Dừng riêng từng node

Trong Output chọn đúng phiên, đọc lại dòng Data rồi bấm nút vuông đỏ Stop của phiên đó. Nếu không phân biệt được các tab, kiểm tra danh sách tiến trình đang chạy của IDE và PID ở bước 4. Không dùng lệnh dừng toàn bộ java.exe. Thử dừng A khi đang tải để xem B tiếp tục, sau đó dừng B để quan sát WAITING sau các lần thử lại.

## 13. Khởi động lại

Chọn lại đúng profile, kiểm tra cổng đã trống rồi Run. Khởi động lại B để R có nguồn. Để thử checkpoint, tạm dừng tải trước khi xong, dừng R rồi chạy lại Run Receiver R với cùng data-netbeans-R. F5 trong trình duyệt, chờ kiểm tra các khối đã lưu rồi bấm **Tiếp tục** nếu PAUSED.

## 14. Lỗi Address already in use

Kiểm tra cả TCP và UDP như bước 4. Xem PID bằng Get-Process -Id kèm số PID thực tế. Nếu node đúng đã chạy, mở URL hiện có. Nếu là bộ khác, dừng bằng công cụ sở hữu sau khi kiểm tra. Không chạy hai JVM trên cùng thư mục dữ liệu kể cả khi đổi cổng.

## 15. Lỗi Maven hoặc JDK

- release version 21 not supported hoặc UnsupportedClassVersionError → kiểm tra Java Platform và Java thực tế trong Output, dùng JDK 21/22.
- Không tìm thấy mvn → dùng Maven Bundled trong Tools → Options → Java → Maven. Không cần thêm PATH.
- Thiếu plugin → kiểm tra Internet, tắt chế độ Maven Offline nếu cần tải lần đầu, build lại khi không có node đang dùng target.
- Missing --source-a → đã chạy Benchmark. Quay lại Run Project với Main.
- Nếu báo lỗi khóa tệp trong target, kiểm tra phiên đang dùng JAR. Không xóa dữ liệu demo.

## 16. Chuyển giữa VS Code và NetBeans

Lưu mã trong VS Code, kiểm tra thay đổi trong NetBeans rồi chạy lại phiên cần cập nhật. VS Code 8080 dùng chung data với Run Default, chỉ chạy một phiên. Cấu hình VS Code 8084 dùng data-vscode. Không build đồng thời trong hai IDE. Cấu hình VS Code hiện giữ bind mặc định của ứng dụng, khác với cấu hình Maven giới hạn trên laptop.

## 17. Sau khi khởi động laptop

Mở project, kiểm tra cổng, kiểm tra hai tệp mẫu. Không chạy lại script chuẩn bị nếu đã có dữ liệu. Chọn một phương án dưới đây, mở A rồi B rồi R. Sau buổi tập, dừng R trước rồi đến B và A nếu muốn kết thúc cả bộ.

## 18. Minh họa code trước giảng viên

1. [Main](../src/main/java/vn/doan/laptrinhmang/Main.java) nhận port, bind và data. Cùng mã nguồn, ba JVM và ba kho dữ liệu.
2. [PeerDiscovery](../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java) dùng UDP tìm node. Chỉ vào thao tác Tìm node.
3. [LanNode](../src/main/java/vn/doan/laptrinhmang/LanNode.java) công bố tệp, trả manifest và chunk qua HTTP. [Wire](../src/main/java/vn/doan/laptrinhmang/Wire.java) gọi nguồn qua HTTP trên TCP.
4. [ChunkPlanner](../src/main/java/vn/doan/laptrinhmang/ChunkPlanner.java) chọn nguồn. [DownloadJob](../src/main/java/vn/doan/laptrinhmang/DownloadJob.java) tải song song, kiểm hash và phục hồi. Đối chiếu số khối với giao diện R.
5. Nêu rõ đây là loopback trên một máy. Không suy ra tốc độ LAN nhiều máy từ phép thử này.

## Ba phương án báo cáo

| Phương án | Ưu điểm | Hạn chế và mức kiểm chứng |
|---|---|---|
| A · NetBeans chạy cả ba | Dễ chỉ profile và source cùng lúc | Dùng bước 7. Đã thử Maven CLI song song. Cần tập trước để xác nhận IDE giữ ba phiên và cho dừng riêng. |
| B · NetBeans chạy R | Một phiên Output dễ theo dõi, điều khiển A/B độc lập | Cần hai terminal và JAR vừa build. Dùng cùng bộ data-netbeans-* với A nên phải dừng các phiên của phương án A trước. Chưa thử trực tiếp giao diện IDE. |
| C · PowerShell quản lý ba node | Đã có bộ demo riêng, thao tác nhất quán, ưu tiên khi cần ổn định | NetBeans dùng để trình bày code. Bộ này dùng demo-data/product-live, cùng cổng với A/B nên không chạy chồng. |

### Phương án B

Mở hai cửa sổ PowerShell tại thư mục project. Mỗi cửa sổ chạy đúng một dòng, sau đó chọn Run Receiver R trong NetBeans. Dùng Ctrl+C ở đúng cửa sổ nguồn để dừng, chạy lại dòng đó để khôi phục.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Port 8081 -Bind 127.0.0.1 -Data data-netbeans-A
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Port 8082 -Bind 127.0.0.1 -Data data-netbeans-B
~~~

### Phương án C

Nếu Status đã báo đủ ba node Running, mở ngay ba tab. Nếu cổng trống và JAR đã có, chạy lệnh sau.

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\demo-control.ps1 -Action Start
~~~

Thay Start bằng Status, StopA, StartA, StopB, StartB, RestartR hoặc Stop tùy thao tác. Các lệnh này chỉ quản lý bộ demo-control. Xem [hướng dẫn demo từng bước](HUONG_DAN_DEMO_TUNG_BUOC.md).

**Kiểm tra trực tiếp trong IDE trước buổi báo cáo** — xác nhận đủ bốn tên profile, mỗi lần Run ra đúng Data, ba URL còn hoạt động đồng thời và có thể dừng riêng A mà B/R vẫn phục vụ. Thử Debug Project trên một cổng trống. Những thao tác IDE này chưa được kiểm chứng bằng ảnh.
