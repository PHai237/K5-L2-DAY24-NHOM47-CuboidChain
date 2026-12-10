# Guideline v0 · NHOM47 · Chuẩn Day 14

**Nhóm áp dụng guideline Day 14 theo xác nhận Lead ngày 10/12/2026.** Nội dung căn nhãn đã chọn; thực hành hai frame s05f40, s01f47 trên task thử riêng vẫn chờ ghi nhận, nên T1 CHƯA hoàn thành.

Phạm vi: tâm vật ≤50 m theo mặt phẳng ngang; đúng 5 class Car, Truck, Bus, Pedestrian, Cyclist. Mỗi vật một cuboid **Shape**, đứng thẳng; đơn vị mét/radian, VF x trái/y sau/z lên. Xem Top/Side/Front và camera trước khi Save.

| Rule ID | Căn nhãn / xử lý ca mơ hồ | Mã lỗi Day 24 |
| --- | --- | --- |
| R-NHOM47-01 | **Occlusion:** bật `occluded` khi bị vật khác che một phần; hộp bao cả phần suy luận được. Không dùng tỷ lệ 15–20% làm ngưỡng bật thuộc tính. | E8: sai thuộc tính, nhẹ. |
| R-NHOM47-02 | **Thưa điểm:** thấy khoảng 15–20% thể tích thì vẽ; ít hơn chỉ vẽ khi camera/hình dạng đủ cơ sở suy luận. Không đủ cơ sở thì bỏ qua và ghi báo cáo. Ít điểm không chứng minh hộp ma. | E5: thiếu vật đủ điều kiện, nặng khi ≤30 m, chính khi >30–50 m. E6: phải xác minh không có vật thật. |
| R-NHOM47-03 | **Hướng đầu:** vạch đỏ +X theo hướng di chuyển; vật đứng yên theo đầu xe/hướng mặt. Camera xác nhận đầu–đuôi; PCA chỉ cho trục modulo 180°. | E1: lệch >30° đến 90° là chính; >90° là nặng. Không căn hộp với mục tiêu cho phép lệch 30°. |
| R-NHOM47-04 | **Đáy:** chạm đường, không nổi/chìm; căn bằng Side/Front, điểm nền và camera. Không chủ động để hở 0,30 m. | E2: lệch đáy >0,30 m, chính. |
| R-NHOM47-05 | **Lớp:** xe chở người/van chở người → Car; bán tải/van hàng/xe tải → Truck; rơ-moóc riêng. Người dắt xe → Pedestrian; người lái hoặc ngồi xe hai bánh → Cyclist, bao cả người và xe. Xe hai bánh đỗ không người: không vẽ. | E4: Car↔Truck chính; Pedestrian↔Cyclist nặng. Bus gồm minibus chở khách. Chưa rõ công năng thì ghi nghi vấn, không đoán từ score. |
| R-NHOM47-06 | **Độ khít:** bao vật/phần suy luận, gồm gương/thùng, sáu mặt sát điểm. Căn Car/Truck/Bus ±5%, Pedestrian/Cyclist ±10% trên ba view; Bảng 4.3 chỉ tham chiếu. | E3: lệch kích thước >15% hoặc ngoài khoảng tham chiếu theo đề. E7: xem lệch cụm điểm; chấm Gold dùng IoU [0,50;0,70). |

Tiêu chí căn nhãn Day 13/14 khác ngưỡng phân loại lỗi Day 24. Giữ E1–E8; chưa thêm mã riêng. Ca thiếu bằng chứng ghi loại nghi vấn, frame và quan sát, không tự kết luận lỗi.

Quyết định áp dụng nguồn: Lead xác nhận nhóm đã dùng Day 14 và tiếp tục dùng làm chuẩn. Gán thử, quan sát và ý kiến riêng từng thành viên: **PENDING**, dùng `templates/t1_trial_record.md`. Thay đổi vòng 2 ghi riêng theo CR.

Nguồn chuẩn: https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel/blob/main/docs/GUIDELINE.md . E1–E8 và mức lỗi theo Day 24 mục 8.1; không dùng ngưỡng lỗi thay tiêu chí căn nhãn.
