# CK05 — API hiệu năng, lịch sử và tương thích

> Bản kỹ thuật công khai: các liên kết evidence/ trong tài liệu này là minh chứng riêng tại máy, không phân phối qua Git. Source/script tái tạo nằm trong repository; xem [hướng dẫn khôi phục](../CK05_1/KHOI_PHUC_TU_SOURCE.md).

Ngày 18/12/2026. Các API quản trị giữ token, Origin và giới hạn local hiện có.

## GET /api/performance
Phản hồi có algorithm, jobs, sourceCap=2, sources (snapshot toàn node), sourceSnapshotAt và scope. sources được lấy dưới khóa SourcePool dùng cấp/trả lease; activeTasks của từng nguồn có cùng thời điểm logic. Không cộng active từng job chụp nối tiếp để khẳng định cap toàn node. Mỗi job giữ dữ liệu trạng thái hiện có cùng:
- performance.networkBytes/retryBytes: body mạng tích lũy đã lưu metadata; processNetworkBytes/processGoodBytes: riêng tiến trình.
- throughput/goodput: byte/giây cửa sổ5s, không gồm recovery đĩa.
- peakBytesPerSecond: cửa sổ1s hoặc null khi chưa đủ mẫu.
- algorithms: các chế độ thực sự đã dùng trong phiên.
- sources: peer, assigned, successfulRequests, failedRequests, timeouts, invalidChunks, validChunks, validBytes, networkBytes, activeTasks, ewmaBytesPerSecond, responseMs, chunkDurationMs, errorRate, lastResponseAt, cooldownUntil; adaptiveScore/state lấy từ pool chung.
- decisions: tối đa128 phần tử {time,kind,source,fileId,chunk,reason}.

Phân biệt score trong SourceMetrics riêng với adaptiveScore của bộ lập lịch chung. UI dùng adaptiveScore. Tên thiết bị chỉ dùng tên đã quan sát từ directory, không coi là danh tính mật mã. Không có tên thì ghi chưa có tên quan sát.
UI ETA ước tính từ byte còn lại và goodput cửa sổ, chỉ các phiên đang chạy, không dự đoán thời gian chờ cấp quyền/nguồn hoặc hàng đợi chưa chạy.

## GET /api/history/detail?id=...
Giữ endpoint cũ, bổ sung session và performance. session gồm tên, trạng thái, đích, thông báo, dung lượng, timestamp, activeMillis, received, completedChunks, recoveredChunks, retryRequests, failoverAttempts và sha256Valid.
sources và events cũ vẫn tồn tại. performance là object JSON hợp lệ từ snapshot, không phải chuỗi JSON hiển thị thô.
Hộp thoại có metadata/bảng nguồn/dòng thời gian; Xem JSON kỹ thuật nằm trong details riêng.
Lịch sử cũ thiếu trường không được dựng peak hoặc thuật toán đã dùng.

## Trạng thái đầu ra
job.pipeline gồm chunkPercent, outputVerified và phase RECEIVING/VERIFYING/SAVING. chunkPercent100 chưa đồng nghĩa outputVerified=true. Queue FAILED là ánh xạ từ lỗi job hiện hành, không ghi lại dữ liệu thành công.
SHA-256 chỉ ghi hợp lệ khi backend thực sự xác minh đầu ra.

## Lưu trữ
SQLite user_version3→4 thêm transfer_metrics(id,json), FK tới transfers, CHECK(json_valid(json)). Snapshot metrics cùng transaction metadata hiện có. Migration không xóa các phiên cũ; version tương lai bị từ chối an toàn.
statistics.properties thêm perf.* tùy chọn; checkpoint cũ không có vẫn hợp lệ. Mọi chunk được xác minh lại trên đĩa khi recovery, metadata không thay SHA-256/journal.
Giữ journal và thống kê nguồn có chứng cứ; trace chỉ là dữ liệu hỗ trợ hữu hạn, không tự gán nguồn hoặc byte khi thiếu bằng chứng.
