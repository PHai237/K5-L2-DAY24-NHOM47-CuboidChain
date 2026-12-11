# DUONG · L2 · NHOM47

Luồng chạy nhanh Windows và form audit: [FAST_AUDIT](../FAST_AUDIT.md). Chạy `powershell -NoProfile -ExecutionPolicy Bypass -File .\member-ready.ps1`, chọn L2/DUONG trên máy Dương; tool tái dùng task/prediction/r0 đã có. Lịch/frame bên dưới giữ nguyên.

Tác giả: **DUONG**, thực hiện trên CVAT local của chính mình. Vai phụ trách đề xuất: **Guideline owner**, chờ nhóm xác nhận. Guideline v0 còn là bản nháp; T1 cần nhóm gán thử hai frame và thống nhất.

Sáu frame theo thứ tự phân bổ, không đổi hoặc lấy mẫu lại:

```text
s01f05
s02f06
s03f41
s01f46
s02f26
s03f06
```

SEED nhóm `NHOM47-DAY24-20261210`, không phải Coach cấp. SHA256 toàn bộ 24 frame: `aca897ef43811ff30c5b7abeb3b0d35e910a37270fafb201f86f6739a6323a0b`. CVAT sắp frame từ điển khi upload, helper ánh xạ theo tên; không dùng chỉ số CVAT làm mã frame VF.

| Vòng | Người đến kiểm L2 trên máy DUONG |
| --- | --- |
| 1 | K1 HUNG → K2 HA |
| 2 dự kiến | K1 HA → K2 HUNG |

| Vòng | Lượt DUONG sang máy tác giả khác |
| --- | --- |
| 1 | K1: sang máy HAI kiểm L1; K2: sang máy HA kiểm L4 |
| 2 | K1: sang máy HA kiểm L4; K2: sang máy HAI kiểm L1 |

Làm setup theo [workflow Phase 2](../PHASE2_WORKFLOW.md), gồm venv/SDK khớp server, clone Day14 đúng revision, CPU torch, setup weights và data-check. Giữ dữ liệu VF trên máy, kiểm revision theo manifest nhóm.

```powershell
$env:PYTHONUTF8 = '1'
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
$DataVF = (Resolve-Path 'data/Data-VF').Path
$Part = 'L2'
$Author = 'DUONG'
& $py -X utf8 scripts/day24_helper.py data-check --data "$DataVF"
& $py -X utf8 prep/allocation.py bootstrap --data "$DataVF"
& $py -X utf8 scripts/day24_helper.py frames --part "$Part"
& $py -X utf8 prep/run_cpu.py selftest --data "$DataVF"
& $py -X utf8 prep/run_cpu.py prelabel --data "$DataVF" --part "$Part"
# Một lệnh tương tác, nhập credential tại terminal:
# tạo task trống bằng vf_cvat.py -> bind -> prelabel.py push -> export_snapshot.py r0
& $py -X utf8 prep/cvat_bootstrap.py --part "$Part" --author "$Author" --data "$DataVF"
```

Sau mỗi lệnh kiểm `$LASTEXITCODE`; khác 0 thì dừng và xử lý lỗi, không chạy tiếp. Mặc định chính thức được giữ vì nhóm chưa chốt best_config. Chỉ một tiến trình inference; theo dõi RAM, không tự tắt ứng dụng/đổi GPU hoặc WSL. Nếu đã có task/pre-label hợp lệ thì bỏ inference và import, dùng bind/export trong workflow chung. Bootstrap từ chối task đã có nhãn để tránh nạp lại.

Task dự kiến `D14-DAY24-NHOM47-L2-A`, chỉ tạo trên máy DUONG. Kiểm đủ sáu PCD và mỗi frame bảy camera; năm class Car/Truck/Bus/Cyclist/Pedestrian; Shape, không Track. Task ID/Job ID thật: **PENDING**, chỉ ghi khi có receipt. Đối chiếu prediction/import/export, giữ nguyên `ket-qua/snapshots/r0_L2.csv` và hash. Kiểm bằng mắt vẫn do thành viên thực hiện.

Branch riêng: `member/duong-l2` từ `origin/prep/phase0`. Commit snapshot đúng tên phần việc của mình, audit riêng `ket-qua/audit_parts/r1_L2.csv` và `r2_L2.csv` theo nguyên schema `templates/audit_log_r*.csv`; chỉ thêm dòng quan sát thật. Không sửa lịch, manifest, audit tổng hoặc file người khác. Push branch riêng, mở PR vào `prep/phase0`; Lead review và gom audit bằng helper. Không tự merge main.

Sau lượt T/K1/K2 thật, Save rồi xuất đúng snapshot bằng helper (lệnh ở workflow). K1/K2 kiểm trực tiếp trên máy tác giả, ghi audit ngay; không chuyển task. Chưa tạo snapshot T/K1/K2, QC5 hay chữ ký trước lượt thật.
