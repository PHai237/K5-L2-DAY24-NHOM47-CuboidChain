# Báo cáo cải thiện v1 · NHOM47

Bộ v1 khóa tại `62c570c7249fab66fa0ab0bbffc967d9231a13d6`: **330 hộp/24 frame**, đủ 12 snapshot vòng 2. QC5 bản mới do **DUONG** kiểm, Lead HAI xác nhận **0 lỗi/320 hộp trong 50 m, 0/24 frame phát hiện E5** và chốt nghiệm thu. Thời điểm kiểm không xác định. Phiếu QC5 318 hộp cũ giữ riêng làm lịch sử.

## Thay đổi từ v0 K2 sang v1 K2

| Thành viên | Hộp v0 → v1 | Hộp đổi trường chính xác | Thêm / xóa theo ID | Kept / edited / deleted / added theo cost | Correction cost |
| --- | ---: | ---: | --- | --- | ---: |
| HAI / L1 | 92 → 92 | 13 | 0 / 0 | 83 / 9 / 0 / 0 | 4.5 |
| DUONG / L2 | 69 → 71 | 13 | 2 / 0 | 61 / 8 / 0 / 2 | 6.0 |
| HUNG / L3 | 92 → 92 | 0 | 0 / 0 | 92 / 0 / 0 / 0 | 0.0 |
| HA / L4 | 75 → 75 | 3 | 0 / 0 | 74 / 1 / 0 / 0 | 0.5 |

Cost đo bằng `scripts/prelabel.py cost r1_L<n>_K2.csv r2_L<n>_K2.csv`: tổng **310 kept, 18 edited, 0 deleted, 2 added; cost 11**. Cost dùng matching và ngưỡng riêng; số đổi trường CSV chính xác có thể lớn hơn. Đây không phải thời gian thao tác hoặc số lỗi Gold.

## Lỗi được báo qua kiểm vòng 2 và mục tiêu

Biên bản/receipt cả bốn phần ghi K1/K2 không phát hiện lỗi và không đổi nhãn giữa hai lượt. `audit_log_r2.csv` chỉ có header; không tạo dòng “không lỗi” giả. Tử số lỗi nguồn T được ghi nhận vòng 2 là 0 theo audit kết hợp xác nhận hoàn tất, không chứng minh không còn lỗi chưa phát hiện. Tám cờ L1, bốn cờ L2, bốn cờ L3, 16 cờ L4 vẫn được giữ có xác nhận; không biến cờ thành audit lỗi.

| Tác giả | Lỗi nguồn T được ghi r1 | Hộp T r2 | Lỗi nguồn T được ghi r2 | Mục tiêu trước r2 / mức đạt |
| --- | ---: | ---: | ---: | --- |
| HAI | 0 | 92 | 0 | Chưa cung cấp mục tiêu trước vòng 2; không đặt hồi tố |
| DUONG | 6, gồm 4 E8 và 2 E5 | 71 | 0 | E8: 4/69 × 10 = 0,580 → 0/71 × 10 = 0; mục tiêu ≤0,3; mức đạt chặn 0…1 = 1 theo số lỗi được báo |
| HUNG | 5 | 92 | 0 | Chưa cung cấp mục tiêu trước vòng 2; không đặt hồi tố |
| HA | 2 | 75 | 0 | Chưa cung cấp mục tiêu trước vòng 2; giữ nguyên audit gốc |

Mục tiêu DUONG và giờ chốt trước r2 có trong `member_report_v0.md`. Công thức `(0 − 0,580)/(0,3 − 0,580)` chặn thành 1; không tự suy nhóm được đủ 7 điểm cải thiện, vì ba người chưa có mục tiêu và đây là số lỗi được người kiểm báo, không phải Gold. E5 đếm theo vật thiếu/frame, không gộp vào tỷ lệ hộp sai.

## Kết quả QC5 và giới hạn

**320/320 hộp trong 50 m** và **24/24 frame** đã được DUONG kiểm theo xác nhận Lead: L1 92, L2 71, L3 82, L4 75; 0 lỗi, 0 frame phát hiện E5. Mười hộp L3 ngoài 50 m không tính mẫu số. Xem toàn bộ thay bốc mẫu, không gán seed hồi tố. Chưa có danh sách frame khó Coach chỉ định riêng.

Script vòng 1 vẫn có recall **9/19 = 47,4%**, precision tối thiểu **9/104 = 8,7%**, đo trên tám snapshot T/K1, không dùng K2 để đo lỗi đã sửa. Không dùng việc giữ cờ ở vòng 2 để sửa ngược audit vòng 1.

Ba kết quả đo được: (1) v1 có thêm hai hộp so với v0, 328 → 330; (2) cost đổi v0 → v1 là 11 theo script chính thức; (3) QC5 bản mới có kết quả được xác nhận 0/320 hộp và 0/24 frame E5. Gold, mục tiêu chưa cung cấp và thiếu capture trung gian vẫn ghi đúng giới hạn.

Nguồn: `review_records/v1_lock_manifest.json`, `v1_cost_summary.json`, receipt từng phần và `qc5_scope_manifest.json`.
