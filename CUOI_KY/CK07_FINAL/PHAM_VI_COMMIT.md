# Phạm vi công khai CK07

Chỉ source, cấu hình build, harness và tổng hợp kỹ thuật cần thiết cho CK07.1–CK07.3 được đưa vào mốc này. Không đưa raw evidence, Office, XLSX, ZIP hoặc runtime lên Git. Không stage các xóa/sửa tài liệu giữa kỳ và thay đổi CK06 không liên quan.

## Danh sách tệp

- `scripts/build_tools.py`
- `scripts/java_tools.py`
- `scripts/requirements-ck07.txt`
- `src/main/resources/web/assets/pages/network.js`
- `src/test/java/vn/doan/laptrinhmang/StorageFaultInjectionTest.java`
- `scripts/ck071_selection_unit.cjs`
- `scripts/ck071_session_selection.py`
- `scripts/ck071_final_helpers.py`
- `scripts/ck071_final_faults.py`
- `scripts/ck071_final_restart.py`
- `scripts/ck071_final_storage.py`
- `scripts/ck071_stability.py`
- `scripts/ck071_final_mp3.py`
- `scripts/ck071_final_browser.py`
- `scripts/ck071_final_build.py`
- `scripts/ck071_ui.py`
- `scripts/ck072_benchmark.py`
- `scripts/ck072_load.py`
- `scripts/ck072_security.py`
- `scripts/ck072_helpers.py`
- `scripts/ck072_ui_cost.py`
- `scripts/ck072_regression.py`
- `scripts/ck072_analyze.py`
- `pom.xml`
- `src/main/java/vn/doan/laptrinhmang/TransferApi.java`
- `src/test/java/vn/doan/laptrinhmang/PortablePathTest.java`
- `tools/portable-final/HUONG_DAN_NHANH.html`
- `tools/portable-final/Launcher.java`
- `tools/portable-final/README.txt`
- `tools/portable-final/RUN.ps1`
- `scripts/ck073_build.py`
- `scripts/ck073_package.py`
- `scripts/ck073_acceptance.py`
- `scripts/ck073_runtime_checks.py`
- `.gitignore`
- `README.md`
- `PROJECT_STATUS.md`
- `CUOI_KY/CK07_FINAL/CK07_4_CHECKLIST.md`
- `CUOI_KY/CK07_FINAL/KIEM_THU.md`
- `CUOI_KY/CK07_FINAL/KIEN_TRUC_CK07.md`
- `CUOI_KY/CK07_FINAL/PHUONG_PHAP_BENCHMARK.md`
- `CUOI_KY/CK07_FINAL/TAI_TAO.md`
- `CUOI_KY/CK07_FINAL/TRIEN_KHAI.md`
- `CUOI_KY/CK07_FINAL/PHAM_VI_COMMIT.md`
- `CUOI_KY/CK07_FINAL/BAO_CAO_FINAL.md`
- `docs/progress/PROMPT_CK07_FINAL_GITHUB.md`

## Các nhóm giữ cục bộ

- Word, PDF, PowerPoint, Excel, ghi âm và dữ liệu cá nhân/giảng viên.
- FINAL_V4, hồ sơ giữa kỳ, Portable/ZIP hiện có, runtime, JDK/Maven cache, backup.
- Các báo cáo CK07.1–CK07.3 đầy đủ có đường dẫn máy, Excel, ảnh và raw receipts/logs, benchmark raw, database/chunk/checkpoint/identity.
- Script chẩn đoán một lần hoặc sinh tài liệu riêng, workbook tooling đặc thù chưa cần cho build Java/Portable.
- Các sửa/xóa tài liệu cũ và thay đổi ngoài phạm vi đã tồn tại trước nhiệm vụ.

Nhóm dữ liệu bị ignore vẫn tồn tại tại máy; thao tác Git không xóa chúng. Tập tin staged được rà nội dung/kích thước và quét mẫu bí mật trước commit. Code kiểm thử tham chiếu tên token/password và tạo khóa test trong sandbox; không có giá trị bí mật thực trong source công khai.
