# 11 · Cài Wireshark và Npcap

15/12/2026 · [Trạng thái chung](../../PROJECT_STATUS.md)

## 1. Mục tiêu

Chuẩn bị quan sát giao tiếp nội bộ của LAN Transfer.

## 2. Công việc đã thực hiện

Đối chiếu winget 1.30.320 và bản Stable trên trang Wireshark. Cài bản x64 có TShark và Npcap. Không cài USBPcap.

## 3. Tệp tạo hoặc sửa

Ứng dụng hệ thống gồm Wireshark.exe, tshark.exe, dumpcap.exe và driver npcap.sys. Không thay đổi mã nguồn hoặc lưu bộ cài vào Git.

## 4. Kết quả kiểm thử

TShark và Dumpcap đều trả phiên bản 5.0.0. sc.exe query npcap báo RUNNING, Npcap 1.89. A/B/R vẫn trả HTTP 200.

## 5. Số liệu

Dumpcap liệt kê 9 giao diện, TShark thêm etwdump. Cả hai nhận diện NPF_Loopback ở vị trí 9 khi kiểm tra. Đã kiểm cú pháp 12 bộ lọc với đầu vào ngoại tuyến rỗng.

## 6. Minh chứng kỹ thuật

Chữ ký Authenticode hợp lệ của Wireshark Foundation và Nmap Software LLC. SHA-256 bộ cài Wireshark-5.0.0-x64.exe khớp bản công bố.

~~~text
e2fe24d88eb688fcddbd17072921c68b38b8b6f954b8e5c42a9b928f2012d419
~~~

## 7. Vấn đề phát hiện

Winget lúc tra cứu cung cấp 4.6.10, khác bản Stable 5.0.0.

## 8. Khắc phục

Dùng bộ cài EXE từ trang chính thức và kiểm tra chữ ký trước khi mở.

## 9. Hạn chế

Chưa thu gói ở giai đoạn 11. Liệt kê giao diện không chứng minh bắt được gói.

## 10. Kiểm tra thủ công

Chọn Adapter for loopback traffic capture theo tên. Thứ tự có thể thay đổi.

## 11. Bước tiếp theo tại thời điểm đó

Chuẩn bị node độc lập và kiểm tra lưu lượng thật ở giai đoạn 13.

## 12. Tài liệu và mã nguồn

[Hướng dẫn Wireshark](../HUONG_DAN_WIRESHARK.md) · [PeerDiscovery](../../src/main/java/vn/doan/laptrinhmang/PeerDiscovery.java) · [Hash nhà phát hành](https://www.wireshark.org/download/SIGNATURES-5.0.0.txt)
