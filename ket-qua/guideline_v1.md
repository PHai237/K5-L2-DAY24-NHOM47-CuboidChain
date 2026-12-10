# Guideline v1 · NHOM47

Chuẩn căn nhãn hiện tại là guideline Day 14, đã được Lead xác nhận và tóm tắt trong guideline_v0.md. Tệp này dành cho phiên bản vòng 2 của Day 24, tách khỏi tên phiên bản tài liệu nguồn Day 14.

v1 = v0 + ba đề xuất trong `cr_form.csv` (CR-NHOM47-01…03), lập từ audit r1 L2 (`audit_parts/r1_L2.csv`, 10 dòng). Coach cho biết không cần duyệt CR; DUONG (Guideline owner) ghi nhận ngày 10/12/2026, `trang_thai=khong_can_duyet`. Áp dụng từ lượt T vòng 2 (`r2_*_T`). Các Rule ID không có trong changelog giữ nguyên v0.

| Rule ID | Quy tắc v0 | CR | Người duyệt / thời điểm | Câu chữ v1 / cách đo | Áp dụng từ |
| --- | --- | --- | --- | --- | --- |
| R-NHOM47-01 | Occlusion: bật `occluded` khi bị vật khác che một phần | CR-NHOM47-01 | Coach miễn duyệt (DUONG báo 10/12/2026) | Vật che gồm cả vật tĩnh (cây, dải phân cách, hàng rào, xe đỗ). Trước Save, mỗi hộp mở camera cùng hướng; thấy một phần thân bị che thì bật `occluded`; hộp phía sau vật khác theo hướng nhìn từ ego bắt buộc kiểm. Đo: số E8 trên 10 hộp của snapshot T. | r2_T |
| R-NHOM47-02 | Thưa điểm: thấy khoảng 15–20% thể tích thì vẽ | CR-NHOM47-02 | Coach miễn duyệt (DUONG báo 10/12/2026) | Trước Save, quét phía sau mỗi Bus/Truck và mỗi cụm xe trên LiDAR và camera; vật đủ điều kiện thì vẽ, không đủ thì ghi nghi vấn kèm frame và vị trí. Đo: số E5 mỗi phần việc. | r2_T |
| R-NHOM47-05 | Lớp: xe chở người → Car; bán tải/van hàng/xe tải → Truck | CR-NHOM47-03 | Coach miễn duyệt (DUONG báo 10/12/2026) | Car/Truck phải xác nhận bằng camera: thùng hàng tách cabin hoặc thân cao hẳn xe con → Truck. Chưa rõ công năng thì ghi nghi vấn E4 kèm camera đã xem; không đổi class khi chưa xác nhận. Đo: số E4 Car↔Truck. | r2_T |

Mã lỗi E1–E8, mức lỗi, phạm vi ≤50 m và 5 class giữ nguyên v0. Đơn đổi yêu cầu của khách (mục 9.2) do Coach công bố: PENDING, chưa áp dụng. Ngưỡng script trong `checks.py`: PENDING, chờ Script lead. Ca mơ hồ đưa phân xử; QC5 ghi `ambiguous_pending=yes` nếu còn chờ.
