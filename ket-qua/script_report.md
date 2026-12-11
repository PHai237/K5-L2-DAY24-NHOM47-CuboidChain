# Script report · NHOM47

Số đo thực từ `scripts/script_eval.py` trên tám snapshot T/K1 vòng 1 của L1–L4. Không đo trên K2. Cờ script là gợi ý cần người kiểm xác nhận; không phải audit tự động.

- SHA256 checks.py: `c9ab12914007f6720e0a020e62d53af0efbb01c46b5890a64b24ed47b1fd3307`.
- SHA256 audit vòng 1: `42f78f94947851bc3f55c9461d8b12dcc391b0e87bb157904e6c8167474ef54d`.
- Khớp: **9**; audit so được: **19**; cờ duy nhất: **104**.
- Recall: **9/19 = 0.474**. Precision tối thiểu theo audit: **9/104 = 0.087**.
- Hai dòng E5 không có box ID được evaluator báo ngoài mẫu; không cộng chúng vào mẫu số recall so hộp.
- L1 có cung cấp hàng đợi gợi ý script; không mô tả toàn bộ bộ audit như đánh giá mù độc lập.

## Theo mã lỗi

| Mã | Audit so được | Cờ | Khớp | Recall | Precision tối thiểu |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 | 4 | 1 | 1 | 0.25 | 1.0 |
| E2 | 6 | 64 | 6 | 1.0 | 0.094 |
| E3 | 1 | 22 | 1 | 1.0 | 0.045 |
| E4 | 2 | 3 | 1 | 0.5 | 0.333 |
| E8 | 6 | 14 | 0 | 0.0 | 0.0 |

## Sáu luật và căn cứ

| Luật | Căn cứ / giới hạn | Cờ | Khớp audit | Precision tối thiểu |
| --- | --- | ---: | ---: | ---: |
| R_DAY | Gốc: khoảng hở đáy >0,30 m; audit E2 L3. Ground có thể sai trên dốc. | 64 | 6 | 0.094 |
| R_SIZE | Gốc: khoảng kích thước tham chiếu; audit E3 L3. Không tự co hộp để hết cờ. | 22 | 1 | 0.045 |
| R_PTS | Gốc: <5 điểm, chỉ nhắc kiểm E6; ít điểm không chứng minh hộp ma. | 0 | 0 | null |
| R_AXIS_DIMENSIONS | Mới: dài/rộng xe đảo và hoán đổi lại khớp khoảng tham chiếu; audit Bus L3. Không phát hiện ngược đầu 180°. | 1 | 1 | 1.0 |
| R_CLASS_DIMENSIONS | Mới: Car quá cao, không khớp kích thước Car nhưng khớp xe lớn; audit E4 L3. Camera quyết định công năng. | 3 | 1 | 0.333 |
| R_OCCLUSION_GEOMETRY | Mới: hộp gần che bề rộng góc nhìn và ≥50% chiều cao hộp xa; audit E8 là căn cứ nghiên cứu. Không phát hiện cây/rào chưa gán nhãn. | 14 | 0 | 0.0 |

Ba luật mới đã có test synthetic bắt được ca mục tiêu và các ca phải bỏ qua. Luật occlusion hiện có 14 cờ nhưng 0 khớp audit: chưa có ví dụ bắt đúng trên VF được xác nhận; chưa đạt yêu cầu ví dụ thật cho luật này. Không gọi 14 cờ đó là cờ nhầm khi chưa kiểm bằng mắt.

## Ví dụ khớp audit

| Snapshot | Frame | ID nguồn | Mã | Luật |
| --- | --- | --- | --- | --- |
| r1_L3_K1.csv | s03f24 | 8272 | E2 | R_DAY |
| r1_L3_T.csv | s01f57 | 8428 | E4 | R_CLASS_DIMENSIONS |
| r1_L3_T.csv | s04f29 | 8440 | E1 | R_AXIS_DIMENSIONS |

Ví dụ cờ nhầm được người kiểm xác nhận: chưa cung cấp, không tự điền. File cờ chi tiết giữ local, không commit.

## Lệnh tái lập

```powershell
.venv/Scripts/python.exe scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --data-vf data/Data-VF --round 1 --schedule ket-qua/schedule.csv --out local/eval_r1_new.json --flags-out local/eval_r1_new_flags.csv
```

Dùng tên mới cho mỗi lần đo. `null` chỉ khi mẫu số bằng 0; chưa đo thì không thay bằng 0. Lead báo nhóm đã kiểm xong; chưa có snapshot/audit/gate vòng 2 để đo theo từng lượt. Sáu luật chỉ sinh cờ, không thay guideline hay tự sửa nhãn. Các luật PCA/duplicate nghiên cứu trước đây vẫn không được dùng trên VF.

Hai dòng audit L4 ghi E1 mức nhẹ, dùng Rule ID về đáy và mô tả “hơi lệch”; cần người kiểm làm rõ góc và Rule ID vì E1 theo bảng Day 24 dùng mức chính/nặng. Giữ nguyên dòng gốc, không tự sửa bằng chứng hoặc mức.
