# Hoàn tất phần còn lại · NHOM47

[Exit ticket cá nhân](exit-ticket.html) · [Gom file và nộp nhanh](NOP_NHANH.md). Phiếu exit ticket lưu nháp riêng theo tên, không chấm hoặc chọn đáp án thay người làm.

Hiện đã đủ vòng 1, checks.py sáu luật, số đo script và present.pdf năm slide. Đã gom đủ vòng 2 L1 và L2; còn sáu CSV r2 T/K1/K2 của L3/L4. ZIP current của Hùng/Hạ trong Downloads chưa chứa các file này; cần snapshot và căn cứ từng lượt từ máy tác giả, không cần gán lại chỉ để chuyển file. QC5 **0/318 hộp, 0/24 frame E5** là xác nhận lịch sử trên nhãn r1 K2; sau khi mở lại QC L1 và nhận nhãn mới, không tự chuyển kết quả đó sang v1 mới. Bản ban đầu 109 hộp/tám frame giữ nguyên trong lịch sử. Không cần thêm qc5.pdf nếu dùng decision.md.

## Vòng 2 trên máy tác giả

| Phần việc | Tác giả | K1 | K2 |
| --- | --- | --- | --- |
| L1 | HAI | HUNG | DUONG |
| L2 | DUONG | HA | HUNG |
| L3 | HUNG | HAI | HA |
| L4 | HA | DUONG | HAI |

Nhóm xác nhận guideline v1 và sáu luật hỗ trợ QC trước sử dụng. Mở đúng task đang có bản r1 K2, kiểm/sửa theo v1; không import lại pre-label, không inference lại. L2 kiểm lại hai ca thiếu Bus đã ghi. Sau mỗi lượt: Save, audit lỗi thực tế, gate, snapshot. Không xuất liên tiếp T/K1/K2 từ một trạng thái nếu chưa có ba lượt thực hành.

Ví dụ lượt tác giả của Hải; đổi $Part và $Role theo người thực hiện, công cụ kiểm operator theo lịch:

```powershell
$env:PYTHONUTF8 = '1'
$Part = 'L1'
$Role = 'T'
$row = Import-Csv ket-qua/schedule_r2.csv | Where-Object lat -eq $Part
$Author = $row.T
$Operator = $row.$Role
$Stage = 'r2_' + $Role
$CvatUser = Read-Host 'Username CVAT trên máy tác giả'
$DataVF = Read-Host 'Đường dẫn Data-VF'
# Chạy sau khi đã kiểm thật, Save xong và Lead xác nhận bộ luật dùng làm gợi ý:
.venv/Scripts/python.exe scripts/day24_helper.py gate --part $Part --author $Author --stage $Stage --operator $Operator --user $CvatUser --data $DataVF --checks ket-qua/checks.py --rules-approved --saved
```

Nếu gate báo còn cờ, mở đường dẫn flags mà terminal in ra, xem từng hộp. Sửa thật rồi chạy lại, hoặc lập decisions CSV đúng schema `frame,box_id,ma_loi,luat,action,reason,reviewer` với `action=keep` và lý do người kiểm thực sự quan sát. Không tự điền cùng một lý do cho mọi cờ. Chạy lại gate kèm `--decisions` trỏ file vừa ghi. Khi gate chấp nhận:

```powershell
.venv/Scripts/python.exe prep/snapshot_quick.py --part $Part --round 2 --role $Role --operator $Operator --saved --user $CvatUser
```

K1/K2 vẫn ghi audit tại công cụ audit local, chọn vòng 2 và đúng vai/người. Snapshot và audit nằm trên máy tác giả; thành viên push đúng phần việc của mình. Lead gom bằng helper như vòng 1.

## QC5 và nộp

Lượt kiểm toàn bộ 24 frame trước đây giữ nguyên làm lịch sử. Đối với v1 mới, sau đủ bốn bản r2 K2 cần khóa hash/commit và ghi nhận phạm vi QC thực tế trên đúng phiên bản cuối. Công cụ bốc mẫu dưới đây chỉ chuẩn bị mẫu chưa kiểm, không ghi kết quả thay người kiểm. Khi thực sự bốc mẫu, lưu danh sách frame khó Coach chỉ định vào `local/qc5-hard-frames.txt`; không tự gọi frame nhóm chọn là Coach chỉ định.

```powershell
$V1Commit = git rev-parse HEAD # Commit đã chứa đúng bốn r2 K2, schedule_r2 và guideline_v1
$SampleDir = 'local/qc5_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
.venv/Scripts/python.exe prep/qc5_sample.py --output $SampleDir --hard-frames local/qc5-hard-frames.txt --hard-frame-source 'Điền căn cứ thực của danh sách frame khó' --seed NHOM47-QC5-20261211 --v1-commit $V1Commit
```

Seed trên là đề xuất nhóm cho QC5, không phải seed Coach. Thuật toán xếp hạng SHA256 trên JSON `[seed, phần việc, frame, id]`, lấy không hoàn lại: ≥10 mỗi phần, ≥6 hộp ở frame khó, Truck/Bus và dải >30–50 m nếu có, rồi bù đến ≥60. Thiếu quota, sai bản khóa hoặc đã có thư mục đầu ra thì dừng. Chỉ nhận v1 r2 K2; không lấy r1 thay. Manifest lưu seed/hash/commit/phạm vi và trạng thái `UNREVIEWED`.

Mở `qc5.csv` trong thư mục mẫu, quan sát từng hộp và điền kết quả thật. `box_id` là khóa CSV của đề; dùng `locators.csv` (class/tâm/frame) để tìm vật trong CVAT, rồi đối chiếu Copy object URL. Số Objects trên UI không đồng nhất khóa CSV. `qc5-frames.csv` chốt một frame mỗi phần, ưu tiên thưa/không hộp; các trường kết quả vẫn trống. Quét cả frame để tìm E5, không chỉ xem hộp trong mẫu. Chỉ đưa phiếu đã kiểm vào `ket-qua/`; giữ manifest và bản mẫu gốc để đối chiếu. Có thể mở docs/qc5.html để tính quyết định theo số liệu đã ghi. Không tự đánh tất cả hộp là đúng từ kết quả vòng 1.

Ghi Decision từ kết quả mẫu/quét thực. Gold chỉ dùng số Coach cung cấp; chưa có thì ghi đúng giới hạn. Cập nhật PDF bằng số liệu vòng 2/QC5/Gold khi có. Chạy round-1, qc, submit; chỉ chốt hoàn thành khi đọc cả nội dung và checkpoint. PR #1 đã merge theo Lead duyệt; phần bổ sung đi PR tiếp theo, không tự merge. Từng người nộp URL fork lên LMS.
