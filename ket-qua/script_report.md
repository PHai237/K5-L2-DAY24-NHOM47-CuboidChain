# Script report · NHOM47

PENDING — chưa có số đo lab. Nghiên cứu synthetic ở `prep/QC_RESEARCH.md` không được cộng vào số đo thực tế. `checks.py` chính thức chưa chọn, chờ audit r1 và nhóm duyệt.

| Vòng / bộ CSV | Hash checks.py / guideline | Khớp (tử số) | Audit so được (mẫu recall) | Cờ duy nhất (mẫu precision) | Recall | Precision tối thiểu | Audit ngoài mẫu / lý do |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1: T và K1 mọi phần việc | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| 2: T và K1 mọi phần việc | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |

`recall=khop/audit_so_duoc`, `precision_toi_thieu=khop/co`. Mẫu số thực sự bằng 0: giữ `null` và giải thích. Chưa đo: PENDING. Không dùng K2 để đo recall lỗi đã sửa. Giữ kết quả theo mã lỗi (audit/co/khop và hai tỷ lệ) và theo luật (co/khop/precision) từ evaluator gốc; dedup tổng không nhân lỗi vì nhiều luật cùng bắt.

| Rule ID (≥6 sau lựa chọn) | Căn cứ audit r1 / CR | Điều kiện và ngưỡng | Cờ / khớp / precision | Giới hạn, ca bỏ sót |
| --- | --- | --- | --- | --- |
| PENDING | PENDING | PENDING | PENDING | PENDING |

Ví dụ thực tế: tối đa 3 cờ đúng, 2 cờ nhầm; nếu thiếu ghi đúng số ca có thật. Mỗi ca ghi snapshot/frame/ID/mã/luật/bằng chứng/phân xử. Chưa có ca: PENDING. Cờ không khớp audit phải xem đúng snapshot trước khi kết luận nhầm. Synthetic minh họa riêng: PENDING lựa chọn nhóm, không coi là ca lab.

Cổng vòng 2: PENDING nhật ký số cờ trước/sau, cờ giữ lại, lý do và ai kiểm trước khi chuyền. Lệnh đo, exit code và các receipt: PENDING.
