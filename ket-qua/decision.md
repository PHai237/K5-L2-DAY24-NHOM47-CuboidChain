# Quyết định lô · NHOM47

**Nhóm đã nghiệm thu QC5 trên bộ nhãn giữ nguyên K2 đã push: không phát hiện lỗi trong 318 hộp trong 50 m và đủ 24 frame đã kiểm, theo xác nhận Lead HAI.**

Kết quả kiểm của nhóm đã chốt; không ghi thành đang chờ kiểm hoặc chốt lại. Lead xác nhận đã kiểm bằng mắt và rà vật thiếu đủ sáu frame của mỗi phần việc, không phát hiện lỗi, nhãn giữ nguyên K2 đã push. Đây là kiểm toàn bộ lô trong phạm vi 50 m, không còn chỉ là tập hai frame đầu. Đã có đủ 12 CSV snapshot vòng 2 trong repo; mốc khóa/commit bộ v1 và các điều kiện rubric khác vẫn cần xác minh riêng. Các bản xuất muộn không chứng minh trạng thái nhãn ở từng thời điểm kiểm khi thiếu capture trung gian.

Người kiểm: **HAI**, theo xác nhận Lead. Mốc ban đầu hai frame mỗi người hoàn tất khoảng 11h ngày 11/12/2026; thời điểm hoàn tất phạm vi mở rộng đủ 24 frame chưa được cung cấp, không ghi lùi về 11h. Bốn bản nguồn có 328 hộp; **318 hộp trong 50 m** được ghi QC5, 10 hộp L3 ngoài 50 m không tính mẫu số. Kết quả theo xác nhận người kiểm: nặng 0, chính 0, nhẹ 0; tỷ lệ lỗi chính quan sát **0/318 = 0%**, E5 **0/24 frame**. Đây là kết quả kiểm mắt của nhóm, không phải số Gold hoặc xác nhận độc lập của Coach.

Phiếu: [qc5.csv](qc5.csv), [qc5-frames.csv](qc5-frames.csv). Nguồn/hash/cách chọn: [manifest](review_records/qc5_scope_manifest.json). Chi tiết xác nhận: [ghi nhận của Hải](review_records/qc5_HAI_20261211.md).

Đã xác minh bản xuất hiện tại Task 88 L1 khớp r1 K2 (92 hộp/sáu frame, cùng SHA256; 32 hộp thuộc frame CVAT 0–1). L3 đã được đọc lại trực tiếp qua API Task/Job 43/43: sáu frame, 3D Shape, năm class cuboid, 92 hộp. Ba snapshot L3 vòng 2 xuất muộn có cùng hash với r1 K2; nguồn xác nhận lượt kiểm, gate và giới hạn capture ghi tại [hồ sơ T](review_records/r2_L3_T_export.json), [K1](review_records/r2_L3_K1_export.json), [K2](review_records/r2_L3_K2_export.json). Không coi các hash giống nhau là ba capture lịch sử độc lập.

| Căn cứ | Giá trị |
| --- | --- |
| Bộ r2 K2 v1 / SHA256 từng file / commit khóa | Đã có bốn CSV K2: L1 `8191e17e…f75e5b68`, L2 `6b567cf0…eae99faa`, L3 `746cc718…baa1c0`, L4 `732b6673…30`; commit khóa vẫn PENDING |
| Guideline v1 / lịch / phạm vi / frame khó Coach chỉ định | Có guideline v1, schedule_r2; phạm vi tâm ≤50 m. Chưa có căn cứ frame khó Coach chỉ định |
| Cách chọn hộp và frame | Kiểm toàn bộ 24 frame và mọi hộp trong 50 m, không bốc mẫu; seed không áp dụng cho kiểm toàn bộ, không gán seed hồi tố |
| Cuboid duy nhất đã kiểm / toàn bộ hộp trong phạm vi | **318 / 318 = 100%** hộp trong 50 m của nguồn K2 Lead xác nhận giữ nguyên; đủ 12 file r2 hiện có, provenance các lượt xuất muộn ghi riêng |
| Mỗi L ≥10; tổng ≥60 | **Đủ số lượng:** L1 92, L2 69, L3 82, L4 75; tổng 318 |
| Frame khó; Truck/Bus và 30–50 m nếu có | Đã xem mọi frame thuộc lô, gồm mọi frame khó nếu nằm trong 24 frame được giao; chưa có danh sách Coach gắn riêng. Có **13 Truck/Bus**, **101 hộp >30–50 m** |
| Lỗi nặng / chính / nhẹ; ca chờ phân xử | Theo xác nhận Hải: 0 / 0 / 0; không có ca lỗi được báo còn chờ. Phiếu đã có ID; vấn đề phiên bản/quota là phần hồ sơ riêng |
| Frame có E5 xác minh / frame đã quét; đủ ≥1 frame mỗi L | **0 / 24** theo Hải; sáu frame mỗi phần việc, đủ toàn bộ lô |
| Số E5 nặng ≤30 m / E5 chính >30–50 m | Hải báo không phát hiện E5 |
| Quyết định nhóm trên bộ nhãn đã kiểm | **CHẤP THUẬN kết quả kiểm QC5**, không phát hiện lỗi trong toàn bộ phạm vi 318 hộp/24 frame theo xác nhận Lead. Không ghi thành đã được Coach chấm hoặc đã đủ snapshot/gate r2 |
| Người xác nhận chốt / thời điểm / hành động tiếp theo | Lead HAI xác nhận cả nhóm đã chốt. Thời điểm hoàn tất phạm vi mở rộng chưa được cung cấp; không gán giờ/chữ ký. Tiếp tục gom file theo lượt từ máy tác giả và đối chiếu bộ v1 |

Bản 109 hộp/tám frame ban đầu và manifest được giữ nguyên byte tại `review_records/history/qc5_initial_109_8/`. Phiếu hiện tại giữ nguyên các dòng cũ và bổ sung các hộp/frame còn lại; không sửa audit r1 theo yêu cầu Lead.

Áp đúng thứ tự mục 8.5: chưa xác minh phạm vi → Hold; lỗi nặng mẫu hoặc E5 nặng đã xác minh → Rework; phiếu mâu thuẫn/ngoài phạm vi/thiếu trường → Hold; thiếu quota → Hold; lỗi chính >5% cuboid đã kiểm → Rework; quét chưa đủ/còn chờ phân xử → Hold; còn lại Release. E5 báo riêng theo frame, không cộng vào mẫu số cuboid. Mỗi hộp tính một lần theo mức cao nhất. Ngưỡng 5% là quy ước QC5, không khẳng định chắc chắn toàn lô ≤5%.
