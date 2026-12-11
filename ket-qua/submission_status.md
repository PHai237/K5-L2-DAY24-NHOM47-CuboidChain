# Trạng thái hồ sơ · NHOM47

Rà soát ngày **11/12/2026**, giờ Việt Nam. Đây là trạng thái hồ sơ trên Git, không phải nghiệm thu nhãn hoặc xác nhận đã nộp LMS.

| Phần việc | Tác giả | r0 | r1 T | r1 K1 | r1 K2 | Dòng audit r1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| L1 | HAI | 166 | 92 | 92 | 92 | 0, theo ghi nhận K1/K2 |
| L2 | DUONG | 197 | 69 | 69 | 69 | 6 |
| L3 | HUNG | 189 | 92 | 92 | 92 | 13 |
| L4 | HA | 175 | 75 | 75 | 75 | 2 |

PR #2, #3, #4 cung cấp snapshot và audit của thành viên. Đã kiểm schema, frame theo phân bổ, ID tham chiếu snapshot trước lượt và người kiểm theo lịch. `audit_log_r1.csv` được gom bằng `scripts/day24_helper.py merge-audit`, **21 dòng**; không thêm lỗi từ cờ script. Hai dòng E5 ở L2/s02f06 còn `da_sua=khong`; giữ nguyên lịch sử và xử lý có căn cứ trong vòng tiếp theo.

## Checkpoint chính thức

- `round-1`: **PASS cấu trúc** sau khi gom các phần việc.
- `qc`: **FAIL**, chưa có 12 snapshot r2 T/K1/K2 của L1–L4.
- `submit`: **FAIL**, thiếu 12 snapshot vòng 2, `checks.py` và `present.pdf`.

Checker cấu trúc không thay thế việc đọc các báo cáo PENDING hoặc xác minh thực hành.

## Còn cần hoàn thiện

1. T4: chọn ít nhất 6 luật có căn cứ audit, thử luật mới bằng synthetic, đo chính thức trên T/K1 của cả bốn phần việc; hoàn thiện `checks.py` và `script_report.md`. Không dùng K2 để đo recall lỗi đã sửa.
2. Hoàn thiện báo cáo v0 của Hải/Hùng/Hạ và mục tiêu cải thiện trước vòng 2; Dương đã bổ sung phần của mình. Giữ căn cứ CR/miễn duyệt theo nguồn thành viên đã báo, không tự thêm phê duyệt.
3. Thực hiện vòng 2 đúng lịch đổi K1/K2, QC gate, audit và 12 snapshot thực tế. Không sao chép vòng 1 để giả làm vòng 2.
4. Khóa v1; QC5, frame sweep, Decision và báo cáo cải thiện bằng số liệu thực.
5. Gold chỉ điền số Coach cung cấp; hoàn thiện `gold_report.md` khi có nguồn. Làm `present.pdf` đủ 5 slide, chỉ số liệu nhãn/văn bản/bảng/sơ đồ được phép nộp.
6. Chạy lại `round-1`, `qc`, `submit`, review PR #1 trước merge main; từng thành viên nộp URL fork trên LMS theo yêu cầu lớp.

Hiện có thể bàn giao **mốc vòng 1**. Chưa xác nhận hoàn thành toàn bộ bài hoặc nộp LMS.
