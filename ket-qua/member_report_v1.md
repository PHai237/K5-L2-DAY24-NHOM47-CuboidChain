# Báo cáo cải thiện v1 · NHOM47

## Kết quả nhóm xác nhận

Lead xác nhận nhóm đã kiểm xong và cùng chốt không phát hiện lỗi. Lượt QC5 hiện tại bao gồm **đủ 24 frame (sáu frame mỗi phần việc)**, Hải xác nhận kiểm bằng mắt và rà vật thiếu trên toàn bộ bộ nhãn giữ nguyên K2 đã push. Kết quả đã ghi: **0 lỗi / 318 hộp trong 50 m; 0 frame phát hiện E5 / 24 frame đã quét**. Mốc hai frame đầu mỗi người trước đó hoàn tất khoảng 11h ngày 11/12/2026; giờ hoàn tất phạm vi mở rộng chưa được cung cấp. Nhóm đã nghiệm thu kết quả QC5 này; việc còn thiếu file vòng 2 không có nghĩa nhóm chưa kiểm.

L1 được đối chiếu bằng bản xuất hiện tại qua API/SDK; Lead xác nhận L2–L4 lúc kiểm giữ nguyên các bản r1 K2 đã push. Nguồn/hash và phiếu cụ thể ở [manifest](review_records/qc5_scope_manifest.json), [qc5.csv](qc5.csv), [qc5-frames.csv](qc5-frames.csv). Đây là kết quả kiểm thực tế cuối đã xác nhận, chưa thay thế được số đo trên từng snapshot T/K1/K2 vòng 2.

## Cơ sở vòng 1 và kết quả kiểm đã có theo phần việc

| Thành viên / phần việc | Audit nguồn T vòng 1 | Số hộp snapshot T vòng 1 | Kết quả QC5 cuối đã xác nhận | Khác biệt cơ sở so sánh |
| --- | --- | ---: | --- | --- |
| HAI / L1 | 0 lỗi nguồn T được ghi | 92 | 0 lỗi / 92 hộp; 0/6 frame phát hiện E5 | QC5 toàn bộ sáu frame trên nhãn sau kiểm K2; chưa thay snapshot T vòng 2 |
| DUONG / L2 | 6 lỗi: 4 E8, 2 E5 | 69 | 0 lỗi / 69 hộp; 0/6 frame phát hiện E5 | E5 báo theo vật thiếu/frame, không phải lỗi hộp hiện có; không gộp vào tỷ lệ cuboid lỗi |
| HUNG / L3 | 5 lỗi: 1 E1, 1 E3, 1 E4, 2 E8 | 92 | 0 lỗi / 82 hộp trong 50 m; 0/6 frame phát hiện E5 | Toàn phần có 92 hộp, 10 ngoài 50 m không tính mẫu QC5 |
| HA / L4 | 2 dòng E1 nguồn T theo audit gốc | 75 | 0 lỗi / 75 hộp; 0/6 frame phát hiện E5 | Giữ nguyên audit gốc theo yêu cầu Lead; không tự sửa mã/mức để làm số đẹp |

Số vòng 1 lấy từ `scripts/audit_report.py` trên `audit_log_r1.csv`, SHA256 `42f78f94947851bc3f55c9461d8b12dcc391b0e87bb157904e6c8167474ef54d`. Đây là số lỗi theo định nghĩa audit, không phải số hộp sai duy nhất hoặc kết quả Gold. Giá trị 0 của Hải nghĩa là không có dòng lỗi nguồn T được ghi, không chứng minh toàn bộ nhãn không còn lỗi.

## Hành động và mục tiêu có căn cứ

| Thành viên | Vấn đề từ số vòng 1 | Hành động / mục tiêu đã được ghi nhận | Kết quả đo được hiện có | Mức đạt mục tiêu vòng 2 |
| --- | --- | --- | --- | --- |
| HAI | Audit chưa ghi lỗi nguồn T; không tự chọn một lỗi cá nhân chưa có bằng chứng | Hải trực tiếp gán thử, tham gia chốt guideline và xác nhận kiểm toàn bộ 318 hộp/24 frame cuối. Chưa có mục tiêu cá nhân trước vòng 2 được cung cấp | QC5 do Hải xác nhận: 0/318 lỗi; 0/24 frame phát hiện E5 | Chưa có mục tiêu và số T vòng 2 so được để tính |
| DUONG | E8 nguồn T: **4/69 × 10 = 0,58 lỗi/10 hộp** | Theo báo cáo v0: mở camera cùng hướng trước Save mỗi hộp, kiểm hộp sau vật che; R-NHOM47-01 v1 / CR-NHOM47-01. Mục tiêu **≤0,3 lỗi/10 hộp**, nguồn thành viên ghi 23:53 ngày 10/12/2026 | QC5 L2: 0/69 lỗi trên đủ sáu frame; chưa có audit/snapshot T vòng 2 | Không tự dùng số sau K2 thay lỗi nguồn T tại T vòng 2, dù số hộp đều là 69 |
| HUNG | Audit nguồn T có 2 E8 cùng các mã E1/E3/E4 | Guideline v1 và bộ sáu luật đã chuẩn bị cho nhóm. Chưa có hành động/mục tiêu cá nhân chốt trước vòng 2 được cung cấp | QC5 L3: 0/82 lỗi trong 50 m trên đủ sáu frame | Chưa có mục tiêu và số T vòng 2 so được để tính |
| HA | Audit nguồn T có 2 dòng E1; giữ nguyên bản gốc | Chuẩn căn nhãn theo guideline nhóm đã chốt; chưa có hành động/mục tiêu cá nhân chốt trước vòng 2 được cung cấp | QC5 L4: 0/75 lỗi trên đủ sáu frame | Chưa có mục tiêu và số T vòng 2 so được để tính |

Không gán hành động riêng cho từng người chỉ vì guideline có quy định đó; không đặt mục tiêu hồi tố sau khi đã biết kết quả. Báo cáo không xếp hạng người kiểm.

## Tính phần cải thiện theo rubric

Công thức chính thức: `(số vòng 2 − số vòng 1)/(mục tiêu − số vòng 1)`, chặn 0…1. Chỉ tính khi cùng định nghĩa, stage, phạm vi và đơn vị. **Không lấy kết quả QC5 sau K2 0/318 thay cho số lỗi nguồn T tại T vòng 2 của từng tác giả.**

Hồ sơ hiện tại chưa có 12 CSV T/K1/K2 vòng 2 hoặc nhật ký theo lượt để tính bảng lỗi nguồn T và lỗi còn sau K1 ở vòng 2. Lead đã cho biết file đang ở máy thành viên, chưa push/chia sẻ. Vì vậy chưa có mức đạt mục tiêu được xác minh. Nếu chấm ngay bằng hồ sơ hiện có, rubric quy định thiếu số so sánh thì phần tương ứng tính 0; không ghi thành nhãn thực tế xấu đi hay nhóm chưa làm. Chưa có căn cứ để tự cộng 7 điểm cải thiện.

Lịch r2 đã đổi K1/K2. Guideline v1 bổ sung kiểm vật che tĩnh và quét sau xe lớn; các thay đổi này có thể đổi số lỗi phát hiện. Khi nhận file r2, giữ cùng phạm vi ≤50 m và cùng định nghĩa của báo cáo v0 để đối chiếu. QC5 đã bao phủ toàn bộ lô, nhưng vẫn là kiểm trên nhãn sau kiểm K2, không đồng nhất stage với T.

## Ba kết luận có số

1. Nhóm đã định danh **318/318 hộp trong 50 m**, độ phủ hộp **100%**; đủ **24/24 frame = 100%** số frame được giao. Mỗi phần có 69–92 hộp trong phạm vi. Kết quả theo xác nhận Lead: 0 lỗi/318 hộp và 0/24 frame phát hiện E5. Có 13 Truck/Bus và 101 hộp >30–50 m; 10 hộp L3 ngoài 50 m được báo riêng, không tính mẫu số.
2. Dương có đường cơ sở và mục tiêu cụ thể: **4/69 × 10 = 0,58 E8/10 hộp**, mục tiêu **≤0,3**. Kết quả cuối L2 được xác nhận là **0/69** trên toàn bộ sáu frame QC5; chưa suy thành đạt 100% mục tiêu tác giả vòng 2 vì khác stage so với snapshot T.
3. Script đã chạy trên **8 snapshot T/K1 vòng 1**, recall **9/19 = 47,4%**, precision tối thiểu **9/104 = 8,7%**; không dùng K2 để đo lỗi đã sửa. Bộ luật và số đo có nguồn; việc áp dụng gate và mức cải thiện ở **12 snapshot r2** còn cần file theo lượt từ máy tác giả.

Kết luận nhóm: **đã nghiệm thu QC5 không phát hiện lỗi trên toàn bộ lô trong phạm vi 50 m**. Kiểm toàn bộ thay cho bốc mẫu; không gán seed hồi tố. Nguồn snapshot/gate từng lượt r2 và Gold trình bày riêng trong `decision.md` và `gold_report.md`; không sửa audit gốc để lấp phần thiếu hồ sơ.
