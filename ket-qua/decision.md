# Decision · NHOM47 · v1

**Lead HAI chốt nghiệm thu QC5 bộ v1: DUONG kiểm toàn bộ, không phát hiện lỗi trong 320 hộp thuộc phạm vi 50 m và không phát hiện E5 trong 24 frame.** Thời điểm kiểm không xác định; không đặt hồi tố ngày/giờ.

Bộ nhãn khóa tại commit `62c570c7249fab66fa0ab0bbffc967d9231a13d6`: `r2_L1_K2.csv` 92 hộp, L2 71, L3 92, L4 75; tổng **330 hộp/24 frame**. [Hash và mốc khóa](review_records/v1_lock_manifest.json), [xác nhận kiểm](review_records/qc5_DUONG_v1.md), [phiếu hộp](qc5.csv), [frame sweep](qc5-frames.csv), [manifest QC5](review_records/qc5_scope_manifest.json).

| Căn cứ | Kết quả |
| --- | --- |
| Snapshot vòng 2 | Đủ 12/12 T/K1/K2; mỗi phần đủ sáu frame; receipt và nguồn xác nhận từng lượt giữ nguyên |
| Phạm vi QC5 | 320/320 hộp trong 50 m; L1/L2/L3/L4 = 92/71/82/75; 10 hộp L3 ngoài phạm vi |
| Lỗi nặng/chính/nhẹ | 0/0/0 theo xác nhận Lead về lượt kiểm của DUONG |
| Vật thiếu E5 | 0/24 frame được báo phát hiện vật thiếu |
| Truck/Bus; >30–50 m | 18 hộp Truck/Bus; 102 hộp >30–50 m |
| Phương pháp | Kiểm toàn bộ lô, không bốc mẫu và không gán seed hồi tố; chưa có danh sách frame khó riêng của Coach |
| Nghiệm thu nhóm | HAI đồng ý nghiệm thu theo kết quả DUONG kiểm; không suy thành điểm Gold |
| Gold | PENDING: chưa có số Coach cung cấp |

Phiếu QC5 cũ 318 hộp trên nguồn r1 K2 giữ nguyên byte trong [lịch sử](review_records/history/qc5_318_r1_before_v1/history_manifest.json). L1 và L4 hiện đã đổi hình học, L2 thêm hai Bus so với v0; chỉ L3 K2 giữ nguyên hash. Không tiếp tục dùng câu cũ rằng toàn bộ r2 K2 trùng r1 K2.

Một số snapshot được xuất sau lượt kiểm; các receipt nêu rõ nguồn xác nhận nhãn không đổi và thiếu capture lịch sử trung gian. Hash giống nhau không chứng minh ba lượt kiểm độc lập; nghiệm thu dựa trên xác nhận thành viên/Lead đã được ghi, không phải kết quả checker tự động.

Checkpoint cấu trúc không thay kiểm mắt, Gold hoặc việc từng người nộp URL fork trên LMS. Chưa có xác nhận nộp LMS trong phiên này.
