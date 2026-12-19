# CK05.1 — Kiểm tra và lưu mốc CK03.2–CK05

Ngày18/12/2026. Project duy nhất D:/DoAnLapTrinhMang; branch feature/final-project. Không phát triển CK06 hoặc thay logic Java/HTML.

## Hiện trạng và phạm vi
Trước thao tác: HEAD9da8f346c9fb5a9a0a904fd379c54c824fcad8d7. main/tag midterm-group6-v1 cùng f601af770b0eb4b214b64efda3448f784053cc38; một worktree. Đã rà soát tracked/untracked/ignored và Git diff. Không reset, không khôi phục đè hoặc stage các thay đổi tài liệu giữa kỳ, Office bị xóa từ trước, báo cáo dọn đĩa, prototype, FINAL_V2–V4 và dữ liệu cục bộ khác.

Mốc tích hợp gồm AutoIdentity/LocalAdminGateway, J-PAKE/guard/trust journal, queue/history SQLite, Adaptive/metrics/source pool, web UI, tests, launcher, script và tài liệu CK03.2–CK05. Xem [danh sách tệp](DANH_SACH_TEP.md). Thay đổi phụ thuộc lẫn nhau nên dùng một commit tích hợp.

## Khả năng khôi phục
Đủ source Java/resourceWeb, pom/build.ps1, nbactions.xml và .vscode đã tracked; hai dependency công khai pinned. Đã loại bỏ đường dẫn JDK cố định trong benchmark/core Python; thêm java_tools.py. Script cũ không còn bắt buộc JSON private đã bị dọn, thay bằng probe/env rõ ràng.
Thêm Prepare-TestProbe.ps1 để tái tạo launcher có hash đúng từ source và dùng junction tới JDK, không cần ZIP/runtimes private. requirements-dev tách khỏi dependency chạy ứng dụng. [Các bước khôi phục](KHOI_PHUC_TU_SOURCE.md).

## Kiểm chứng mới
- Clean chọn lọc đầu ra biên dịch, Maven3.9.6/JDK22.0.2 compiler release21: **583 assertions PASS, BUILD SUCCESS**. Không xóa cả target vì có dữ liệu/log cũ không thuộc giai đoạn.
- **15/15 smoke PASS** trên ba JVM riêng: J-PAKE, mTLS và kiểm chứng chứng thư, chặn client không chứng thư, SQLite4/integrity, queue/history, Adaptive, checkpoint/restart, identity bền, hash A/B/R và accounting đủ8/8. Revoke khiến request dữ liệu mới trả403.
- Bộ smoke dùng8MiB riêng, không dùng tệp demo chính thức. Trước restart giữ số khối thực trong JSON cục bộ; không ép số lượng nguồn bằng nhau.
- CLI thực tế; không nghiệm thu NetBeans F6 GUI hoặc LAN nhiều máy vật lý. Không chạy lại ma trận150 do lần này không sửa source Java/HTML.
- Không có tính năng CK06 mới. Không tạo worktree/project, full backup, ZIP hoặc Portable phát hành mới; JDK được tái sử dụng, không copy runtime.

## Đối chiếu artifact — không gộp phiên bản
[JSON đối chiếu](DOI_CHIEU_ARTIFACT.json).
- JAR benchmark CK05: e14e8c70822c8a3880bf2e306e02f074da24e44a3b8655b961afba29f87cbad5.
- JAR clean build CK05.1: 4b0954545726c94f3f60151c5694adb2952585ccda23ddf13a4379a932233a58.
- Fingerprint64 class cũ: 530f98a00fccd54e6c3167c85ae5b810d5d4815f66c8583ed8cc7babeed39442.
- Fingerprint class mới: 62637029786558e353e22e7ecba02035759aeab8a58cfc402ae02aeacd523786.
- HTML trùng byte: 211f6f5176c430f269fdfd0e3d8d412cebc8bd3bcf4cc795f5eb0cae383f6ab8.

Danh sách64 class giống nhau nhưng bytecode fingerprint khác. Chưa đủ bằng chứng để quy nguyên nhân khác biệt class cho compiler/debug hoặc yếu tố cụ thể; JAR benchmark cũ không được sao lưu thêm trong giai đoạn này. Không ghi là chỉ đổi timestamp ZIP. Đã kiểm tra khả năng biên dịch bằng JDK21 và Maven/JDK22, không thay source Java. Không khẳng định JAR mới đạt lại cùng số đo hiệu năng; số150 lượt gắn đúng hash cũ. 583 assertions và15 smoke là bằng chứng chức năng mới trên clean build.

## Bảo mật và dữ liệu công khai
Không stage bí mật, khóa/chứng thư, DB chạy thật, payload, capture, log thô, runtime, .build/target, Office/PDF/ZIP, ghi âm, Excel gốc hoặc backup. Chỉ đưa số đo tổng hợp nhân tạo, hash artifact và ảnh UI loopback đã kiểm tra vào tài liệu GitHub. Raw evidence giữ ignored.
Source test có giá trị giả phục vụ kiểm thử âm, không phải mật khẩu/mã xác nhận đang sử dụng; không đóng kèm keystore. Kiểm tra toàn bộ diff staged trước commit, chỉ add danh sách cụ thể.

## Hạn chế và bước tiếp
[Giới hạn CK05](../CK05/HUONG_DAN_DEMO_VA_GIOI_HAN.md) vẫn áp dụng: heuristic không luôn tốt nhất, fairness không thu hồi request đang chạy, trace hữu hạn, bitmap legacy, cần nghiệm thu GUI/F6/LAN vật lý. CK06 có thể bắt đầu từ snapshot/metrics hiện tại sau khi chốt mốc; chưa triển khai ở đây.
Kết quả push/hash remote được xác minh sau thao tác Git và trả trong chat/receipt cục bộ; tài liệu này ghi các kiểm chứng đã hoàn tất trước commit, không dự báo push thành công.

## Dọn dữ liệu tạm và kiểm tra script
Đã dọn 0.35GiB fixture/probe tạm chỉ của CK05.1; gỡ junction runtime trước, không theo sang JDK; JDK gốc vẫn tồn tại. D còn 11.31GiB tại lần kiểm tra này. Không xóa dữ liệu cũ không thuộc giai đoạn. Script Prepare-TestProbe từ chối3/3 trường hợp: output đã tồn tại, ngoài project/target và đi qua junction. Python helper/công cụ đã kiểm cú pháp; dependency phát triển khóa đúng phiên bản đang dùng, CPython3.13 (cần3.12+), không chứa thư viện riêng trong .build.

## Kiểm tra index trước lưu mốc
Đã so toàn bộ nội dung88 tệp staged với working tree;67 tệp source/resource/cấu hình cần thiết hiện diện trong index và khớp sau chuẩn hóa CRLF/LF của Git (binary khớp byte). 13 tham chiếu README hợp lệ ngay trong tree staged. Kiểm17 loại đường dẫn riêng bằng git check-ignore --no-index đều được chặn. Quét toàn staged không phát hiện mẫu private key/token/credential URL, không stage tệp ngoài allowlist; kiểm tra cú pháp Python và git diff --cached --check đạt. Không thêm Office/ZIP/DB/runtime/capture/log/backup. Một số file Office cũ đã có trong lịch sử từ trước vẫn giữ nguyên lịch sử; không stage các xóa cục bộ đó.

Remote main giữ f601af770b0eb4b214b64efda3448f784053cc38; tag midterm-group6-v1 chỉ hiện diện local ở thời điểm kiểm tra. Không tự tạo/push tag trên origin.
