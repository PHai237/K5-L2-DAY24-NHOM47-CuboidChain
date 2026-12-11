> Lưu vết Phase 0/1. Phase 2 đã được Lead cho phép tự phân bổ và push; dùng [workflow hiện hành](PHASE2_WORKFLOW.md). Các bước chờ frame Coach trong tài liệu cũ đã được thay thế.

# Day 24 — lệnh chuẩn bị và chạy khi Coach phát đề

> Lưu lịch sử Phase 0. Từ Phase 1 dùng [workflow hiện hành](PHASE1_WORKFLOW.md): mã vai HAI/DUONG/HUNG/HA, data-check, prelabel CPU và QC gate mới. Các trạng thái chưa cài/không đọc được API bên dưới là ghi nhận cũ. PDF PENDING đã chuyển ra local, không commit.

Phase 0 không phải nghiệm thu. Nhóm đã chốt NHOM47/L2, thứ tự Hải – Dương – Hùng – Hạ; L1–L4 theo thứ tự này khi có frame. Lead xác nhận Coach cho phép AI trên synthetic. SEED, frame, task ID, kết quả người kiểm và Gold hiện `PENDING`.

## Mở môi trường

Chạy từ gốc repo bằng PowerShell. Dùng UTF-8 vì requirements và output có tiếng Việt; không cần đổi execution policy hay activate venv.

```powershell
$env:PYTHONUTF8 = '1'
$py = (Resolve-Path '.\.venv\Scripts\python.exe').Path
& $py -X utf8 scripts/day24_helper.py --help
& $py -X utf8 scripts/day24_helper.py setup
& $py -X utf8 -m unittest discover -s tests -v
```

Nếu dựng lại môi trường: `py -3.11 -m venv .venv`, rồi `& $py -X utf8 -m pip install -r requirements.txt -c prep/constraints.txt`. Pin SDK 2.83.0 dựa trên checkout CVAT hiện có; phải xác minh API thật trước thao tác task. Không tự update CVAT hoặc tải model.

Khởi động Docker Desktop bằng giao diện khi máy đủ RAM, giữ nguyên stack cũ. Phase 0 chưa đọc được daemon/API; lệnh khởi động tự động đã bị bộ duyệt từ chối. Không chạy `compose up` từ thư mục sao lưu hoặc tạo stack mới. Stack hiện tại tìm thấy ở Ubuntu `/home/phai237/cvat-day2` (git v2.83.0); chỉ sau khi daemon chạy, kiểm `docker ps -a` và `docker compose ls` để xác định container thuộc stack nào. Không `down`, `rm`, `prune`, `--replace`, migration hoặc reset database.

```powershell
Invoke-RestMethod 'http://localhost:8080/api/server/about'
$DataVF = Read-Host 'Đường dẫn Data-VF chính thức đã kiểm'
$CvatUser = Read-Host 'Tên đăng nhập CVAT local'
& $py -X utf8 check_setup.py --cvat-url http://localhost:8080 --cvat-user "$CvatUser" --data-vf "$DataVF"
```

Mật khẩu nhập kín khi script hỏi, không lưu vào repo hoặc dòng lệnh. Không dùng kết quả `setup` không đối số làm bằng chứng đăng nhập/API/data đã đạt. Kiểm cấu trúc đầy đủ Data-VF bằng công cụ Day 14; `check_setup.py` chỉ tìm thấy ít nhất một BIN, không phải kiểm toàn bộ gói.

## Chốt phiên khi nhận đủ đề

Lead lưu **đúng thứ tự 24 mã** Coach cấp vào `local/frames.txt`, mỗi dòng một mã; không lấy frame Day 14 để thay. Coach cấp SEED nhưng `session.py` không dùng SEED để chọn frame: script chỉ chia danh sách có sẵn, sáu frame liên tiếp mỗi người. SHA256 là SHA của `"\n".join(frames) + "\n"` sau chuẩn hóa, khác hash byte của file CRLF/BOM.

```powershell
$Seed = Read-Host 'SEED Coach vừa cấp'
& $py -X utf8 scripts/day24_helper.py session --frames local/frames.txt --seed "$Seed" --members Hải Dương Hùng Hạ --coach-assigned
```

Lệnh gọi `session.py` gốc cho hai vòng, tạo `schedule.csv`, `schedule_r2.csv` và receipt riêng `local/session_manifest.json`; không cho thay phiên khi đã có lịch/snapshot. Chép SEED, SHA và lịch vào `ket-qua/session.md`, ghi vai phụ trách được Lead chốt. Vòng 2 giữ T/frame và đổi K1/K2. Không tự gán vai phụ trách hoặc chữ ký.

## Từng phần việc trên máy tác giả

Ví dụ dưới dùng L1/Hải. L2/Dương, L3/Hùng và L4/Hạ chạy trên máy tác giả tương ứng với cùng lịch nhóm; K1 và K2 đến máy đó. Chỉ chuyển snapshot CSV/audit được phép, không chuyển task sang máy người kiểm. Trước khi export cần Save và chờ CVAT báo lưu xong.

```powershell
$Part = 'L1'
$Author = 'Hải'
$Day14 = (Resolve-Path 'local/day14-tools').Path
& $py -X utf8 scripts/day24_helper.py frames --part "$Part"
# Chỉ chạy nếu Coach chưa chuẩn bị task; đây là thao tác tạo task thật.
& $py -X utf8 scripts/day24_helper.py task-create --part "$Part" --author "$Author" --day14 "$Day14" --python "$py" --data "$DataVF" --user "$CvatUser"
$TaskId = Read-Host 'Task ID thật từ URL CVAT'
& $py -X utf8 scripts/day24_helper.py bind --part "$Part" --author "$Author" --task "$TaskId" --user "$CvatUser"
```

`task-create` gọi Day 14 `vf_cvat.py prelabel --task A --frames ...` để tạo task rỗng; tên do script Day 14 thêm tiền tố/hậu tố. Không suy task ID từ tên. Nếu task đã có, bỏ bước tạo và bind task Coach cấp. Bind kiểm 3D, size=6, đúng sáu frame, năm lớp cuboid, Shape. **Người dùng vẫn mở cả sáu frame và camera để xác nhận**. Bind chỉ lưu metadata, không kiểm nhãn đúng.

## PointPillars

Chưa tìm thấy bản môi trường/weights/config Day 14 cũ; `local/day14-tools` chỉ là code Student mới clone, không có model. Không dùng config tốt nhất cũ trong memory làm config nhóm. Lead cần lấy bản thật hoặc cùng nhóm chọn cấu hình chung theo T2 (so chi phí trên một frame có tham chiếu người kiểm; không tune bằng Gold). Nếu không ai có config thì đề cho dùng mặc định, ghi rõ quyết định.

Sau khi có dữ liệu chính thức, đủ tài nguyên và môi trường Day 14:

```powershell
$Day14Python = Read-Host 'Đường dẫn python.exe môi trường Day 14 đã có torch CPU + SDK khớp server'
Push-Location "$Day14"
& "$Day14Python" -X utf8 scripts/pp_selftest.py --data "$DataVF"
Pop-Location
```

Selftest gốc có inference cố định `s05f40`; chỉ chạy sau khi kiểm gói dữ liệu và RAM. Chưa đo tốc độ trên máy này. MX450 đang disable; giữ nguyên, ưu tiên CPU khi đủ RAM hoặc task pre-label Coach đã chuẩn bị. Không tải weights/torch tự động qua helper. Nếu cần khôi phục: theo README Day 14, cài torch CPU vào venv riêng rồi `setup_pp.py`; đánh giá lại dung lượng/RAM trước khi tải. Không chạy song song inference và nhiều task CVAT.

Chạy từ gốc Day 14 trên **chính** file sáu frame helper đã tạo; dùng `--config <đường dẫn config thật đã chọn>` nếu có, bỏ tham số nếu nhóm chọn mặc định:

```powershell
$FrameFile = (Resolve-Path "local/frames_$Part.txt").Path
$Prediction = Join-Path (Resolve-Path local).Path "pp_$Part.json"
Push-Location "$Day14"
& "$Day14Python" -X utf8 scripts/pp_prelabel.py --data "$DataVF" --frames "$FrameFile" --out "$Prediction"
Pop-Location
& $py -X utf8 scripts/day24_helper.py convert --part "$Part" --input "$Prediction"
& $py -X utf8 scripts/day24_helper.py push --part "$Part" --author "$Author" --user "$CvatUser"
```

Push chỉ vào task trống đã bind. Nếu Coach đã nạp pre-label đúng, bỏ convert/push và xuất r0 ngay. Helper không kiểm nội dung dự đoán có đúng người/vật; đó là việc thực hành của nhóm. Các file prediction/pre-CSV nằm `local/`, không phải snapshot lịch sử.

## Xuất ngay sau từng lượt

```powershell
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r0 --user "$CvatUser" --saved
```

Sau mỗi lượt thật, chạy lại lệnh với stage theo thứ tự `r1_T`, `r1_K1`, `r1_K2`, `r2_T`, `r2_K1`, `r2_K2`. Không chạy cả chuỗi trên cùng một trạng thái nhãn. K1/K2 dùng tên tác giả ở `--author` vì đang ở máy tác giả. Helper gọi `export_snapshot.py`, kiểm CSV và ghi file mới theo tên đề (`r1_L1_T.csv` ...), kèm task ID/hash/đủ sáu frame metadata trong `local/receipts/`. Frame không có hộp không sinh dòng CSV; số frame xác minh từ API metadata, không đếm unique frame của CSV. Snapshot đã có thì dừng; thiếu bản của lượt cũ thì báo Coach, không tái dựng từ bản hiện tại.

## Gom audit, đo và checkpoint

Mỗi người ghi audit bằng mắt theo đúng template, mã E1–E8, `muc=nang/chinh/nhe`, `nguon_loi=T/K1/PL`, `da_sua=co/khong`; vòng 2 thêm `co_bi_script_co=co/khong`. E5 chưa có hộp để `box_id` trống; không đặt ID giả. Helper chưa chấp nhận E9/E10: nếu nhóm định nghĩa thêm, phải chốt ở T1, duyệt thay đổi helper tương ứng rồi mới gom. Không dùng mã tùy ý.

```powershell
& $py -X utf8 scripts/day24_helper.py merge-audit --round 1 --inputs local/audit_Hai_r1.csv local/audit_Duong_r1.csv local/audit_Hung_r1.csv local/audit_Ha_r1.csv --out local/audit_r1_merged.csv
```

Lệnh không sửa nội dung/dedup âm thầm và không ghi đè output. Sau khi Audit lead đọc lại, chép CSV đã xác nhận vào `ket-qua/audit_log_r1.csv`. Dùng tương tự cho vòng 2. Chưa có dòng audit không đồng nghĩa đã kiểm và không có lỗi.

Sau audit r1, nhóm chọn/kiểm luật, ghi căn cứ và tạo `ket-qua/checks.py` đủ ≥6 luật. Nghiên cứu synthetic ở `prep/QC_RESEARCH.md` chưa phải quyết định chọn luật. Đo bằng evaluator gốc:

```powershell
& $py -X utf8 scripts/day24_helper.py eval --round 1 --checks ket-qua/checks.py --data "$DataVF" --out ket-qua/script_eval_r1.json
& $py -X utf8 scripts/audit_report.py ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --out ket-qua/audit_report_r1.json
& $py -X utf8 scripts/day24_helper.py checkpoint round-1
```

Helper in `khop/audit_so_duoc` và `khop/co`; `null` giữ nguyên, không thay bằng 0. Số đo chỉ trên `_T` và `_K1`, kể cả phần việc không có audit. `precision_toi_thieu` chưa phải precision đã phân xử mọi cờ. Dùng `scripts/bev_viz.py` trên đúng snapshot để xem cờ không khớp; mọi ảnh dựng để trong `local/bev/`, không đưa vào PDF/public.

Vòng 2: CR `da_duyet` mới áp dụng; chốt chỉ số/mục tiêu cá nhân trước vòng 2. Sau Save/export, chạy luật trên snapshot vừa xuất, sửa rồi lưu bản mới đúng quy trình hoặc ghi rõ lý do giữ cờ trước khi chuyền. Snapshot vừa xuất là lịch sử: nếu cần thêm phiên sửa, đặt tên bản riêng trong `local/` và chỉ chốt snapshot lượt chính thức sau cổng QC; không ghi đè lịch sử. Đo round 2 với schedule_r2. Ghi số cờ trước/sau, phần việc, người kiểm, quyết định giữ/sửa và bằng chứng trong nhật ký cổng QC riêng.

```powershell
& $py -X utf8 scripts/day24_helper.py checkpoint qc
& $py -X utf8 scripts/day24_helper.py checkpoint submit
```

Phase 0 dự kiến các checkpoint **FAIL** vì chưa có lịch và snapshot thật. Không tạo CSV nhãn rỗng hoặc kết quả giả chỉ để checker pass. Checker chỉ kiểm cấu trúc, không xác nhận người kiểm, nội dung PDF, chữ ký, độ phủ hay Gold.

## QC5 và nộp sau buổi

Dùng checklist `ket-qua/rubric_checklist.md`. Khóa v1 K2, guideline, lịch, frame và commit khi Lead cho phép commit. QC5 và Gold phải dùng cùng bộ CSV đã khóa. Template PDF hiện chỉ chứa `PENDING`; dựng lại đủ 5 trang với số thật bằng nguồn slide, không ảnh VF/CVAT/BEV. Chỉ số chưa đo là `PENDING`, mẫu số thực sự bằng 0 mới là `null`.

Trước khi Lead duyệt nộp: kiểm danh sách `git diff --name-only`, `git ls-files --others --exclude-standard`, rồi danh sách staging nếu Lead cho phép stage. Không force-add dữ liệu ignored. `.gitignore` chỉ là hàng rào, không chứng minh PDF/JSON không chứa dữ liệu riêng. Không tự commit/push/merge hoặc gửi LMS trong Phase 0.
