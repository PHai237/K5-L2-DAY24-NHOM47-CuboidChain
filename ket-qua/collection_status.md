# Tình trạng gom hồ sơ · NHOM47

Đã gom **16 snapshot r0/r1** và audit r1 tổng hợp. Lượt QC5 trước có 318 hộp/24 frame trên nhãn r1 K2 theo xác nhận Lead; bản ban đầu 109 hộp/tám frame giữ nguyên trong lịch sử. Ngày 11/12, Lead mở lại QC riêng L1 và sửa nhãn; kết quả QC5 cũ là bằng chứng của phiên bản cũ, không tự chuyển thành nghiệm thu nhãn mới.

Đã nhận thêm **`r2_L2_T.csv` của Dương từ PR #8**, 71 hộp, đủ sáu frame, hash khớp bản trong commit nguồn `0c6ca13413621254ec7d2704e21cf01f60104579`. CSV hiện tại của Hùng/Hạ đã nhận qua hai ZIP trong Downloads và gom vào thư mục local; hai bản khớp nguyên byte r1 K2 đã nộp, không tạo thêm snapshot trùng trong hồ sơ public.

| Máy tác giả | Phần việc | Đã có trong repo / máy Hải | Nguồn vòng 2 hiện được biết |
| --- | --- | --- | --- |
| HAI | L1 | r0, r1 T/K1/K2; bản export mới 92 hộp/sáu frame giữ local | Đang rà lại lượt tác giả vòng 2; chưa chốt r2_T/K1/K2 |
| DUONG | L2 | r0, r1 T/K1/K2; r2_T 71 hộp, audit r1 | Đã nhận r2_T qua PR #8; chưa nhận r2_K1/K2. Lịch vòng 2: DUONG → HA → HUNG |
| HUNG | L3 | r0, r1 T/K1/K2; ZIP current 92 hộp kèm manifest đã gom local | ZIP ghi rõ thiếu r2_T/K1/K2; current khớp r1_K2, chưa phải ba lượt vòng 2 |
| HA | L4 | r0, r1 T/K1/K2; ZIP current 75 hộp kèm manifest đã gom local | ZIP ghi rõ thiếu r2_T/K1/K2; current khớp r1_K2, chưa phải ba lượt vòng 2 |

Nguồn mới đã kiểm: `current_L3_20261211T144613416.zip` và `handoff_L4_20261211T143124.zip`. Kiểm schema, sáu frame theo schedule, ID duy nhất, class, geometry hữu hạn/kích thước dương, hash CSV và hash r0. API trên máy thành viên do manifest của chủ máy ghi nhận; máy Hải không tự tuyên bố đã đọc API từ xa.

| Bản mới nhận | Số hộp | SHA256 CSV |
| --- | --- | --- |
| L2 r2_T · [PR #8](https://github.com/PHai237/K5-L2-DAY24-NHOM47-CuboidChain/pull/8) | 71 | `6b567cf0bc0c7a9701198a142a8724bf374953feba96b6d431b362dceae99faa` |
| L3 current · khớp r1_K2 | 92 | `746cc718134996cfb9965f0fa71ef37f7472a924c7b7779fdb2a9a583bbaa1c0` |
| L4 current · khớp r1_K2 | 75 | `0ebfa410d4a77fd0c083d590e61d4b453666e3cdd1eff5ed56da787e61ae477b` |

Hiện đã nhận **1/12 snapshot vòng 2**, còn 11 file chưa có nguồn chia sẻ hợp lệ. Đây là tình trạng file nhận được, không tự kết luận thành viên chưa kiểm. Gate của L2 được Dương mô tả trong PR; receipt gate riêng chưa đính kèm nên không ghi là máy Hải đã chạy gate thay Dương.

Khi thành viên push hoặc cung cấp thư mục/file qua nguồn truy cập được, tiếp tục gom đúng phần việc: kiểm tên, schema, frame, class, ID, hash và provenance từng lượt; nhận audit/gate thực tế đi kèm. Không cần thành viên gán lại nhãn chỉ để chuyển file. Không giả lập 12 snapshot từ r1, không ghi lùi thời gian xuất và không sửa audit gốc đang được Lead giữ nguyên.
