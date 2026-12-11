# Task thử riêng cho T1

Hai frame được Lead xác nhận cho buổi thử: **s05f40, s01f47**, ngoài bộ 24 chính thức. Task thử tách riêng, không thuộc L1–L4, không thay `frames.txt`, lịch hoặc r0 chính. Chuẩn bị pre-label không đồng nghĩa nhóm đã gán thử hoặc chốt T1.

Chạy từ gốc repo bằng PowerShell. Nếu đã có task thử và receipt, mở job trong `task_receipt.json` để thực hành; không tạo lại, không chạy lại inference.

```powershell
$env:PYTHONUTF8 = '1'
$TrialFolder = 'local/t1/trial_' + (Get-Date -Format 'yyyyMMddTHHmmss')
.venv/Scripts/python.exe prep/t1_trial.py plan --data data/Data-VF --frames s05f40 s01f47 --out $TrialFolder
# Chỉ chạy bước sau khi Lead xác nhận đúng hai frame.
$CvatUser = Read-Host 'Tên đăng nhập CVAT local'
.venv/Scripts/python.exe prep/t1_trial.py run --folder $TrialFolder --confirm-frames s05f40 s01f47 --user $CvatUser
```

`plan` chỉ kiểm dữ liệu/revision, loại các frame trong bộ 24 và tạo trang camera local. `run` mới đăng nhập, chạy `pp_prelabel.py` CPU cấu hình mặc định, rồi dùng `vf_cvat.py prelabel` chính thức tạo task hai frame và nạp Shape. Không dùng `--replace`; không có lệnh sửa nhãn thủ công tự động. Mật khẩu chỉ nhập tại terminal, không lưu vào file.

Monitor hiện có chặn khởi chạy nếu RAM khả dụng <2 GiB và dừng tiến trình inference của chính nó khi RAM <0,75 GiB kéo dài 3 giây. Không tắt WorkChatMini, không đổi WSL/GPU. Prediction đã có thì tái dùng; không tự inference lại. Đối chiếu prediction/import, metadata hai frame, năm class, PCD và bảy camera/frame; export snapshot thử đầu bằng script chính thức. Task 88 và file phân bổ/r0 được đọc đối chiếu trước/sau, không ghi.

Trong thư mục riêng:

- `plan.json`, `frames_proposed.txt`, `camera_preview.html`: frame đã đề xuất; tạo plan không tự xác nhận frame.
- `prediction.json`, thư mục `cpu_*`: output model và đo tài nguyên thật.
- `task_receipt.json`: Task/Job/URL và kết quả xác minh tại thời điểm máy chuẩn bị task; thực hành lúc đó còn PENDING. Xác nhận thực hành sau này ghi riêng trong `ket-qua/t1_record.md`, giữ nguyên receipt ban đầu.
- `trial_prelabel_initial.csv`: snapshot thử ban đầu; không ghi đè, không đưa vào bộ snapshot lượt chính thức.

Sau khi mở job thử:

1. Xem tên frame trên CVAT; index được sắp từ điển nên có thể khác thứ tự đề xuất. Dùng `frames_api_order` trong receipt.
2. Dương cùng nhóm đọc sáu Rule ID; gán thử trên cả hai frame, kiểm Top/Side/Front và camera. Dùng Car/Truck để bàn ranh giới công năng; Pedestrian/Cyclist để bàn người dắt xe/người lái; xem occlusion và thưa điểm bằng ảnh thật. Không suy nhãn đúng từ số prediction.
3. Mỗi thành viên nêu ý kiến thật; điền `templates/t1_trial_record.md` hoặc bản riêng đã điền Task/Job. Ghi ca mơ hồ, Rule ID, quy tắc thống nhất và thời điểm chốt UTC+7. Những mục chưa quan sát vẫn PENDING.
4. Save nhãn thử sau thao tác của nhóm. Nội dung căn nhãn đã được Lead xác nhận áp dụng Day 14; phần thực hành vẫn cần ghi nhận thật trước khi chốt T1. Không tự chuyển nhãn thử vào Task 88.

Bản in guideline một trang:

```powershell
.venv/Scripts/python.exe prep/guideline_print.py --out local/t1/guideline_v0_print.html
```

Mở HTML rồi in A4 theo CSS có sẵn; kiểm page count sau khi đổi câu chữ. PDF nháp giữ local, không commit như hồ sơ đã hoàn tất. Không commit ảnh, BIN/PCD, prediction, receipt riêng hoặc nội dung prompt.
