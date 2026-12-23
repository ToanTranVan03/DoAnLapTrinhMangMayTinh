# CK11 Portable bootstrap

- Source `main` 7f3c4b8: clone build và tải 8 MiB qua mTLS đạt.
- Temurin 21.0.13.1 x64 có SHA-256 e15ee1e54a5a3b38027a09cedfa87bc3348d7dd3ce50866dd3d9671d7fffc6c1.
- EXE jpackage chạy trực tiếp dưới Unicode lỗi java.dll; runtime qua junction đúng đích thì thành công. Bootstrap mới gọi RUN.ps1 hiện có để tạo junction.
- ZIP thử: 3 node, mTLS, đa nguồn 8 MiB, failover, WAITING, recovery 10/16 và SHA-256 PASS.
- GUI native, LAN vật lý, bản ZIP phát hành cuối chưa được nghiệm thu.

## ZIP cuối
CRC PASS; SHA-256 68386355ffe19bcba8884b56687b75f81ba65e5664cee198c9ac40c8304d9c36. Kiểm tra trực tiếp từ ZIP giải nén: EXE khởi động runtime qua Unicode, ba JVM và mTLS; 8 MiB A/B 4/4; 16 MiB failover, WAITING, restart, Recovery 10/16, hoàn tất 16/16 và hash khớp. Kiểm thử một laptop loopback, GUI native BLOCKED, LAN vật lý NOT RUN. ZIP do đó CONDITIONALLY READY.
