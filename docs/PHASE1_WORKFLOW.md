> Lưu vết Phase 0/1. Phase 2 đã được Lead cho phép tự phân bổ và push; dùng [workflow hiện hành](PHASE2_WORKFLOW.md). Các bước chờ frame Coach trong tài liệu cũ đã được thay thế.

# Day 24 — workflow hiện hành sau bootstrap Phase 1

NHOM47 · L2 · **HAI, DUONG, HUNG, HA** (đúng thứ tự). Vai phụ trách đề xuất: HAI script/điều phối, DUONG guideline, HUNG audit, HA QA; chờ nhóm xác nhận. T1 vẫn PENDING: cần hai frame thử và nhóm chốt guideline.

## 1. Mở môi trường trên máy tác giả

```powershell
$env:PYTHONUTF8 = '1'
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
$Day14 = (Resolve-Path 'local/day14-tools').Path
$DataVF = (Resolve-Path 'data/Data-VF').Path
$CvatUser = Read-Host 'Tên đăng nhập CVAT local'
& $py -X utf8 scripts/day24_helper.py setup --data "$DataVF" --user "$CvatUser"
& $py -X utf8 scripts/day24_helper.py data-check --data "$DataVF"
```

Lead bật Docker Desktop thủ công. Stack hiện tại là project `cvat` trong WSL `/home/phai237/cvat-day2`; runtime 2.83.0/SDK 2.83.0 đã kiểm ở Phase 1. Không dựng stack mới, nâng cấp, xóa task/DB/volume hoặc dùng `--replace`. Nếu proxy cũ không chạy, kiểm `docker inspect traefik` và `docker start traefik`; không recreate container. `cvat_vector` đang dừng, thao tác start đã bị bộ duyệt chặn; báo Lead nếu cần xử lý logging.

Mỗi máy cần venv/SDK/data receipt riêng. Mật khẩu nhập kín tại terminal. `prep/cvat_login_check.py` kiểm login/task API/metadata 3D, chỉ lưu receipt không chứa credential. `data-check` đọc toàn bộ gói bằng công cụ Day 14, kiểm 300 BIN hữu hạn, 2100 ảnh, 35 calibration và ghi hash local. Cấu trúc hợp lệ **chưa xác nhận đúng revision đề Day24**; Coach/Lead phải xác nhận trước sử dụng gói.

Nếu cần khôi phục từ ZIP chính thức: `& $py -X utf8 prep/data_vf.py data/Data-VF --archive "$env:USERPROFILE/Downloads/Data-VF.zip"`; script hỏi mật khẩu ZIP kín, từ chối ghi đè đích đã có, kiểm đường dẫn/CRC và whitelist dữ liệu VF. Không gửi mật khẩu hay file VF vào chat/AI.

Nếu đóng cửa sổ giữa chừng, chạy lại lệnh đó với `--resume`: file khớp size/CRC được tái dùng, file dở được bảo toàn trong `local/extraction_incomplete/` rồi mới thay bằng bản đọc đúng CRC từ archive. Giữ cửa sổ mở đến dòng `VALID`; thư mục có đủ tên sequence nhưng chưa có receipt hợp lệ vẫn chưa được dùng.

Venv hiện tại tương thích cả Day 24 và Day 14: torch CPU cài từ index chính thức, không cần venv thứ hai. Khi dựng lại, cài requirements Day24 + SDK pin, `pip install torch --index-url https://download.pytorch.org/whl/cpu`, rồi requirements Day14 + SDK 2.83.0. Chạy `scripts/setup_pp.py` từ gốc Day14. Giữ upstream commit ghim, không chỉnh source.

`pp_selftest.py` **không có `--data`** chỉ thử voxelization synthetic, rotated IoU và load model/weights. `--data` mới chạy inference cố định s05f40. Không suy ra chất lượng/thời gian xử lý VF từ selftest không-data. Không cần chạy lại inference nếu Coach đã có task/pre-label.

## 2. Nhận đề, sinh lịch — không tự chọn frame

Lưu đúng 24 mã Coach cấp theo đúng thứ tự vào `local/frames.txt`. Chưa có đề thì dừng ở đây.

```powershell
$Seed = Read-Host 'SEED nguyên văn Coach cấp'
& $py -X utf8 scripts/day24_helper.py session --frames local/frames.txt --seed "$Seed" --members HAI DUONG HUNG HA --coach-assigned
```

Lệnh gọi `session.py` gốc hai vòng; SHA256 chuẩn hóa `\n` được in để ghi vào `session.md`. Vòng 2 giữ tác giả/frame, đổi K1/K2. Helper chặn thay phiên/lịch/snapshot cũ. Chép lịch, nguồn đề và hash thật vào session; không điền task ID giả.

## 3. Từng phần việc trên máy tác giả

Ví dụ L1/HAI; L2/DUONG, L3/HUNG, L4/HA tương tự, trên máy của đúng tác giả. K1/K2 sang máy đó kiểm trực tiếp; không chuyển task.

```powershell
$Part = 'L1'
$Author = 'HAI'
& $py -X utf8 scripts/day24_helper.py frames --part "$Part"
```

Nếu Coach cấp task có pre-label: **ưu tiên bỏ tạo task/inference/import**, bind ID thật, kiểm sáu frame/camera rồi xuất r0. Nếu chưa có task, sau khi xác nhận gói và sáu frame:

```powershell
& $py -X utf8 scripts/day24_helper.py task-create --part "$Part" --author "$Author" --day14 "$Day14" --python "$py" --data "$DataVF" --user "$CvatUser"
$TaskId = Read-Host 'Task ID thật trong URL CVAT'
& $py -X utf8 scripts/day24_helper.py bind --part "$Part" --author "$Author" --task "$TaskId" --user "$CvatUser"
```

Task-create gọi script Day14, không dùng `--replace`. Bind kiểm local/3D/size=6/đúng frame/năm lớp cuboid/Shape, không kết luận chất lượng. Mở đủ sáu frame và camera bằng mắt. Receipt không thay xác nhận của người thao tác.

Chỉ khi task trống và cần pre-label mới:

```powershell
& $py -X utf8 scripts/day24_helper.py prelabel --part "$Part" --author "$Author" --day14 "$Day14" --data "$DataVF" --user "$CvatUser" --data-approved
& $py -X utf8 scripts/day24_helper.py convert --part "$Part" --input "local/pp_$Part.json"
& $py -X utf8 scripts/day24_helper.py push --part "$Part" --author "$Author" --user "$CvatUser"
```

`--data-approved` là người thao tác xác nhận Coach/Lead cho dùng đúng gói này; helper không suy ra từ hash. Nếu nhóm đã chọn config chung theo T2, thêm `--config <đường dẫn thật>`; nếu không ai có, nhóm có thể chốt mặc định theo đề, ghi lại. Không dùng config trong memory hay tune bằng Gold.

Helper kiểm hash sáu frame/camera/calib so với data-check, chặn task đã có nhãn, prediction cũ, thiếu weights và inference trùng bằng lock. Detector CPU chính thức xử lý tuần tự sáu frame, giới hạn thread trong tiến trình con. RAM trống mặc định cần ≥2 GiB; có thể đặt `--min-free-gib` sau đánh giá, tối thiểu 1 GiB. Đây là ngưỡng dự phòng, không phải benchmark bảo đảm không OOM. Giữ WorkChatMini/Zalo Web/Discord/Vencord, không tự tắt app hoặc bật MX450. Nếu helper dừng vì RAM thì chờ tài nguyên/Coach pre-label, không chạy vòng qua guard.

## 4. Snapshot sau từng lượt thật

Save và chờ CVAT báo lưu xong, rồi:

```powershell
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r0 --user "$CvatUser" --saved
```

Sau lượt thực tế tương ứng, dùng stage `r1_T`, `r1_K1`, `r1_K2`; không chạy liên tiếp trên cùng trạng thái nhãn. Helper tạo đúng tên `r0_L1.csv`, `r1_L1_T.csv`…, giữ lịch sử, lưu task/hash receipt local và chặn thiếu lượt trước. Không còn bản của lượt cũ thì báo Coach, không tái dựng từ hiện tại.

## 5. Audit, script, cổng QC vòng 2

Ghi mỗi lỗi thật vào đúng template; `muc=nang/chinh/nhe`, `nguon_loi=T/K1/PL`, `da_sua=co/khong`; vòng 2 thêm `co_bi_script_co`. E5 chưa có hộp để ID trống. Helper hiện hỗ trợ E1–E8, mã riêng cần nhóm chốt và sửa helper có review trước khi dùng.

```powershell
& $py -X utf8 scripts/day24_helper.py merge-audit --round 1 --inputs local/audit_HAI_r1.csv local/audit_DUONG_r1.csv local/audit_HUNG_r1.csv local/audit_HA_r1.csv --out local/audit_r1_merged.csv
```

Audit lead đọc lại rồi chép vào `ket-qua/audit_log_r1.csv`. Không tự dedup/sửa nội dung; helper chặn sai schema/vai/frame/ID và output đã có. Đổi `--round 2` với nguồn thật vòng 2. Header rỗng chỉ là template, không chứng minh đã kiểm.

Sau audit r1, nhóm chọn ≥6 luật và tạo `ket-qua/checks.py`; `prep/qc_candidates.py` vẫn là nghiên cứu synthetic. Thay guideline chỉ qua CR Coach duyệt. Trước khi chốt từng snapshot r2:

```powershell
& $py -X utf8 scripts/day24_helper.py gate --part "$Part" --author "$Author" --operator "$Author" --stage r2_T --checks ket-qua/checks.py --rules-approved --data "$DataVF" --user "$CvatUser" --saved
& $py -X utf8 scripts/day24_helper.py snapshot --part "$Part" --author "$Author" --stage r2_T --user "$CvatUser" --saved
```

Lặp stage `r2_K1`/`r2_K2` với `--operator` đúng lịch vòng 2. Gate xuất candidate **local** và cờ, không tạo snapshot lịch sử sớm. Còn cờ thì sửa trên CVAT/Save/chạy gate lại; nếu giữ cờ, tự ghi CSV `frame,box_id,ma_loi,luat,action,reason,reviewer` khớp mọi cờ hiện tại, `action=keep`, lý do cụ thể và người kiểm đúng; truyền `--decisions <file>`. Không tự ghi “đã sửa” khi cờ vẫn còn. Lưu mọi lần gate; snapshot chính thức chỉ được chốt nếu hash còn đúng bản đã qua gate và luật chưa đổi. Không thay kiểm bằng mắt bằng gate.

```powershell
& $py -X utf8 scripts/day24_helper.py eval --round 1 --checks ket-qua/checks.py --data "$DataVF" --out ket-qua/script_eval_r1.json
& $py -X utf8 scripts/day24_helper.py eval --round 2 --checks ket-qua/checks.py --data "$DataVF" --out ket-qua/script_eval_r2.json
& $py -X utf8 scripts/day24_helper.py checkpoint round-1
& $py -X utf8 scripts/day24_helper.py checkpoint qc
& $py -X utf8 scripts/day24_helper.py checkpoint submit
```

Evaluator gốc chỉ đo T/K1 mọi phần việc; không K2. Recall `khop/audit_so_duoc`, precision tối thiểu `khop/co`; giữ null khi mẫu số 0 và báo ngoài mẫu E5/ID thiếu. Cờ không khớp audit chưa tự thành false positive; xem đúng snapshot, ảnh dựng chỉ lưu local. Checkpoint hiện FAIL là đúng vì chưa có đề/snapshot/checks đã chọn và PDF thật.

QC5/Gold/present theo `ket-qua/rubric_checklist.md`; giữ cùng v1 K2 khóa cho QC5 và Gold. PDF PENDING để local; hồ sơ PDF thật chỉ bảng/biểu đồ/sơ đồ có số được phép. Không push/merge khi Lead chưa duyệt.
