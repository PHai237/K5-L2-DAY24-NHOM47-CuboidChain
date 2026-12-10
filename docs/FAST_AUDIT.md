# Thao tác nhanh · NHOM47 · Phase 2.1

Các công cụ này ghi audit và gọi script chính thức, không sửa annotation thay người kiểm. Phân bổ/config model giữ nguyên. Hải không chạy lại setup/inference L1; r0 đã khóa.

## Máy Dương, Hùng, Hạ

Clone đúng fork, lấy nhánh `prep/phase0` mới nhất rồi tạo branch `member/duong-l2`, `member/hung-l3` hoặc `member/ha-l4`. Lead cấp quyền collaborator theo tài khoản GitHub thực tế. Mỗi người dùng máy tác giả của mình; K1/K2 đến kiểm trên máy đó.

Từ gốc repo trên Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\member-ready.ps1
```

Chọn **L2/DUONG**, **L3/HUNG** hoặc **L4/HA**, xác nhận đúng máy tác giả, nhập đường dẫn Data-VF có trực tiếp sequence_01…05. Chọn:

- **1**: venv/dependency/Day14/weights → data-check → đối chiếu revision nhóm → khôi phục session và file sáu frame.
- **2**: dùng môi trường sẵn có → data-check/revision → kiểm task trước → tiếp tục pre-label/r0 khi còn thiếu.
- **3**: chạy cả hai luồng trên, dừng ngay khi một lệnh lỗi.

Nhập credential CVAT kín trong terminal; không đưa vào chat/file. Công cụ giữ credential trong RAM khi chạy các script chính thức. Task đã có pre-label: kiểm media và yêu cầu người thao tác xác nhận đây là bản ban đầu chưa sửa trước khi export r0; **bỏ inference/import**. Đã có r0 đúng binding: chỉ báo task để mở, không xuất lại. Có prediction: tái dùng, kiểm frame/class/hình học trước import. Chỉ inference khi chưa có prediction hoặc pre-label, một tiến trình CPU, nguyên config mặc định.

Nếu có lỗi giữa chừng, giữ log và báo Lead; không xóa snapshot/prediction/log để chạy lại. Upstream đã có nhưng thiếu weights, revision Day14 khác hoặc source có WIP sẽ dừng để tránh xóa/sửa cây đang có. RAM khả dụng dưới 2 GiB hoặc dung lượng dưới 4 GiB thì dừng; không tự tắt ứng dụng hay thay WSL/GPU/CVAT.

Kiểm read-only trên môi trường đã có, không install/inference/task operation:

```powershell
powershell -NoProfile -File .\member-ready.ps1 -CheckOnly
```

`-CheckOnly` chỉ kiểm phân bổ/lịch và tài nguyên, **không chứng nhận** login, media hoặc toàn bộ dependency. Từng lệnh thủ công và phiên bản đã ghim ở [workflow Phase 2](PHASE2_WORKFLOW.md). `frames`/`run_cpu`/`cvat_bootstrap` thủ công là các bước một lần, cố ý chặn ghi đè; entrypoint mới xử lý việc tái dùng.

## Save và snapshot nhanh

1. Tác giả làm lượt T trên CVAT, **Save thật**.
2. Chạy lệnh đúng phần việc/round/vai/người đang thao tác. Ví dụ Hải kết thúc T vòng 1:

```powershell
$env:PYTHONUTF8 = '1'
& .venv/Scripts/python.exe -X utf8 prep/snapshot_quick.py --part L1 --round 1 --role T --operator HAI --saved
```

Lệnh hỏi username/password CVAT tại terminal. Dùng `--inspect` thay `--saved` để chỉ xem stage, không API/export. Tool chặn sai operator, xuất vượt lượt, thiếu snapshot trước, lịch bị đổi và ghi đè. Nó gọi helper → `export_snapshot.py` chính thức; kiểm task binding, đúng sáu frame, class/Shape và thứ tự metadata. Không có lệnh quick tạo lại r0.

Sau K1 của L1 vòng 1: `--role K1 --operator DUONG`. Sau K2: `--role K2 --operator HUNG`. Vòng 2 đổi theo schedule_r2; chạy QC gate đã duyệt trước khi quick export. Cờ chưa xử lý hoặc nhãn đổi sau gate thì export sẽ bị chặn. Mỗi người vẫn phải Save và xác nhận stage thật; tool không thể thấy thay đổi chưa Save trong trình duyệt CVAT.

## Audit ngay khi kiểm, trên máy tác giả

Sau khi đã có snapshot T (cho K1) hoặc K1 (cho K2), mở terminal khác:

```powershell
$env:PYTHONUTF8 = '1'
& .venv/Scripts/python.exe -X utf8 prep/audit_local.py
```

Trình duyệt mở **http://127.0.0.1:8764**, chỉ dùng file/HTTP loopback trên máy này, không cần Internet hay dependency mới. Giữ terminal mở; Ctrl+C để dừng. Nếu đóng cửa sổ cưỡng bức, kiểm PID trong `local/audit/server.lock`; chỉ bỏ lock khi chắc chắn tiến trình cũ đã kết thúc.

1. Chọn phần việc, round và **lượt 2=K1 / lượt 3=K2**. Form hiện reviewer theo schedule; chọn đúng tên người thực sự đang kiểm. Sai tên sẽ bị chặn.

Phiếu chia ba bước: **Đang kiểm hộp nào? → Hộp sai ở đâu? → Đã xử lý thế nào?** Chọn mô tả bằng lời, mã E tương ứng vẫn giữ trong CSV. Tiêu chí hiện ngay dưới lựa chọn; đây là hướng dẫn, không tự chọn mức độ, nguồn lỗi hay xác nhận bằng chứng. Tên snapshot/lệnh kỹ thuật nằm trong mục mở rộng. Ví dụ trong ô mô tả chỉ là minh họa, không được tính thành kết quả kiểm thật.

Nếu Lead chọn lượt kiểm có tham khảo script, có thể tạo hàng đợi local bằng `prep/review_queue.py --report <viewer.json> --out <local/queue.html>` từ phân tích đúng hash bản T. Không chia sẻ hàng đợi khi cần kiểm độc lập. Mỗi thẻ có lý do máy gắn cờ, link chọn hộp trong CVAT, nút bỏ qua và nút mở phiếu. Phiếu kiểm hash/lượt/hộp, chỉ nạp khi người dùng bấm; không tự điền bằng chứng, mức, nguồn lỗi, trạng thái sửa hoặc xác nhận. Người kiểm đọc số Objects thực tế, ghi quan sát rồi xác nhận. CSV giữ schema; ghi chú có dấu nguồn gợi ý script. Ghi chú bỏ qua lưu riêng ở trình duyệt, không trở thành audit. Kiểm có tham khảo script không được mô tả là phép kiểm độc lập để đánh giá precision/recall; báo rõ điều kiện này khi dùng nhật ký. Hàng đợi không bao phủ hết hộp hay E5.
2. Trong CVAT, chọn hộp, đọc số nhỏ trong **Objects**, dùng menu **⋮ → Copy object URL**. Trên phiếu nhập số Objects đang thấy, dán link và bấm **Chọn hộp từ link CVAT**. Phiếu tự chọn frame/class từ **snapshot trước lượt**: K1 dùng `r<n>_L<x>_T.csv`, K2 dùng `r<n>_L<x>_K1.csv`. Mã nguồn cần cho CSV được lấy từ link và giữ ẩn; không nhập số Objects vào mã nguồn, không suy số Objects từ thứ tự API. Chưa có bản trước lượt thì chưa ghi lỗi, không dùng r0/K2 thay thế. Hộp mới sau sửa chưa có trong bản trước lượt sẽ bị từ chối.
3. Chọn class, E1–E8, mức, nguồn, đã sửa; nhập bằng chứng quan sát cụ thể và Rule ID đã thống nhất. Class tự điền từ hộp đã chọn; người kiểm đối chiếu lại. **E5 chưa có hộp**: để trống ID, chọn frame kể cả frame không có box và mô tả rõ vật/vị trí, không đặt ID giả.
4. Người kiểm tick xác nhận đã quan sát bằng chứng → **Ctrl+Enter** ghi lỗi. Tick được bỏ sau mỗi dòng. Script gắn cờ không tự sinh lỗi. Vòng 2 chọn thêm `co_bi_script_co` theo quan sát thật. Chọn nguồn T/K1/PL theo bằng chứng, không suy nguồn từ tên lượt. Rule ID có gợi ý từ guideline tương ứng; nhóm vẫn phải chốt guideline trước khi áp dụng.
5. Ghi liên tục: **Alt+1** đến số Objects, **Alt+2** đến frame, **Alt+3** đến bằng chứng, **Alt+N** dòng mới, **Alt+X** export. Rule ID/người/frame được giữ để giảm gõ; người kiểm phải kiểm lại Rule ID và tick từng bằng chứng. Bấm **Sửa** để sửa dòng đã ghi, không thêm dòng trùng. Phần việc hiện rõ L1–Hải, L2–Dương, L3–Hùng, L4–Hạ cùng K1/K2 của vòng đang chọn.

Nháp chưa xác nhận lưu tự động sau khoảng 0,4 giây trong `local/audit/drafts.json`, có bản trước và cache trình duyệt cho ký tự cuối khi đóng tab. Mở lại cùng URL/profile để tiếp tục; file local vẫn còn khi restart server. Chỉ mở một tab ghi audit để tránh xung đột; tool chặn revision cũ. Nháp chưa xác nhận không tính là lỗi và không được export. Không xóa dữ liệu trình duyệt trong lúc còn bản nháp chưa đồng bộ.

**Export CSV** tạo file mới trong `local/audit/exports/` và tải bản giống hệt ở trình duyệt; không ghi audit tổng. CSV UTF-8 BOM đúng header template, Rule ID ghép vào `ghi_chu` dạng `[Rule ID: …] bằng chứng`; không thêm cột. Mỗi file là **toàn bộ các lỗi đã xác nhận của một lượt**, nên chỉ dùng export mới nhất của từng phần việc/lượt khi gom; không gom cả bản cũ và mới. Lượt không có lỗi đã xác nhận không tạo file audit giả; việc đã kiểm xong vẫn cần snapshot và ghi nhận thủ công có căn cứ theo đề.

HUNG/Lead gom các file lượt 2/3 đã review:

```powershell
# Thay hai đường dẫn dưới bằng export mới nhất thực tế của K1 và K2:
& .venv/Scripts/python.exe -X utf8 scripts/day24_helper.py merge-audit --round 1 --inputs <export_K1.csv> <export_K2.csv> --out local/audit_r1_L1_review.csv
```

Đây là mẫu cú pháp: thay `<...>` trước chạy. Review rồi đưa vào `ket-qua/audit_parts/r1_L1.csv`; L2–L4 và vòng 2 tương tự. Branch tác giả chỉ chứa snapshot/audit phần việc của mình; Lead gom audit tổng, các thành viên không cùng sửa file tổng. Commit/push đúng file đã review, mở PR vào `prep/phase0`; không merge main. Không commit nháp local, dữ liệu, screenshot, prediction, weights, credentials hoặc Gold.

## Kiểm thử công cụ

```powershell
$env:PYTHONUTF8 = '1'
& .venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -v
# Tùy chọn nếu máy đã có Node >=22 và Chrome; không cài thêm npm/package:
node tests/browser_audit_smoke.mjs .venv/Scripts/python.exe
```

Test chỉ tạo fixture synthetic trong thư mục tạm và profile Chrome riêng; không kết nối CVAT hoặc chạy detector, không ghi vào hồ sơ thật. Kết quả test công cụ không chứng minh kiểm bằng mắt/QC đã hoàn tất.
