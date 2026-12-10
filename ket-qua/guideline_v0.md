# Guideline v0 · NHOM47 · BẢN NHÁP T1

**Chờ nhóm xác nhận và gán thử hai frame trong phân bổ nhóm đã khóa; T1 CHƯA hoàn thành.** DUONG phụ trách theo đề xuất. Nguồn: [guideline Day 14](https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel/blob/main/docs/GUIDELINE.md) (tra nhanh Day 13), Day 24 mục 4 và 8.1. Phạm vi ban đầu: tâm ≤50 m ngang; Car/Truck/Bus/Pedestrian/Cyclist; Shape; mét/radian, VF x trái/y sau/z lên, yaw từ +x ngược chiều kim đồng hồ.

| Rule ID | Căn nhãn theo Day 13/14 và thao tác kiểm | Phân loại lỗi Day 24 (không phải mức sai số để căn hộp) |
| --- | --- | --- |
| R-NHOM47-01 · Occlusion | Bật `occluded` khi bị vật khác che một phần; hộp bao cả phần suy luận được. Đối chiếu camera và ba view. Không dùng tỷ lệ 15–20% làm ngưỡng bật thuộc tính. | E8 nhẹ nếu thuộc tính sai. |
| R-NHOM47-02 · Thưa điểm | Quan sát khoảng 15–20% thể tích thì vẽ; ít hơn chỉ vẽ nếu camera rõ/hình dạng đủ suy luận. Thiếu bằng chứng ghi `UNCERTAIN_SCOPE`/`LOW_VISIBILITY`, báo Coach; không kết luận ma chỉ vì ít điểm. | E5 nếu thiếu vật đủ điều kiện: nặng khi ≤30 m, chính khi >30–50 m. E6 cần xác minh không có vật thật; cờ số điểm chỉ gợi ý kiểm. |
| R-NHOM47-03 · Hướng đầu | Vạch đỏ +X theo hướng di chuyển; vật đứng yên theo đầu xe, người đứng theo hướng mặt. Top để căn, camera xác nhận đầu/đuôi. PCA chỉ là trục modulo 180°. | E1 chính khi lệch >30° đến 90°; nặng khi >90°. Đây là ngưỡng phân loại lỗi, không phải mục tiêu căn lệch 30°. |
| R-NHOM47-04 · Đáy | Căn đáy chạm đường, không nổi/chìm; xem Side/Front và điểm nền, kiểm camera. Không chủ động để hở tới 0,30 m. | E2 chính khi lệch đáy >0,30 m. |
| R-NHOM47-05 · Car/Truck | Car: xe chủ yếu chở người, gồm van/minivan chở người. Truck: bán tải, van chở hàng, xe tải/chuyên dụng; rơ-moóc vẽ riêng. Không rõ công năng ghi `UNCERTAIN_CLASS`, hỏi Coach. | E4 chính cho Car↔Truck; Pedestrian↔Cyclist nặng. Không suy lớp chỉ từ score model. |
| R-NHOM47-06 · Độ khít | Bao trọn vật/phần suy luận, sáu mặt sát điểm. Căn sai số Car/Truck/Bus ±5%, Pedestrian/Cyclist ±10% trên ba view; Bảng 4.3 chỉ tham chiếu, không ép mọi xe về kích thước mẫu. | E3 chính khi lệch kích thước >15% hoặc ngoài khoảng Bảng 4.3 theo đề; ngưỡng này khác mức căn nhãn. E7 quan sát lệch cụm điểm (dấu hiệu >0,30 m); chấm Gold dùng IoU [0,50;0,70). |

Nhóm cần chốt tiêu chí ca mơ hồ/câu chữ trên, không tự thêm mã E9/E10. Hai frame thử, bất đồng, người chốt và thời điểm: **PENDING**. Chỉ áp dụng thay đổi sau v0 qua CR được Coach duyệt. Bản nháp giới hạn một trang khi trình bày.
