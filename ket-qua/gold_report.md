# Gold report · NHOM47

PENDING — chỉ điền số Coach công bố sau khi mở Gold. Không nhận, truy tìm hoặc lưu Gold thô vào fork. QC5 và Gold dùng chính bộ v1 K2 đã khóa; hash theo `review_records/v1_lock_manifest.json`, commit khóa `62c570c7249fab66fa0ab0bbffc967d9231a13d6`. Số Gold vẫn PENDING, không suy từ QC5.

| Lớp | Số Gold (trọng số) | TP | FP | FN | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Car | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Truck | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Bus | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Cyclist | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Pedestrian | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |

F1 trung bình theo số hộp Gold mỗi lớp / tử-mẫu: PENDING. Ghép đúng lớp, BEV-IoU ≥0,50; [0,50;0,70) vẫn tính F1 nhưng ghi E7 hình học. Cách xử lý lớp không có Gold: PENDING Coach xác nhận, không tự chọn.

Số ca ngược đầu >90°: PENDING. Sai đáy trung bình / số cặp: PENDING. Sai kích thước tương đối lớn nhất từng cặp, trung bình / số cặp: PENDING. Bắt thật, gây thêm, bỏ lọt ở T→K1 và K1→K2 theo Coach: PENDING. Không có cặp đúng lớp thì hai mục hình học 0 theo rubric; chưa đo thì PENDING.

Thời điểm / nguồn bảng Coach chiếu: PENDING. Ba nhận xét có số: (1) lỗi còn sau v1 PENDING; (2) thao tác kiểm gây thêm và cách phòng PENDING; (3) một ca giữ nguyên pre-label nhưng Gold cho thấy sai PENDING.
