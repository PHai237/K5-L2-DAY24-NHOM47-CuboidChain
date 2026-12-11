# Quyết định lô · NHOM47

**Nhóm đã chốt QC5 theo xác nhận Lead HAI: không phát hiện lỗi trong 109 hộp và tám frame đã kiểm.**

Kết quả kiểm của nhóm đã chốt; không ghi thành đang chờ nhóm kiểm hoặc chốt lại. Phần đối chiếu với đủ điều kiện mục 8.5 được ghi riêng bên dưới: còn thiếu căn cứ bộ v1/cách lấy mẫu, nên đánh giá hồ sơ theo quy tắc vẫn là Hold. Đây không phải thay đổi kết luận kiểm mắt của nhóm.

Người kiểm: **HAI**, khoảng **11h ngày 11/12/2026** (giờ Việt Nam). Hải xác nhận xem toàn bộ hộp và rà E5 ở frame CVAT 0–1 của bốn phần việc, không phát hiện lỗi hoặc E5; cả nhóm cùng chốt theo xác nhận Lead. Ban đầu báo 60 hộp; sau khi Lead xác nhận nhãn L2–L4 giữ nguyên các bản r1 K2 đã push và L1 xuất mới khớp r1 K2, đã xác định 115 hộp ở tám frame, **109 trong phạm vi 50 m**. Kết quả đúng theo phạm vi đã xác nhận: nặng 0, chính 0, nhẹ 0; tỷ lệ lỗi chính quan sát **0/109 = 0%**, E5 **0/8 frame**. Không khẳng định cả 24 frame đều đúng hoặc đây là kết quả so Gold.

Phiếu: [qc5.csv](qc5.csv), [qc5-frames.csv](qc5-frames.csv). Nguồn/hash/cách chọn: [manifest](review_records/qc5_scope_manifest.json). Chi tiết xác nhận: [ghi nhận của Hải](review_records/qc5_HAI_20261211.md).

Đã xác minh bản xuất hiện tại Task 88 L1 khớp r1 K2 (92 hộp/sáu frame, cùng SHA256; 32 hộp thuộc frame CVAT 0–1). L2–L4 khớp nguồn qua xác nhận Lead giữ nguyên nhãn đã push, chưa có bản xuất API mới. Không dùng xác nhận hoặc lần xuất mới này để tạo ngược snapshot lịch sử r2.

| Căn cứ | Giá trị |
| --- | --- |
| Bộ r2 K2 v1 / SHA256 từng file / commit khóa | PENDING |
| Guideline v1 / lịch / phạm vi / frame khó Coach chỉ định | Có guideline v1, schedule_r2; phạm vi tâm ≤50 m. Chưa có căn cứ frame khó Coach chỉ định |
| Seed bốc mẫu QC5 và danh sách quét chốt trước | Xem toàn bộ hộp ở hai frame đầu mỗi task, chọn theo thứ tự, không bốc ngẫu nhiên; không gán seed hồi tố |
| Cuboid duy nhất đã kiểm / toàn bộ hộp trong phạm vi | **109 / 318** hộp trong 50 m của bốn bản r1 K2 đã xác nhận nguồn; chưa khóa r2 K2 v1 |
| Mỗi L ≥10; tổng ≥60 | **Đủ số lượng:** L1 32, L2 30, L3 29, L4 18; tổng 109 |
| Frame khó ≥6; Truck/Bus và 30–50 m nếu có | Có **5 Truck/Bus**, **33 hộp >30–50 m**; quota frame khó chưa xác minh |
| Lỗi nặng / chính / nhẹ; ca chờ phân xử | Theo xác nhận Hải: 0 / 0 / 0; không có ca lỗi được báo còn chờ. Phiếu đã có ID; vấn đề phiên bản/quota là phần hồ sơ riêng |
| Frame có E5 xác minh / frame đã quét; đủ ≥1 frame mỗi L | **0 / 8** theo Hải; hai frame mỗi phần việc |
| Số E5 nặng ≤30 m / E5 chính >30–50 m | Hải báo không phát hiện E5 |
| Quyết định đối chiếu quy tắc và lý do | **HOLD về hồ sơ:** chưa khóa/khớp đúng bộ r2 K2 v1, thiếu căn cứ frame khó và bốc mẫu ngẫu nhiên theo đề; không kết luận Rework chỉ vì thiếu file |
| Người xác nhận chốt / thời điểm / hành động tiếp theo | Lead HAI xác nhận cả nhóm đã chốt QC5 qua trao đổi; người trực tiếp kiểm HAI khoảng 11h ngày 11/12/2026. Không gán thêm thời điểm chốt chính xác hoặc chữ ký viết tay. Tiếp tục gom file theo lượt và bổ sung căn cứ hồ sơ |

Áp đúng thứ tự mục 8.5: chưa xác minh phạm vi → Hold; lỗi nặng mẫu hoặc E5 nặng đã xác minh → Rework; phiếu mâu thuẫn/ngoài phạm vi/thiếu trường → Hold; thiếu quota → Hold; lỗi chính >5% cuboid đã kiểm → Rework; quét chưa đủ/còn chờ phân xử → Hold; còn lại Release. E5 báo riêng theo frame, không cộng vào mẫu số cuboid. Mỗi hộp tính một lần theo mức cao nhất. Ngưỡng 5% là quy ước QC5, không khẳng định chắc chắn toàn lô ≤5%.
