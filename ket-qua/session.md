# Session · NHOM47 · L2

Đã khóa phân bổ. T1 hoàn thành theo xác nhận Lead ngày 10/12/2026: Hải thao tác gán thử hai frame, cả nhóm cùng bàn bạc và áp dụng guideline Day 14. Các snapshot lượt chính thức được ghi theo thời điểm export thực tế.

| Mục | Giá trị / bằng chứng |
| --- | --- |
| Thành viên theo thứ tự Lead xác nhận | HAI – DUONG – HUNG – HA |
| Phân bổ lúc | 2026-12-10T04:38:38.079460+00:00 (UTC), 10/12/2026 |
| SEED nhóm tự chọn | `NHOM47-DAY24-20261210`; không phải Coach cấp |
| Nguồn danh sách | Nhóm chủ động lấy ngẫu nhiên 24/300 theo quyết định Lead ở Phase 2; theo thông tin Lead, khi chuẩn bị nhóm chưa nhận danh sách frame hoặc SEED từ Coach |
| Thuật toán, thứ tự và revision Data-VF | [allocation.md](allocation.md), [manifest](allocation_manifest.json) |
| SHA256 danh sách chuẩn LF | `aca897ef43811ff30c5b7abeb3b0d35e910a37270fafb201f86f6739a6323a0b` |
| Cấu hình PointPillars | `Config()` mặc định chính thức Day14; chưa có best_config được nhóm thống nhất |
| Config chính | CPU, passes=4, score_thr=0.1, nms_thr=0.01, merge_nms_thr=0.1, min_points=0, range_m=50 |
| Revision code Day14 | `d86c24f47036ef0d261c02e0b45ce086ce37c525` |
| Revision upstream PointPillars | `620e6b0d07e4cb37b7b0114f26b934e8be92a0ba` |
| AI | Coach cho phép synthetic theo xác nhận Lead; không gửi VF cho AI ngoài |
| Chuẩn căn nhãn | Guideline Day 14, Lead xác nhận nhóm áp dụng ngày 10/12/2026; tóm tắt Rule ID trong guideline_v0.md |
| Hai frame thử / T1 | Task 89 / Job 78, s01f47 và s05f40; Lead xác nhận hoàn thành, xem [t1_record.md](t1_record.md) |
| CR phút 145 / guideline v1 / luật chính thức | PENDING; thay đổi phải được Coach duyệt |
| Deadline Coach/LMS | Mốc riêng PENDING; mặc định SUBMISSION.md là 23:59 UTC+7 ngày lab nếu Coach không thông báo khác |

| Phần việc | Tác giả / máy | Sáu frame đúng thứ tự | Task / r0 |
| --- | --- | --- | --- |
| L1 | HAI / máy Hải | s05f05 s05f43 s04f17 s01f48 s03f02 s02f04 | Task 88, Job 77; [r0_L1.csv](snapshots/r0_L1.csv), 166 cuboid; [r1_L1_T.csv](snapshots/r1_L1_T.csv), 93 cuboid |
| L2 | DUONG / máy tác giả | s01f05 s02f06 s03f41 s01f46 s02f26 s03f06 | PENDING |
| L3 | HUNG / máy tác giả | s03f24 s01f57 s03f37 s04f29 s04f26 s05f03 | PENDING |
| L4 | HA / máy tác giả | s04f55 s01f08 s05f42 s05f10 s04f18 s02f55 | PENDING |

[Lịch vòng 1](schedule.csv) và [lịch dự kiến vòng 2](schedule_r2.csv) do session.py chính thức sinh. Giữ T và frame, đổi K1/K2 ở vòng 2. Vai phụ trách xem TEAM.md, còn chờ nhóm xác nhận. Không tạo task L2–L4 trên máy Hải.

L1 xuất bản T đầu tiên ngày 10/12/2026, receipt UTC `2026-12-10T09:11:20.948744+00:00` (16:11:20 UTC+7), sau khi tác giả xác nhận Save. Bản này được giữ nguyên tại [lịch sử T](snapshot_history/r1_L1_T_20261210T091120Z.csv), SHA256 `55a9d214db6f11f958dff4120de888d89dca839cfb083f5a79bed53c8e293dc4`.

Trước K1, Lead xác nhận dùng bản tác giả đã bổ sung chỉnh sửa và Save làm đầu vào: [r1_L1_T.csv](snapshots/r1_L1_T.csv), xuất bằng script chính thức lúc `2026-12-10T10:17:17.723185+00:00` theo receipt (17:17:17 UTC+7), SHA256 `03666526f2f5174e070d6facaa9fc15837b5227e8389d512c9191256298d5508`. Đủ sáu frame và 93 cuboid Shape; sáu hộp thay đổi, không thêm/xóa hộp. [Manifest lịch sử](snapshot_history/L1_T_revisions.json) nối bản cũ và bản hiện hành. Đây là thay đổi của tác giả trước K1, không phải audit của người kiểm. Lượt kế tiếp: DUONG kiểm K1 trên máy Hải, sau đó HUNG kiểm K2. K1/K2 chưa thực hiện thì không tạo snapshot hoặc audit thay người kiểm.

Khóa v1 / QC5 / frame sweep / Decision / Gold: PENDING. Validation export chỉ kiểm cấu trúc, không phải xác nhận nhãn đúng hoặc nghiệm thu toàn bộ phần việc.

Job L1 local: http://localhost:8080/tasks/88/jobs/77. r0 SHA256 `7104c3d19687d125eb9be0159fe05c6a7bc97171dd363720937f8da6756dc20d`; prediction/import/export = 166/166/166. [Báo cáo pre-label](prelabel_L1_report.md). Các task L2–L4 chờ tạo trên máy tương ứng; không tạo trên máy Hải.
