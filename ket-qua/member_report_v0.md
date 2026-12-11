# Báo cáo điểm yếu v0 · NHOM47

PENDING — thành viên tự chọn điểm yếu sau audit r1. Không xếp hạng người kiểm.

Nguồn: audit_log_r1.csv, SHA256 `42f78f94947851bc3f55c9461d8b12dcc391b0e87bb157904e6c8167474ef54d`, 21 dòng. Bảng dưới lấy từ audit_report.py, chỉ đếm nguồn T và khử trùng theo định nghĩa chính thức; 0 nghĩa là không có dòng tương ứng, không kết luận nhãn hoàn hảo.

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HAI | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DUONG | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 4 | 6 |
| HUNG | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 2 | 5 |
| HA | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |

Theo audit_report.py, lỗi T/PL K2 mới ghi: K1 HUNG còn 4 E8; K1 HA còn 1 E1 và 1 E2. Có 1 dòng E4 nguồn K1 ở L3. Đây là thống kê audit, không tự kết luận theo Gold. `audit_report.py` đếm lỗi nguồn T theo tác giả và lỗi T/PL còn sau K1; không tự dùng các số này làm kết luận đúng/sai theo Gold.

| Thành viên | Một điểm yếu có số / tử-mẫu | Một hành động đo được | Định nghĩa / đơn vị / cơ sở | Số vòng 1 | Mục tiêu khác vòng 1 | Giờ chốt trước vòng 2 |
| --- | --- | --- | --- | --- | --- | --- |
| HAI | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| DUONG | E8 occluded: 4 lỗi / 69 hộp r1_L2_T (audit_parts/r1_L2.csv, nguồn T) | Áp dụng R-NHOM47-01 v1 (CR-NHOM47-01): mở camera cùng hướng cho từng hộp trước Save; hộp phía sau vật khác bắt buộc kiểm | Số lỗi E8 nguồn T trong audit vòng của L2 / số hộp snapshot r<n>_L2_T × 10; đơn vị lỗi/10 hộp | 0,58 (4/69 × 10) | ≤ 0,3 | 23:53 10/12/2026 |
| HUNG | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| HA | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |

Lỗi lặp lại × số lần × quy tắc × mã CR đã gửi: PENDING. Chưa có đóng góp hay tự đánh giá cá nhân được điền thay.
