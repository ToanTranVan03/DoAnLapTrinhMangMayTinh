# 12 · Cấu hình NetBeans và chuẩn bị demo

15/12/2026 · [Trạng thái chung](../../PROJECT_STATUS.md)

## 1. Mục tiêu

Dùng chung một project Maven cho NetBeans và VS Code, tách dữ liệu của từng JVM.

## 2. Công việc đã thực hiện

Thêm profile Run Default, Run Source A, Run Source B và Run Receiver R với cổng 8080–8083. Bind mặc định Maven là 127.0.0.1. Thư mục lần lượt là data, data-netbeans-A, data-netbeans-B và data-netbeans-R.

## 3. Tệp tạo hoặc sửa

[pom.xml](../../pom.xml), [nbactions.xml](../../nbactions.xml), [script tạo mẫu](../../prepare-netbeans-demo.ps1), [hướng dẫn](../HUONG_DAN_NETBEANS_CHI_TIET.md). Dữ liệu phát sinh được Git bỏ qua.

## 4. Kết quả kiểm thử

Clean package cách ly bằng Maven 3.9.6 thành công. 342 assertion trong 7 bộ. Cấu hình cuối kiểm tra lại trên 18680–18683, bốn HTTP 200, mẫu 4 MiB khớp hash, hai nguồn mỗi bên 2 khối.

## 5. Số liệu

Lượt trước khi hoàn thiện tham số XML dùng 8080 và 18581–18583. Mẫu 128 MiB, 1024 KiB/s, round-robin, A/B mỗi bên 64 khối. Không dùng cổng đang bận của demo cũ.

## 6. Minh chứng kỹ thuật

SHA-256 chung của mẫu 128 MiB và đầu ra đã kiểm tra. Tạo lại bằng script sẽ sinh nội dung khác.

~~~text
ce2c108f9fd7162b95cc6ba1f8c18ad74fab5273d9d7d1b7dde00bb309a4e998
~~~

## 7. Vấn đề phát hiện

Tham số Run và Debug cũ cố định cổng 8080. Bộ demo PowerShell đã chiếm 8081–8083.

## 8. Khắc phục

Đưa lan.port, lan.bind và lan.data vào tham số Run/Debug. Thử với cổng tạm và kho riêng. Script từ chối ghi đè.

## 9. Hạn chế

Kết quả đến từ Maven CLI. Công cụ điều khiển cửa sổ không kết nối được, chưa có ảnh xác nhận IDE.

## 10. Kiểm tra thủ công

Mở project trong NetBeans 22, kiểm tra đủ profile, F6, Debug, ba cửa sổ Output, dừng riêng A và xác nhận B/R vẫn hoạt động. Chỉ dùng một bộ node tại một thời điểm.

## 11. Bước tiếp theo tại thời điểm đó

Thu gói bằng Npcap khi truyền và khi mất nguồn.

## 12. Tài liệu và mã nguồn

[Main](../../src/main/java/vn/doan/laptrinhmang/Main.java) · [LanNode](../../src/main/java/vn/doan/laptrinhmang/LanNode.java) · [Phương án dự phòng](../../demo-control.ps1)
