# Tình trạng gom hồ sơ · NHOM47

Đã gom **16 snapshot r0/r1** và audit r1 tổng hợp. Lượt QC5 trước có 318 hộp/24 frame trên nhãn r1 K2 theo xác nhận Lead; bản ban đầu 109 hộp/tám frame giữ nguyên trong lịch sử. Ngày 11/12, Lead mở lại QC riêng L1 và sửa nhãn; kết quả QC5 cũ là bằng chứng của phiên bản cũ, không tự chuyển thành nghiệm thu nhãn mới.

Đã nhận đủ **r2 L2 T/K1/K2 của Dương từ PR #8**, 71 hộp mỗi bản, đủ sáu frame, cùng SHA256 `6b567cf0bc0c7a9701198a142a8724bf374953feba96b6d431b362dceae99faa`; đã đối chiếu nguyên byte với commit nguồn `9e6220fe3e3fb6a186d4db0360a31bda99a20145`. Biên bản K1 HA và K2 HUNG ghi đủ sáu frame, không phát hiện lỗi, không đổi nhãn và giữ bốn cờ R_SIZE; không tạo dòng audit lỗi khi không có lỗi. Gate được chủ máy báo qua PR/biên bản, chưa có raw receipt gate trong PR để máy Hải kiểm trực tiếp.

CSV hiện tại của Hùng/Hạ đã nhận qua hai ZIP trong Downloads và gom vào thư mục local; hai bản khớp nguyên byte r1 K2 đã nộp, không tạo thêm snapshot trùng trong hồ sơ public. Kiểm tra lại ngày 11/12: `current_L3_20261211T144613416 (1).zip` có SHA256 giống ZIP L3 cũ (`a88fb0fa9d55a0451c86c48723e0b584e97baab14e4aa32a8fdb0b06cbf659e0`), manifest vẫn ghi thiếu cả ba r2. ZIP L4 cũng vẫn ghi thiếu ba r2. Chưa tìm được gói vòng 2 khác trong Downloads.

**L1 đã chốt r2 T/K1/K2: 92 hộp/sáu frame mỗi bản**, cùng SHA256 `8191e17ee67ff9e51d54037a6b6047e02e56958b728eef07743d4485f75e5b68`. Lead xác nhận Hùng kiểm K1, Dương kiểm K2, không phát hiện lỗi, không đổi nhãn và đồng ý giữ tám cờ. Gate từng lượt đã xử lý đủ tám cờ. Hai snapshot được xuất sau khi cả hai lượt kết thúc; không có capture K1 tại thời điểm kiểm, trạng thái K1 không đổi dựa trên xác nhận Lead. Receipt từng lượt giữ thời điểm xuất thực tế và nguồn xác nhận; chi tiết cờ nằm local. QC5 cho nhãn mới chưa nghiệm thu.

| Máy tác giả | Phần việc | Đã có trong repo / máy Hải | Nguồn vòng 2 hiện được biết |
| --- | --- | --- | --- |
| HAI | L1 | r0, r1 T/K1/K2; r2 T/K1/K2 cùng 92 hộp/sáu frame và receipt đã đối chiếu | HUNG K1 và DUONG K2 hoàn tất theo xác nhận Lead; chờ QC5 trên bản cuối |
| DUONG | L2 | r0, r1 T/K1/K2; r2 T/K1/K2 cùng 71 hộp, audit r1 và biên bản K1/K2 | Đủ ba snapshot qua PR #8; K1 HA, K2 HUNG không đổi nhãn theo biên bản |
| HUNG | L3 | r0, r1 T/K1/K2; ZIP current 92 hộp kèm manifest đã gom local | ZIP ghi rõ thiếu r2_T/K1/K2; current khớp r1_K2, chưa phải ba lượt vòng 2 |
| HA | L4 | r0, r1 T/K1/K2; ZIP current 75 hộp kèm manifest đã gom local | ZIP ghi rõ thiếu r2_T/K1/K2; current khớp r1_K2, chưa phải ba lượt vòng 2 |

Nguồn mới đã kiểm: `current_L3_20261211T144613416.zip` và `handoff_L4_20261211T143124.zip`. Kiểm schema, sáu frame theo schedule, ID duy nhất, class, geometry hữu hạn/kích thước dương, hash CSV và hash r0. API trên máy thành viên do manifest của chủ máy ghi nhận; máy Hải không tự tuyên bố đã đọc API từ xa.

| Bản mới nhận | Số hộp | SHA256 CSV |
| --- | --- | --- |
| L1 r2_T · export chính thức trên máy Hải | 92 | `8191e17ee67ff9e51d54037a6b6047e02e56958b728eef07743d4485f75e5b68` |
| L2 r2 T/K1/K2 · [PR #8](https://github.com/PHai237/K5-L2-DAY24-NHOM47-CuboidChain/pull/8) | 71 mỗi bản | `6b567cf0bc0c7a9701198a142a8724bf374953feba96b6d431b362dceae99faa` |
| L3 current · khớp r1_K2 | 92 | `746cc718134996cfb9965f0fa71ef37f7472a924c7b7779fdb2a9a583bbaa1c0` |
| L4 current · khớp r1_K2 | 75 | `0ebfa410d4a77fd0c083d590e61d4b453666e3cdd1eff5ed56da787e61ae477b` |

Hiện đã nhận **6/12 snapshot vòng 2**, còn sáu file L3/L4 T/K1/K2 chưa có nguồn chia sẻ hợp lệ. Đây là tình trạng file nhận được, không tự kết luận thành viên chưa kiểm. Regression: **77/77 PASS**; checkpoint `round-1` PASS, `qc` và `submit` chỉ báo thiếu đúng sáu CSV L3/L4 nói trên khi chạy với `PYTHONUTF8=1`. Checkpoint cấu trúc không xác nhận QC5 trên phiên bản mới hoặc số Gold.

Khi thành viên push hoặc cung cấp thư mục/file qua nguồn truy cập được, tiếp tục gom đúng phần việc: kiểm tên, schema, frame, class, ID, hash và provenance từng lượt; nhận audit/gate thực tế đi kèm. Không cần thành viên gán lại nhãn chỉ để chuyển file. Không giả lập 12 snapshot từ r1, không ghi lùi thời gian xuất và không sửa audit gốc đang được Lead giữ nguyên.
