# 17 · Chạy và phục hồi trong môi trường riêng

15/12/2026 · [Trạng thái chung](../../PROJECT_STATUS.md)

## Mục tiêu và công việc

Đọc profile và action trong pom.xml, nbactions.xml. Dùng Maven 3.9.6 tích hợp NetBeans 22, JDK 22.0.2, build ngoại tuyến trên bản sao tách biệt.

## Kết quả kiểm tra và số liệu

Clean package đạt 342 assertion. Ánh xạ 8080–8083 sang 18680–18683 bằng lan.port. Cả bốn JVM đồng thời HTTP 200, đúng thư mục. Tệp 4 MiB, round-robin 1024 KiB/s, A/B mỗi nguồn 2 khối. SHA-256 hai đầu 6443c3cbcc3bb09cddc96e7e1f34ce869269dce04258149ac2d0c7d1e803344a. Debug R qua JDWP và JDI cục bộ, HTTP 200 và đọc lại COMPLETED.

## Vấn đề, cách xử lý và giới hạn

8081–8084 bận nên giữ nguyên tiến trình cũ. Bộ nghe Debug tạm ban đầu lỗi, bỏ BOM trong chương trình kiểm tra và xác nhận kết nối JDI. Không sửa Java dự án.

## Thao tác thủ công và bước tiếp theo

Thử F6, Debug Project và khởi động lại laptop trực tiếp. CLI không xác nhận hành vi GUI.

## Tệp và minh chứng

[Kịch bản](../DEMO_NETBEANS_V4.md) · [Cấu hình](../../nbactions.xml) · [Maven](../../pom.xml)
