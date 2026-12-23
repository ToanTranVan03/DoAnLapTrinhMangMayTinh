# CK11 Portable bootstrap

- Source `main` 7f3c4b8: clone build và tải 8 MiB qua mTLS đạt.
- Temurin 21.0.13.1 x64 có SHA-256 e15ee1e54a5a3b38027a09cedfa87bc3348d7dd3ce50866dd3d9671d7fffc6c1.
- EXE jpackage chạy trực tiếp dưới Unicode lỗi java.dll; runtime qua junction đúng đích thì thành công. Bootstrap mới gọi RUN.ps1 hiện có để tạo junction.
- ZIP thử: 3 node, mTLS, đa nguồn 8 MiB, failover, WAITING, recovery 10/16 và SHA-256 PASS.
- GUI native, LAN vật lý, bản ZIP phát hành cuối chưa được nghiệm thu.
