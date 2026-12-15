# Mở cùng project trong NetBeans và VS Code

Project dùng cấu trúc **Java Maven**, JDK 21 trở lên. Hai IDE cùng mở thư mục `D:\DoAnLapTrinhMang`, dùng chung `pom.xml`, `src/main/java`, `src/main/resources` và lớp chính `vn.doan.laptrinhmang.Main`. Không cần copy hoặc tạo project mới khi đổi IDE.

Bổ sung mạng ngày 13/12/2026 chỉ thêm lớp Java/tính năng UI và kiểm thử; không đổi cách mở/chạy. Node dùng UDP cùng số cổng HTTP cho discovery. Muốn chạy hai IDE đồng thời phải dùng cổng và thư mục dữ liệu khác nhau như trước.

## Những gì được giữ và bổ sung

Trước khi triển khai đề tài, thư mục có `pom.xml`, `src/`, `target/`; không có `nbproject/` hoặc `build.xml`. Không có cấu hình NetBeans nào đã bị xóa. `Main.java` mẫu in thông báo được thay nội dung để chạy ứng dụng. Các chức năng truyền tệp, tài liệu và slide vẫn giữ nguyên.

Lần chỉnh tương thích này bổ sung `exec-maven-plugin` trong POM và `nbactions.xml` cho Run/Debug. Không chuyển sang Ant, không đổi package, tên project hoặc đường dẫn mã nguồn. Không ghi đường dẫn cài đặt JDK riêng của máy vào POM. NetBeans nhận action Maven qua [nbactions.xml đặt cạnh POM](https://bits.netbeans.org/21/javadoc/org-netbeans-modules-maven/architecture-summary.html).

## NetBeans

1. **File → Open Project**, chọn `D:\DoAnLapTrinhMang` và Open Project. Chọn thư mục chứa `pom.xml`, không chọn `src` hoặc `target`.
2. Nếu có nhiều project mở, chọn project này rồi **Run → Set Main Project**.
3. Trong **Project Properties → Build → Compile → Java Platform**, chọn **JDK 21** hoặc mới hơn nếu IDE hỏi. Máy hiện tại có JDK 21/22; NetBeans 22 được cấu hình dùng JDK 22. Đã kiểm tra build Maven bằng JDK 21. Không cần đổi cấu hình toàn hệ thống.
4. **F6 / Run Project**: Maven biên dịch, chép resources và chạy `vn.doan.laptrinhmang.Main` bằng JVM riêng. **Debug Project** dùng action debug trong `nbactions.xml`.
5. Mở `http://localhost:8080`. Tắt bằng nút Stop của cửa sổ Output khi xong.

Lần đầu Maven có thể tải plugin và phụ thuộc build. Chờ IDE giải quyết các mục Dependencies/Plugins trước khi chạy. Nếu NetBeans đang giữ cấu hình action cũ trong bộ nhớ, đóng project rồi mở lại từ cùng thư mục. Không cần xóa mã nguồn hoặc thư mục dữ liệu.

## VS Code

1. **File → Open Folder**, chọn đúng `D:\DoAnLapTrinhMang`.
2. Cài **Extension Pack for Java** nếu chưa có, chờ Java/Maven nhận project.
3. Nhấn **F5**, chọn **LAN Transfer :8080**, hoặc mở `Main.java` và nhấn Run trên hàm `main`.
4. Mở `http://localhost:8080`. Dừng bằng nút Stop của VS Code.

Nếu VS Code hỏi JDK cho project, dùng **Java: Configure Java Runtime** và chọn JDK 21 trở lên. Cấu hình biên dịch Java 21 nằm trong POM dùng chung.

## Cùng một dữ liệu và cổng

Hai cách chạy đều đặt thư mục làm việc tại thư mục project, dùng `--port 8080 --data data`. Vì vậy khi đổi IDE, dữ liệu vẫn ở `D:\DoAnLapTrinhMang\data`.

**Dừng phiên đang chạy ở IDE này trước khi Run ở IDE kia.** Nếu cả hai cùng dùng cổng 8080, phiên thứ hai sẽ báo cổng đang được sử dụng. Muốn nhiều node đồng thời phải chọn cổng và thư mục `--data` riêng, theo README. Trước khi Clean/Build lại JAR, dừng cả phiên chạy bằng `java -jar` vì Windows có thể khóa file đó.

## Chạy Maven từ Terminal (tùy chọn)

Nếu `mvn` có trong PATH:

```powershell
mvn process-classes exec:exec
```

Không cần cài Maven riêng để dùng NetBeans: IDE hiện có Maven đi kèm. Script `build.ps1` và `run.ps1` vẫn là cách chạy bổ sung. Kiểm thử tích hợp 262 assertion chạy bằng `build.ps1 -Test` hoặc `mvn test`. POM đã gắn năm chương trình main kiểm thử vào phase test bằng exec-maven-plugin; kết quả xem trong log từng execution, không lấy số 0 JUnit test từ Surefire. Run/Debug vẫn dùng lớp Main như trước.


## Phân biệt chạy ứng dụng và chạy benchmark

Kiểm tra ngày 15/12/2026: ảnh lỗi `Missing --source-a` là khi chạy lớp Benchmark mà chưa truyền tham số. Benchmark là công cụ đo A/B/A+B, cần địa chỉ hai nguồn và SHA-256 tệp. Để mở giao diện ứng dụng, dùng lớp Main.

- NetBeans: chọn project DoAnLapTrinhMang và nhấn F6 (Run Project); có thể mở Main.java và Run File. Chạy riêng Benchmark.java cần tham số đầy đủ, nên ưu tiên benchmark-lan.ps1 theo hướng dẫn đo LAN.
- VS Code: F5, chọn LAN Transfer :8080. Nếu đang chạy node 8080 bên NetBeans, chọn LAN Transfer :8084 (song song NetBeans), rồi mở http://localhost:8084.
- Cấu hình 8084 lưu dữ liệu ở data-vscode, riêng với data của cấu hình 8080. Danh sách nguồn/tệp/phiên có thể khác vì đây là hai node độc lập.
- Khi thấy `LAN Transfer | http://localhost:8080` và `Control panel...`, server đang hoạt động và cửa sổ Output giữ mở để phục vụ. Mở trình duyệt theo địa chỉ đó. Maven chỉ kết thúc sau khi tiến trình server dừng.
- Lỗi `Address already in use` khi mở thêm node thường do dùng lại cổng của node đang chạy; chọn cấu hình cổng riêng hoặc dừng phiên cũ từ IDE.
