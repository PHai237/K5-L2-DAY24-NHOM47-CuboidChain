# Visual QC riêng trên máy tác giả

Đây là công cụ đọc snapshot và Data-VF tại máy. Không gọi API sửa annotation, không chạy model, không ghi audit hay chốt T/K1/K2. Giữ URL, snapshot nháp, flags, ghi chú và ảnh riêng với tác giả; không chia sẻ cho K1/K2 trước lượt kiểm độc lập. Không commit kết quả trong `local/`.

Chạy từ gốc repo bằng PowerShell, sau khi Save CVAT. Không cần thêm dependency ngoài requirements hiện có; giao diện dùng Canvas, không cần matplotlib hay dịch vụ ngoài.

```powershell
$env:PYTHONUTF8 = '1'
$DataVF = (Resolve-Path 'data/Data-VF').Path
$QcRoot = 'local/qc/L1_' + (Get-Date -Format 'yyyyMMddTHHmmss')
$CvatUser = Read-Host 'Tên đăng nhập CVAT local'
# Nhập mật khẩu trực tiếp tại terminal; không đưa mật khẩu vào câu lệnh/chat.
.venv/Scripts/python.exe prep/visual_qc.py capture --part L1 --user $CvatUser --out $QcRoot
```

`capture` kiểm binding, lịch và sáu frame bằng helper chính thức, xác minh 3D/5 class/Shape và Job; gọi `scripts/export_snapshot.py` nguyên bản để xuất tên mới. Đối chiếu từng ID/frame/class/tâm/kích thước/yaw/occlusion giữa SDK và export. Có `export_receipt.json` mới khi đối chiếu thành công. Không ghi vào `ket-qua/`, không gọi snapshot lượt T, không ghi đè thư mục cũ. Đọc receipt để kiểm số hộp thực tế; công cụ không mặc định số hộp phải cố định qua các lần sửa.

```powershell
$Receipt = Get-Content "$QcRoot/export_receipt.json" -Raw | ConvertFrom-Json
.venv/Scripts/python.exe prep/visual_qc.py prepare --snapshot $Receipt.snapshot --r0 ket-qua/snapshots/r0_L1.csv --receipt "$QcRoot/export_receipt.json" --data-vf $DataVF --out "$QcRoot/analysis"
.venv/Scripts/python.exe prep/visual_qc.py serve --report "$QcRoot/analysis/viewer.json" --data-vf $DataVF --port 8765
```

Mở **nguyên URL có phần sau dấu `#`** được terminal in ra; giữ terminal server mở. Công cụ chỉ nghe `127.0.0.1`. Nếu cổng đang dùng, chọn `--port 8766`; không tắt ứng dụng khác. Sau khi chỉnh CVAT, tạo `$QcRoot` mới và export lại, không dùng kết quả cũ để kết luận nhãn vừa sửa đã hết cờ.

`prepare` chạy tuần tự hai lần `scripts/checks_starter.py` và `scripts/prelabel.py cost`; kiểm hash r0/snapshot theo receipt. Thư mục phân tích đã có flags sẽ bị từ chối. Các tệp kết quả:

- `report.json`, `viewer.json`: số hộp, mẫu số trong 50 m, số cờ/số hộp duy nhất, phân loại frame/class/E-code và cost.
- `r0_flags.csv`, `current_flags.csv`: cờ của đúng phiên bản; không phải audit.
- `review_boxes.csv`: danh sách hộp hiện tại cần xem, điểm LiDAR, bằng chứng số của luật và link CVAT dùng server ID. ID trong Objects có thể khác; không suy ID client từ thứ tự API.

Cách kiểm nhanh:

Giao diện dùng ký hiệu QC01… cho các hộp có cờ của bản hiện tại, R0-01… cho r0. Đây là ký hiệu của viewer, không phải số Objects trong CVAT. Ký hiệu giữ nguyên khi đổi bộ lọc; ID nguồn vẫn dùng bên trong link chọn đúng shape. Hộp được chọn có viền và vòng tròn vàng trên Top/Toàn cảnh, kèm lớp và tọa độ x/y trong bảng. Bấm “Mở và chọn hộp trong CVAT” rồi đọc số Objects tại CVAT; không đoán số Objects từ thứ tự API. Camera gốc chưa có overlay cuboid.

1. Chọn **Hiện tại → frame → hộp có cờ**. Đối chiếu Top/Side, số điểm, đáy và ước lượng mặt đất, kích thước và lý do gắn cờ. **J/K** chuyển hộp, **[/]** chuyển frame. Có thể chọn tất cả hộp hoặc E-code riêng.
2. Dùng link **Mở đúng hộp trong CVAT**, xác nhận bằng mắt và đối chiếu camera. Công cụ không tự đề xuất xóa/sửa. Ground heuristic có thể sai ở dốc/occlusion; ít điểm không chứng minh hộp ma. PCA không xác định đầu/đuôi 180°.
3. Rà **toàn cảnh đủ sáu frame**, bao gồm các hộp không có cờ. Mặc định ±50 m; dùng **Toàn bộ LiDAR**, kéo và zoom để xem vùng khác. Chồng r0 nét đứt chỉ là tham khảo lịch sử, không chứng minh vật bị xóa là đúng/sai. Tắt mặt đất là bộ lọc hiển thị cố định z < −1,35 m, không phải phân đoạn ground; giữ hiện mặt đất khi rà E5.
4. Bấm **Hiện camera** để tải đúng một ảnh cùng timestamp; đổi camera để rà đủ bảy hướng. Camera chưa được chiếu cuboid, không phải overlay calibration. Ẩn camera khi không cần để giảm RAM.
5. Ghi chú và “đã xem/đã quét” chỉ do Hải chọn, lưu trong localStorage theo hash snapshot/phiên bản/frame/box. Không tạo audit hoặc tự xác nhận lỗi. Ghi audit chính thức trong công cụ audit đúng lượt và theo lịch, sau khi người kiểm xác nhận bằng chứng.

Số cờ có thể nhiều hơn số hộp vì một hộp có nhiều E-code. Checker chính thức chỉ xét hộp có tâm cách gốc ≤50 m; toàn cảnh vẫn hiển thị mọi hộp trong snapshot. Cost dùng greedy BEV IoU chính thức: kept/edited/deleted/added là phân loại hình học, không phải lịch sử thao tác chính xác hoặc số lỗi thật. Không tính recall/precision khi chưa có audit phù hợp; không dùng snapshot K2 để đo recall lỗi đã sửa.

Luật nghiên cứu `prep/qc_candidates.py` vẫn chỉ được phép thử trên synthetic theo phạm vi đã ghi. Chưa áp dụng trên VF hoặc chọn làm luật chính thức; cần phép của Coach và quy trình xem audit/CR tương ứng.

Kiểm thử synthetic và regression:

```powershell
$env:PYTHONUTF8 = '1'
.venv/Scripts/python.exe -m unittest discover -s tests
node tests/browser_qc_smoke.mjs .venv/Scripts/python.exe
```

Browser smoke dùng Chrome headless với profile riêng và điểm synthetic; không đọc VF hay profile người dùng. Server thật chỉ đọc một frame mỗi request, giao diện giữ một point cloud và tối đa một camera; không dùng inference hoặc tạo ảnh BEV hàng loạt. Theo dõi RAM khi mở trình duyệt; không đổi WSL/GPU hay đóng WorkChatMini.
