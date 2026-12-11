# Hoàn tất phần còn lại · NHOM47

Hiện đã đủ vòng 1, checks.py sáu luật, số đo script và present.pdf 5 slide báo cáo hiện trạng. Lead báo đã rà nhãn, chưa lập danh sách QC5. Không cần thêm qc5.pdf nếu dùng decision.md; vẫn cần qc5.csv và qc5-frames.csv theo đề.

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

Sau đủ bốn bản r2 K2, khóa hash/commit v1. Lập mẫu ít nhất 60 hộp duy nhất, ít nhất 10 mỗi phần việc, các quota khoảng cách/class/frame khó theo đề; ghi kết quả quan sát từng hộp trong ket-qua/qc5.csv. Chốt ít nhất một frame mỗi phần việc và quét vật thiếu, ghi ket-qua/qc5-frames.csv. Có thể mở docs/qc5.html để tính quyết định theo số liệu đã ghi. Không tự đánh tất cả hộp là đúng từ kết quả vòng 1.

Ghi Decision từ kết quả mẫu/quét thực. Gold chỉ dùng số Coach cung cấp; chưa có thì ghi đúng giới hạn. Cập nhật PDF bằng số liệu vòng 2/QC5/Gold khi có. Chạy round-1, qc, submit; chỉ chốt hoàn thành khi đọc cả nội dung và checkpoint. Review PR #1 trước merge main; từng người nộp URL fork lên LMS.
