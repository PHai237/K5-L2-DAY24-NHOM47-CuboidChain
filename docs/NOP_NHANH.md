# Nộp phần đã thực hiện · NHOM47

Mỗi người mở `docs/exit-ticket.html`, chọn tên, tự trả lời 3 câu, tải TXT hoặc in PDF rồi gửi riêng theo kênh Coach thu. Không dùng `ngay-24/phieu-ca-nhan.md` thay exit ticket; đó là bài tự luyện. Tải phiếu chưa phải nộp LMS.

## Gom CSV đã xuất

| Máy tác giả | Phần việc | Ba file vòng 2 cần tìm trong ket-qua/snapshots |
| --- | --- | --- |
| HAI | L1 | r2_L1_T.csv, r2_L1_K1.csv, r2_L1_K2.csv |
| DUONG | L2 | r2_L2_T.csv, r2_L2_K1.csv, r2_L2_K2.csv |
| HUNG | L3 | r2_L3_T.csv, r2_L3_K1.csv, r2_L3_K2.csv |
| HA | L4 | r2_L4_T.csv, r2_L4_K1.csv, r2_L4_K2.csv |

Các nhánh origin vừa fetch chưa có file vòng 2. Từng tác giả kiểm tra cả thư mục local trên máy mình. Chỉ push đúng phần việc, audit thực tế và receipt không chứa credentials; không thêm data/model/ảnh/flags. Không đổi tên r1 thành r2 hoặc nhân bản trạng thái hiện tại để thay lịch sử ba lượt. Nếu không lưu tại từng lượt, ghi thiếu snapshot lịch sử.

Khi chỉ cần lưu trạng thái hiện tại trong lúc gom hồ sơ, dùng export chính thức vào **local** bằng tên mới; lệnh này không tự chứng minh stage:

```powershell
$UserNameCvat = Read-Host 'Username CVAT trên máy tác giả'
$TaskIdCvat = Read-Host 'Task ID của phần việc trên máy này'
$Part = Read-Host 'Phần việc L1/L2/L3/L4'
$Capture = 'local/current_' + $Part + '_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.csv'
.venv/Scripts/python.exe scripts/export_snapshot.py --host http://localhost:8080 --user $UserNameCvat --task $TaskIdCvat --out $Capture
```

Nhập mật khẩu trực tiếp trong terminal, không gửi chat hoặc commit. L1 của Hải là Task 88, Job 77. Task L2–L4 nằm trên máy tác giả; không tạo lại trên máy Hải. Quy trình gate/snapshot đúng stage ở `FINISH_FAST.md`.

## Kết quả kiểm đã báo và nộp

Hải xác nhận kiểm khoảng 11h ngày 11/12/2026, xem toàn bộ hộp và rà vật thiếu ở frame CVAT 0–1 của cả bốn phần việc, không phát hiện lỗi/E5. Báo cáo đã lưu tại `ket-qua/review_records/qc5_HAI_20261211.md`; 109 hộp trong 50 m là số tham chiếu r1, chưa khẳng định bộ v1 đã khóa. Gold chỉ ghi số thực Coach cung cấp, chưa có thì giữ PENDING.

Mỗi thành viên nộp URL `https://github.com/PHai237/K5-L2-DAY24-NHOM47-CuboidChain` trên LMS theo thông báo lớp. Trước gửi kiểm tra main chứa các file muốn nộp: PR #1 đã merge; PR bổ sung chưa merge không tự xuất hiện trên main. Lead quyết định merge từng PR. Hồ sơ còn thiếu phải ghi rõ, không đánh dấu toàn bộ bài hoàn thành chỉ vì đã push. Giữ thời điểm commit/xuất thực tế, không lùi ngày.
