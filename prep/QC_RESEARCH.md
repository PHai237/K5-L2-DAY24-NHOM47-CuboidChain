# Phương án QC — chưa chọn luật chính thức

Lead xác nhận ngày 10/12/2026: Coach cho phép AI trên synthetic. Không gửi dữ liệu VF ra dịch vụ AI. Code nghiên cứu ở `prep/qc_candidates.py`; không nằm trong `ket-qua/checks.py` và chưa được chọn để dùng trong lab.

Contract giữ nguyên `checks_starter.py`: `Context(points, boxes)`, `load_points`, `load_snapshot` và các hàm `rule_*(box, ctx)` trả danh sách mã lỗi. `script_eval.py` tự phát hiện các hàm này. Ba luật gốc được giữ nguyên; ba luật ứng viên tạo tổng cộng 6 luật khi thử nghiên cứu. Không sửa script chính thức, evaluator hoặc ngưỡng rubric.

| Ứng viên | Điều kiện thử trên synthetic | Khi không đủ bằng chứng | Hạn chế cần xem ở audit r1 |
| --- | --- | --- | --- |
| `R_DUPLICATE` → E6 | Cùng lớp, oriented BEV IoU > 0,30; chồng chiều cao ≥ 50% chiều cao nhỏ hơn | Khác lớp/tầng cao: không gắn cờ từ luật này | Xe sát nhau, hai nhãn của cùng vật theo CR, khác lớp nhưng cùng vật; cờ cả hai hộp không cho biết hộp nào cần xóa |
| `R_AXIS_PCA` → E1 | Xe dài/rộng ≥ 1,5; ≥ 40 điểm cao hơn ground 0,25 m; tỉ số eigenvalue ≥ 3; bootstrap 12 lần lệch trục ≤ 10°; lệch trục > 30° | Che khuất, không rõ ground, thưa điểm, có hộp lân cận, thiếu độ phủ: trả `[]` | Mặt bên, tường/cây chưa có hộp, mặt đường dốc, xe đỗ; bootstrap không phải xác suất lỗi đã hiệu chuẩn |
| `R_CENTER_DISTRIBUTION` → E7 | ROI mở rộng, điểm phủ ≥ 60% mỗi trục hộp; có hỗ trợ hai phía; trung điểm quantile 5–95% lệch > 0,30 m; gần median ≤ 0,20 m | Che khuất hoặc chỉ thấy một mặt: trả `[]` | `occluded` bị gán sai, phản xạ lệch mật độ, đối tượng thiếu điểm hai phía; không có ground truth tâm từ phân bố điểm |

PCA chỉ suy ra trục modulo 180°. Tuyệt đối không gọi một hộp ngược đầu 180° chỉ từ PCA; đầu/đuôi cần camera và người kiểm. `R_PTS` gốc trả E6 khi < 5 điểm là cờ cần xem, không phải kết luận hộp ma. Luật nào không gắn cờ cũng không chứng minh hộp đúng. Các phương án này không phát hiện đầy đủ E4, E5, E8 và không thay quét frame.

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_phase0.py -v
```

Các scene test được sinh trong thư mục tạm bằng NumPy, không lấy VF, không ghi frame vào phiên thật. Test gồm IoU đã biết, cặp trùng, khác tầng cao, PCA lệch 40°, không kết luận 180°, thưa điểm, occlusion, một mặt, nhiều vật và lệch tâm. Integration gọi **chính** `scripts/script_eval.py` cho cả round 1 và round 2: đo `_T`/`_K1`, không tạo `_K2`, kiểm tử/mẫu, trường hợp `null` và E5 ngoài mẫu.

Sau audit r1, nhóm chọn luật/ngưỡng theo lỗi thực tế, xem cờ không khớp audit trong đúng snapshot trên máy local. Mọi đổi guideline đi qua `cr_form.csv`, Coach duyệt rồi mới áp dụng. Không tự chép code nghiên cứu thành luật chính thức.

Số đo chính thức: `recall = khop / audit_so_duoc`; `precision_toi_thieu = khop / co`. Mẫu số 0 giữ `null`; chưa đo thì `PENDING`, không phải 0 hoặc `null`. Dedup ở cấp `(snapshot, frame, ID, mã lỗi)`; các luật cùng bắt một lỗi không làm tăng tử/mẫu tổng. Audit lượt 2 nối `_T`, lượt 3 nối `_K1`; E5 không có hộp và ID không tồn tại được báo ở `audit_ngoai_mau`. Precision là cận dưới theo audit; cờ chưa có audit không tự trở thành false positive.
