# 10 · Kiểm tra môi trường Windows

15/12/2026 · [Trạng thái chung](../../PROJECT_STATUS.md)

## 1. Mục tiêu

Xác định khả năng phát triển và trình bày trên cùng một laptop.

## 2. Công việc đã thực hiện

Đọc Registry, PATH, thư mục cài đặt, cấu hình Maven, hai IDE và tiến trình đang nghe TCP/UDP. Kiểm tra HTTP ở từng cổng.

## 3. Tệp tạo hoặc sửa

Chỉ kiểm tra. Không sửa tệp dự án ở giai đoạn này.

## 4. Kết quả kiểm thử

Java và javac mặc định 22.0.2. Maven 3.9.6 đi kèm NetBeans 22 chạy với JDK 22. Không build lại ở bước này.

## 5. Số liệu

Windows 10 Pro 22H2 x64 build 19045.6466, JDK 21.0.9 và 22.0.2, VS Code 1.150.0, Extension Pack for Java 0.31.2, Git 2.53.0.windows.1.

## 6. Minh chứng kỹ thuật

Khi kiểm tra, cả 8080–8084 trả HTTP 200. 8080 dùng JDK 22, 8081–8084 dùng JDK 21. Hai nguồn công bố cùng ID mẫu 128 MiB. Đây là ảnh chụp trạng thái tại thời điểm kiểm tra, không phải cam kết các cổng đang mở hiện nay.

## 7. Vấn đề phát hiện

JAVA_HOME chưa đặt, mvn không có trên PATH. Không thấy Wireshark, TShark hoặc dịch vụ npcap. Chạy trùng cổng gây BindException.

## 8. Khắc phục

Xác minh Maven tích hợp hoạt động. Không cần sửa PATH hoặc JAVA_HOME. Chưa cài phần mềm ở bước này.

## 9. Hạn chế

Chưa có công cụ thu gói. Chưa thử nhiều máy vật lý.

## 10. Kiểm tra thủ công

Đối chiếu cổng trước khi bấm Run, xem JDK trong Output. Dùng cấu hình VS Code 8084 nếu NetBeans đang giữ 8080.

## 11. Bước tiếp theo tại thời điểm đó

Cài công cụ phân tích và kiểm tra giao diện loopback.

## 12. Tài liệu và mã nguồn

[POM hiện tại](../../pom.xml) · [VS Code](../../.vscode/launch.json) · [Main](../../src/main/java/vn/doan/laptrinhmang/Main.java) · [Hướng dẫn mở project](../MO_BANG_NETBEANS_VSCODE.md)
