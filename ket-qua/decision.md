# Quyết định lô · NHOM47

**PENDING hồ sơ chốt — Lead xác nhận nhóm đã kiểm bằng mắt đủ 60 hộp và thống nhất không phát hiện lỗi.**

Người kiểm: **HAI**, khoảng **11h ngày 11/12/2026** (giờ Việt Nam). Hải xác nhận xem toàn bộ hộp và rà E5 ở frame CVAT 0–1 của bốn phần việc, không phát hiện lỗi hoặc E5. Ban đầu báo 60 hộp; đối chiếu tám frame theo r1 K2 đang có đếm được 115 hộp, trong đó 109 trong 50 m. Chưa tự chuyển mẫu số kết quả sang 109 vì chưa đối chiếu đúng bộ nhãn lúc kiểm. Chi tiết: [ghi nhận của Hải](review_records/qc5_HAI_20261211.md). Không suy kết quả này thành xác nhận bộ v1 hoặc quyết định Release.

Đã xác minh bản xuất hiện tại Task 88 L1 khớp r1 K2 (92 hộp/sáu frame, cùng SHA256; 32 hộp thuộc frame CVAT 0–1). L2–L4 chưa có bản xuất mới để khớp trạng thái. Không dùng lần xuất mới này để tạo ngược ba snapshot lịch sử r2.

| Căn cứ | Giá trị |
| --- | --- |
| Bộ r2 K2 v1 / SHA256 từng file / commit khóa | PENDING |
| Guideline v1 / lịch / phạm vi / frame khó Coach chỉ định | PENDING |
| Seed bốc mẫu QC5 và danh sách quét chốt trước | PENDING |
| Cuboid duy nhất đã kiểm / toàn bộ hộp trong phạm vi | HAI báo xem toàn bộ hộp của tám frame, ban đầu báo 60; r1 K2 tham chiếu có 109 hộp trong 50 m. Chờ khớp phiên bản |
| Mỗi L ≥10; tổng ≥60; frame khó ≥6; Truck/Bus và 30–50 m nếu có | PENDING |
| Lỗi nặng / chính / nhẹ; ca chờ phân xử | Lead xác nhận không phát hiện lỗi trong 60 hộp; định danh và phiếu chi tiết PENDING |
| Frame có E5 xác minh / frame đã quét; đủ ≥1 frame mỗi L | HAI báo không phát hiện E5 / đã quét tám frame, hai mỗi phần việc; chờ đối chiếu bộ v1 |
| Số E5 nặng ≤30 m / E5 chính >30–50 m | HAI báo không phát hiện E5 |
| Quyết định và lý do | PENDING |
| Người ký / thời điểm / hành động tiếp theo | Người kiểm HAI, khoảng 11h ngày 11/12/2026; người ký quyết định PENDING; đối chiếu snapshot và mẫu số |

Áp đúng thứ tự mục 8.5: chưa xác minh phạm vi → Hold; lỗi nặng mẫu hoặc E5 nặng đã xác minh → Rework; phiếu mâu thuẫn/ngoài phạm vi/thiếu trường → Hold; thiếu quota → Hold; lỗi chính >5% cuboid đã kiểm → Rework; quét chưa đủ/còn chờ phân xử → Hold; còn lại Release. E5 báo riêng theo frame, không cộng vào mẫu số cuboid. Mỗi hộp tính một lần theo mức cao nhất. Ngưỡng 5% là quy ước QC5, không khẳng định chắc chắn toàn lô ≤5%.
