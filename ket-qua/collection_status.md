# Tình trạng gom hồ sơ · NHOM47

Đã gom vào repo các file đã được chia sẻ qua PR/nhánh: **16 snapshot r0/r1, audit r1 tổng hợp, phiếu QC5 318 hộp và 24 frame sweep**. Lead xác nhận kiểm toàn bộ sáu frame mỗi phần việc, không phát hiện lỗi/E5, nhãn giữ nguyên K2 đã push. Bản QC5 ban đầu 109 hộp/tám frame được lưu nguyên byte trong lịch sử. Không yêu cầu Lead tự gom lại phần đã nhận.

| Máy tác giả | Phần việc | Đã có trong repo / máy Hải | Nguồn vòng 2 hiện được biết |
| --- | --- | --- | --- |
| HAI | L1 | r0, r1 T/K1/K2; bản xuất hiện tại 92 hộp/sáu frame giữ local, khớp r1 K2 | Chưa thấy ba CSV r2 riêng; không tự dùng một bản xuất hiện tại làm ba lượt lịch sử |
| DUONG | L2 | r0, r1 T/K1/K2, audit đã gom | Lead báo CSV r2 ở máy thành viên, chưa push/chia sẻ |
| HUNG | L3 | r0, r1 T/K1/K2, audit đã gom | Lead báo CSV r2 ở máy thành viên, chưa push/chia sẻ |
| HA | L4 | r0, r1 T/K1/K2, audit đã gom | Lead báo CSV r2 ở máy thành viên, chưa push/chia sẻ |

Đã fetch/rà toàn bộ nhánh origin và PR của fork; kiểm tra local repo, Downloads, Desktop và Documents trên máy Hải. Chưa tìm thấy `r2_L1_T.csv`…`r2_L4_K2.csv`. Đây là tình trạng quyền truy cập/nhận file, không kết luận thành viên chưa xuất hoặc chưa kiểm.

Khi thành viên push hoặc cung cấp thư mục/file qua nguồn truy cập được, tiếp tục gom đúng phần việc: kiểm tên, schema, frame, class, ID, hash và provenance từng lượt; nhận audit/gate thực tế đi kèm. Không cần thành viên gán lại nhãn chỉ để chuyển file. Không giả lập 12 snapshot từ r1, không ghi lùi thời gian xuất và không sửa audit gốc đang được Lead giữ nguyên.
