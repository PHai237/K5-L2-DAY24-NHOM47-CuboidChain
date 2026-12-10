# Guideline v0 · NHOM47 · BẢN NHÁP T1

**Chờ nhóm gán thử và thống nhất; T1 CHƯA hoàn thành.** Hai frame thử riêng đã được Lead chọn: s05f40, s01f47; ngoài bộ 24 frame chính thức. Dương dẫn thảo luận theo vai đề xuất.

Phạm vi: tâm vật ≤50 m theo mặt phẳng ngang; đúng 5 class Car, Truck, Bus, Pedestrian, Cyclist. Mỗi vật một cuboid **Shape**, đứng thẳng; đơn vị mét/radian, VF x trái/y sau/z lên. Xem Top/Side/Front và camera trước khi Save.

| Rule ID | Căn nhãn / xử lý ca mơ hồ | Mã lỗi Day 24 |
| --- | --- | --- |
| R-NHOM47-01 | **Occlusion:** bật `occluded` khi bị vật khác che một phần; hộp bao cả phần suy luận được. Không dùng tỷ lệ 15–20% làm ngưỡng bật thuộc tính. | E8: sai thuộc tính, nhẹ. |
| R-NHOM47-02 | **Thưa điểm:** thấy khoảng 15–20% thể tích thì vẽ; ít hơn chỉ vẽ khi camera/hình dạng đủ cơ sở suy luận. Thiếu bằng chứng ghi ca còn phân vân. Ít điểm không chứng minh hộp ma. | E5: thiếu vật đủ điều kiện, nặng khi ≤30 m, chính khi >30–50 m. E6: phải xác minh không có vật thật. |
| R-NHOM47-03 | **Hướng đầu:** vạch đỏ +X theo hướng di chuyển; vật đứng yên theo đầu xe/hướng mặt. Camera xác nhận đầu–đuôi; PCA chỉ cho trục modulo 180°. | E1: lệch >30° đến 90° là chính; >90° là nặng. Không căn hộp với mục tiêu cho phép lệch 30°. |
| R-NHOM47-04 | **Đáy:** chạm đường, không nổi/chìm; căn bằng Side/Front, điểm nền và camera. Không chủ động để hở 0,30 m. | E2: lệch đáy >0,30 m, chính. |
| R-NHOM47-05 | **Car/Truck:** xe chủ yếu chở người, van/minivan chở người → Car; bán tải, van chở hàng, xe tải/chuyên dụng → Truck. Rơ-moóc vẽ riêng. Chưa rõ công năng: ghi nghi vấn, không đoán từ score. | E4: Car↔Truck chính; Pedestrian↔Cyclist nặng. Người dắt xe → Pedestrian; đang lái xe hai bánh → Cyclist. |
| R-NHOM47-06 | **Độ khít:** bao vật/phần suy luận, sáu mặt sát điểm. Căn Car/Truck/Bus ±5%, Pedestrian/Cyclist ±10% trên ba view; Bảng 4.3 chỉ tham chiếu. | E3: lệch kích thước >15% hoặc ngoài khoảng tham chiếu theo đề. E7: xem lệch cụm điểm; chấm Gold dùng IoU [0,50;0,70). |

Tiêu chí căn nhãn Day 13/14 khác ngưỡng phân loại lỗi Day 24. Giữ E1–E8; chưa thêm mã riêng. Ca thiếu bằng chứng ghi loại nghi vấn, frame và quan sát, không tự kết luận lỗi.

Gán thử, ý kiến HAI/DUONG/HUNG/HA, bất đồng, kết luận từng quy tắc và thời điểm chốt: **PENDING**, dùng mẫu `templates/t1_trial_record.md`. Thay đổi sau khi chốt v0 đi qua CR theo quy trình lab.

Nguồn: Day 14 `docs/GUIDELINE.md`; Day 24 mục T1, 8.1 và Bảng 4.3. Bản này chưa xác nhận thay việc nhóm thực hành.
