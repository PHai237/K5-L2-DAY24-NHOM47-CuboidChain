# Phase 2 · NHOM47 · workflow hiện hành

> Phase 2.1: dùng [entrypoint thành viên, snapshot nhanh và form audit local](FAST_AUDIT.md) để tái dùng trạng thái đã có. Các lệnh thủ công dưới đây vẫn hợp lệ cho lần đầu; không chạy lại inference L1 hoặc ghi đè r0.

Lead cho phép tự phân bổ 24 frame và push lên fork Public ngày 10/12/2026. Phân bổ đã khóa tại [allocation](../ket-qua/allocation.md); SEED nhóm `NHOM47-DAY24-20261210`, không phải Coach cấp. Không lấy mẫu lại. Mỗi người dùng CVAT local trên máy của mình; K1/K2 đến máy tác giả. T1 vẫn cần hai frame thử và nhóm chốt guideline/vai phụ trách.

## Dựng môi trường trên máy thành viên

Clone fork `https://github.com/PHai237/K5-L2-DAY24-NHOM47-CuboidChain.git`, fetch rồi tạo branch riêng từ `origin/prep/phase0`: `member/duong-l2`, `member/hung-l3`, `member/ha-l4`. Không làm L2–L4 trên máy Hải. Mở Docker Desktop thủ công và dùng stack CVAT hiện có. Kiểm `/api/server/about`; SDK phải cùng nhánh server, không tự nâng CVAT hay xóa dữ liệu.

Các lệnh dưới chạy từ gốc repo Day24; kiểm `$LASTEXITCODE` sau mỗi lệnh, khác 0 thì dừng. Tận dụng venv/Day14/data đã có nếu tương thích, không clone/tải lại khi hợp lệ.

```powershell
$env:PYTHONUTF8 = '1'
# Chỉ khi chưa có venv tương thích:
py -3.11 -m venv .venv
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
& $py -m pip install -r requirements.txt 'cvat-sdk==2.83.0'
& $py -m pip install torch --index-url https://download.pytorch.org/whl/cpu
# Chỉ khi chưa có local/day14-tools:
git clone https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel local/day14-tools
git -C local/day14-tools checkout d86c24f47036ef0d261c02e0b45ce086ce37c525
& $py -m pip install -r local/day14-tools/requirements.txt 'cvat-sdk==2.83.0'
$Day14 = (Resolve-Path 'local/day14-tools').Path
Push-Location -LiteralPath $Day14
& $py -X utf8 scripts/setup_pp.py
Pop-Location
& $py -m pip check
```

Trên máy Hải venv đã sẵn sàng; không cần cài lại. Giữ MX450 disable, không cài CUDA. Trước tải weights kiểm RAM/dung lượng; chạy tuần tự, không tự tắt WorkChatMini hoặc ứng dụng khác. Monitor chặn khởi chạy khi RAM khả dụng <2 GiB và dừng riêng cây tiến trình inference nếu RAM <0,75 GiB liên tục 3 giây. Khi dừng, giữ log, không đổi config/frame để lách lỗi.

Data-VF lấy từ nguồn chính thức của Coach, giữ local. Có thể dùng thư mục có sẵn thay vì copy. Nếu cần giải nén ZIP mã hóa, nhập mật khẩu tại terminal local bằng `prep/data_vf.py`; xem workflow Phase1 về resume. Không gửi VF cho AI ngoài.

```powershell
$DataVF = (Resolve-Path 'data/Data-VF').Path
& $py -X utf8 scripts/day24_helper.py data-check --data "$DataVF"
# Kiểm revision trùng manifest nhóm và khôi phục session local; KHÔNG lấy mẫu lại:
& $py -X utf8 prep/allocation.py bootstrap --data "$DataVF"
$CvatUser = Read-Host 'Tên đăng nhập CVAT local'
& $py -X utf8 scripts/day24_helper.py setup --data "$DataVF" --user "$CvatUser"
```

`data-check` kiểm tất cả BIN/ảnh/calibration và hash; `bootstrap --data` so hash manifest toàn gói với revision đã khóa. Nếu khác phải báo Lead; không tự đổi frame. Hai lịch đã public, helper tạo session riêng mà không ghi lại lịch.

## Task và r0 trên máy tác giả

Chọn đúng cặp `$Part`/`$Author` trong [TEAM](../ket-qua/TEAM.md). Hướng dẫn riêng: [DUONG/L2](handoff/DUONG_L2.md), [HUNG/L3](handoff/HUNG_L3.md), [HA/L4](handoff/HA_L4.md).

```powershell
$Part = 'L1'       # L2 / L3 / L4 trên máy thành viên tương ứng
$Author = 'HAI'    # DUONG / HUNG / HA
& $py -X utf8 scripts/day24_helper.py frames --part "$Part"
& $py -X utf8 prep/run_cpu.py selftest --data "$DataVF"
& $py -X utf8 prep/run_cpu.py prelabel --data "$DataVF" --part "$Part"
& $py -X utf8 prep/cvat_bootstrap.py --part "$Part" --author "$Author" --data "$DataVF"
```

Selftest có `--data` chạy frame cố định s05f40 chính thức, không thêm frame đó vào phần việc. Monitor ghi thời gian, RAM hệ thống, CPU/RSS của cây tiến trình và tình trạng API vào `local/evidence/phase2/`. Không ghi đè log/prediction/r0 đã có. Chưa có best_config chung nên dùng nguyên `Config()` mặc định (4 passes), không tuning hoặc đổi threshold dựa vào kết quả sáu frame.

Bootstrap hỏi user/password kín một lần; giữ password trong RAM và môi trường tiến trình con chính thức, không ghi vào file, dòng lệnh hay receipt. Nó gọi helper → `vf_cvat.py prelabel` tạo task trống đúng sáu frame và 5 class, xác minh PCD/7 camera qua API, bind ID thật, `prelabel.py to-csv/push`, rồi `export_snapshot.py` lấy r0. Đối chiếu toàn bộ tập frame/class/hình học/occlusion ở độ chính xác 5 chữ số; ID p<n> được server cấp lại thành ID thật. Không dùng `--replace`, không chỉnh cuboid thay tác giả. Receipt task/job/count/hash nằm local.

**Nếu đã có task với pre-label hợp lệ:** bỏ selftest/inference/tạo/import không cần thiết. Kiểm sáu frame, media, 5 lớp và Shape, bind ID thật rồi export r0. Bootstrap từ chối task có nhãn để tránh nạp lại; dùng các bước riêng sau:

```powershell
$TaskId = Read-Host 'Task ID thật'
& $py -X utf8 scripts/day24_helper.py bind --part "$Part" --author "$Author" --task "$TaskId" --user "$CvatUser"
# Sau khi kiểm task và xác nhận nhãn đã lưu:
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r0 --saved --user "$CvatUser"
```

Nếu cần từng bước riêng cho task trống, helper có `task-create`, `convert`, `push`, `snapshot`; xem `--help`. Tạo task bằng Day14 `--frames local/frames_L<n>.txt`, không dùng cơ chế chọn frame Day14. API order thường từ điển, khác thứ tự lấy mẫu; luôn ánh xạ theo tên.

## Các lượt người thực hiện, QC và audit

Mở đủ sáu frame, kiểm camera/Top/Side/Front; Hải và thành viên tự căn nhãn, xử lý ca mơ hồ theo guideline đã chốt. Save sau mỗi lượt thật, sau đó chạy ví dụ:

```powershell
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r1_T --saved --user "$CvatUser"
# K1 rồi K2 sang máy tác giả, kiểm thật, ghi audit, Save và xuất lần lượt:
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r1_K1 --saved --user "$CvatUser"
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r1_K2 --saved --user "$CvatUser"
```

Snapshot xuất thành `r1_L<n>_T/K1/K2.csv`, không ghi đè. Audit riêng từng phần việc dùng header nguyên bản từ `templates/audit_log_r1.csv`/`audit_log_r2.csv` vào `ket-qua/audit_parts/r1_L<n>.csv`/`r2_L<n>.csv`. ID audit phải thuộc snapshot **trước** lượt kiểm (E5 có thể chưa có box). Không ghi “không lỗi”, thời gian hoặc chữ ký giả.

HUNG/Lead gom sau review bằng `merge-audit --round 1 --inputs <các audit_parts thật> --out local/audit_r1_review.csv`, đọc lại rồi đưa vào audit tổng; không cho các thành viên cùng sửa audit tổng. Chỉ chốt luật sau audit vòng 1, mọi thay đổi guideline qua CR và Coach duyệt. Các luật synthetic trong `prep/qc_candidates.py` chưa phải `checks.py` chính thức.

```powershell
& $py -X utf8 scripts/day24_helper.py eval --round 1 --checks ket-qua/checks.py --data "$DataVF" --out local/eval_r1_001.json
& $py -X utf8 scripts/day24_helper.py checkpoint round-1
# Vòng 2: operator phải đúng lịch, thay T bằng K1/K2 tương ứng.
$Operator = $Author
& $py -X utf8 scripts/day24_helper.py gate --part "$Part" --author "$Author" --stage r2_T --operator "$Operator" --checks ket-qua/checks.py --rules-approved --saved --data "$DataVF" --user "$CvatUser"
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r2_T --saved --user "$CvatUser"
& $py -X utf8 scripts/day24_helper.py checkpoint qc
& $py -X utf8 scripts/day24_helper.py checkpoint submit
```

Gate còn cờ thì xử lý nhãn rồi chạy lại; cờ giữ cần CSV decisions có frame,box_id,ma_loi,luat,action,reason,reviewer; action=keep, lý do và reviewer đúng lượt. Gate khóa hash checks/snapshot, không thay kiểm bằng mắt. Eval giữ numerator/denominator/null chính thức, dùng T/K1 trước sửa, không dùng K2 để đo recall lỗi đã sửa. Các checkpoint cuối sẽ còn thiếu hồ sơ trước thực hành thật; không tạo hồ sơ giả để PASS.

## Push tránh xung đột

Mỗi thành viên chỉ stage snapshot/audit phần việc của mình và báo cáo cá nhân thật, xem `git diff --cached` trước commit. Chạy toàn bộ test với `$env:PYTHONUTF8='1'; & $py -X utf8 -m unittest discover -s tests -v`. Các tiến trình con của tests chính thức cần biến UTF8 này trên Windows.

Push branch `member/<author>-<part>`, mở PR vào `prep/phase0`. Lead review, gom audit/tài liệu chung; PR `prep/phase0` vào `main` để Lead duyệt, chưa merge. Không stage `local/`, `data/`, prediction JSON, BIN/PCD/media/weights/credentials/Gold. Giữ r0 và mọi snapshot cũ nguyên byte. Không commit PDF PENDING như hồ sơ hoàn thành.
