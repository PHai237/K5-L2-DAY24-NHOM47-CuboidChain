# Trạng thái hồ sơ · NHOM47

Cập nhật ngày 12/12/2026, giờ Việt Nam. Bộ v1 khóa tại `62c570c7249fab66fa0ab0bbffc967d9231a13d6`; xem [manifest](review_records/v1_lock_manifest.json).

- Đủ vòng 1: 16 snapshot r0/r1, audit 21 dòng giữ nguyên.
- Đủ vòng 2: **12/12 snapshot**, K2 L1/L2/L3/L4 = **92/71/92/75**, tổng **330 hộp/24 frame**. Không còn thiếu file L3/L4.
- QC5 bản mới: DUONG kiểm toàn bộ **320 hộp trong 50 m**, quét 24 frame; Lead HAI xác nhận **0 lỗi và 0 frame phát hiện E5**, chốt nghiệm thu. Không nhớ thời điểm kiểm; không điền giờ hồi tố. Kết quả cũ 318 hộp giữ làm lịch sử.
- Báo cáo v1 có số cost chính thức và số lỗi được báo qua kiểm r2. Ba mục tiêu cá nhân trước vòng 2 chưa cung cấp, không tự đặt. Không tự chấm đủ điểm rubric từ checkpoint.
- Checks.py sáu luật, script report, guideline v1, CR, Decision và PDF năm slide đã có. Audit r2 không có lỗi thì chỉ giữ header đúng schema.
- Checkpoint `round-1`, `qc`, `submit`: PASS cấu trúc trên bộ đủ CSV; chạy lại với `PYTHONUTF8=1` khi chốt commit báo cáo. Đây không thay thế Gold hoặc nghiệm thu độc lập của Coach.
- Gold vẫn PENDING vì chưa có số Coach; không truy tìm Gold ẩn hoặc dùng nhãn Day13/14 làm Gold.
- Exit ticket từng người và việc nộp URL fork lên LMS do người nộp xác nhận; chưa tuyên bố đã nộp LMS trong phiên này. Merge PR mới vẫn cần Lead duyệt.
