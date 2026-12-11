# Checklist rubric · NHOM47

Tất cả ô chưa đánh dấu là PENDING. Đã gom PR thành viên: đủ r0 và ba snapshot vòng 1 của L1–L4, audit vòng 1 có 21 dòng; checkpoint `round-1` đạt cấu trúc. Vòng 2 và hồ sơ cuối buổi chưa hoàn tất; xem submission_status.md. Tổng rubric 100 điểm.

| Mục | Điểm | Bằng chứng cần đủ |
| --- | ---: | --- |
| Guideline v0→v1 | 10 | v0 ≤1 trang, ≥5 Rule ID đo được; v1 changelog gắn từng CR đã duyệt |
| Audit và mã lỗi | 12 | Hai vòng đúng schema, ≥90% dòng có mã/mức/bằng chứng, nguồn nhất quán |
| Script và cổng QC | 15 | ≥6 luật, recall/precision có tử-mẫu/null; ví dụ luật mới; cổng QC vòng 2 |
| Điểm yếu/hành động/cải thiện | 15 | 8 điểm bằng chứng và hành động; 7 điểm cải thiện theo định nghĩa cùng cơ sở |
| QC5 | 10 | Quota toàn nhóm, quét frame, bản v1 khóa, quyết định có căn cứ |
| Gold | 23 | F1 trọng số 15; hướng đầu 4; đáy/kích thước 4, từ Coach |
| Present | 8 | PDF đủ 5 slide, kết luận có số; không ảnh dữ liệu riêng |
| Exit ticket | 7 | Từng người làm 3 câu, Coach chấm |

- [x] Lead cho phép nhóm tự chọn 24/300; SEED nhóm, thuật toán và hash đã khóa trong allocation.md (không phải Coach cấp).
- [ ] Bốn máy tác giả / SDK/API/data/PointPillars đã kiểm; task 3D đúng 6 frame và camera mở được.
- [ ] TEAM và session chốt vai; lịch hai vòng do session.py sinh, vòng 2 chỉ đổi K1/K2.
- [x] T1: năm chủ đề guideline, E1–E8, không thêm mã riêng; Lead xác nhận nhóm gán thử hai frame đã chọn, Hải thao tác và cả nhóm bàn bạc. Xem t1_record.md.
- [ ] T2: chung config PointPillars được chọn theo đề; r0 bất biến của từng L.
- [ ] T3: r1 T/K1/K2 đủ mọi L; Save/export ngay mỗi lượt, audit ngay; K1/K2 kiểm trực tiếp trên máy tác giả.
- [ ] T4: ≥6 luật có căn cứ audit; không chọn chỉ theo synthetic; tối đa 3 ví dụ đúng/2 nhầm có thật, thiếu thì ghi thật.
- [ ] Đo mọi T/K1 cả phần không có audit; không đo K2 cho lỗi đã sửa; dedup đúng, E5 ngoài mẫu và null giải thích rõ.
- [ ] T5: mỗi người một điểm yếu/hành động có số; chốt mục tiêu khác vòng 1 trước vòng 2.
- [ ] Gửi ≥3 CR, Coach duyệt ≥1; chỉ áp dụng da_duyet; ghi đơn đổi yêu cầu thật và changelog.
- [ ] T6: r2 T/K1/K2 đủ; cổng QC mọi lượt có số cờ, xử lý hoặc lý do giữ; ca chờ phân xử còn ghi rõ.
- [ ] So sánh vòng 1/2 cùng định nghĩa/đơn vị/cơ sở; ghi khác biệt hộp/vai/guideline; không xếp hạng người.
- [ ] Khóa tên/hash/commit v1 K2, guideline/lịch/frame trước QC5; không sửa bộ dùng Gold.
- [ ] QC5 ≥60 hộp duy nhất ≤50m, ≥10/L, ≥6 ở frame khó Coach chỉ định; ≥1 Truck/Bus và dải >30–50m nếu có.
- [ ] Bốc ngẫu nhiên trong từng nhóm mẫu và ghi seed; nếu không đủ hộp/hạn ngạch thì báo Coach, không nhân bản hộp.
- [ ] Chốt ≥1 frame/L để quét trước, ưu tiên frame thưa/rỗng; đủ mọi frame đã chốt; hai nhật ký nhất quán.
- [ ] Hộp đếm một lần theo mức cao nhất; E5 có frame denominator riêng. E5 nặng đã xác minh → Rework.
- [ ] Áp luật QC5 đúng thứ tự; lỗi chính >5% → Rework, thiếu quota/chờ phân xử → Hold theo các bước chính thức; không ép Release.
- [ ] T8: chỉ ghi số Coach chiếu; F1 đúng lớp IoU≥0,50, E7 IoU[0,50;0,70); ca >90°, đáy và kích thước đúng rubric.
- [ ] Gold: 3 nhận xét có số, ca giữ nguyên sai, bắt thật/gây thêm/bỏ lọt có nguồn; không truy tìm Gold trước buổi.
- [ ] T9: đủ 5 slide dù chỉ được nói 3; từng kết luận có số; exit ticket từng người tự làm.
- [ ] Chạy checkpoint round-1/qc/submit thật và đọc lỗi; pass chỉ là cấu trúc.
- [ ] Public fork đúng parent/tên; kiểm collaborator và từng người clone đúng fork.
- [ ] Soát file staged: không BIN/PCD/camera/BEV/CVAT screenshot/Gold/weights/credentials; PDF chỉ bảng/biểu đồ/sơ đồ.
- [ ] Lead đã cho phép commit/push chuẩn bị Phase 2; merge main vẫn cần Lead duyệt. Từng thành viên nộp link LMS, kiểm public bằng ẩn danh; deadline theo Coach.

Trừ điểm cần tránh: kết luận thiếu số −5/câu tối đa −10; đổi quy tắc ngoài quy trình −5; xếp hạng người kiểm −5; Gold ngoài nguồn buổi bị loại phần so Gold. Không tự điền điểm hoặc chứng nhận hoàn tất.
