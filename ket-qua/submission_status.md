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
- `qc`: **FAIL**, thiếu sáu snapshot `r2_L3_T/K1/K2.csv` và `r2_L4_T/K1/K2.csv`.
- `submit`: **FAIL**, cùng sáu file còn thiếu; không có lỗi cấu trúc khác trong lần chạy này. Đã đủ vòng 2 L1 (92 hộp mỗi bản) và L2 (71 hộp mỗi bản). Checks.py sáu luật và PDF 5 slide đã có; QC5 cũ vẫn là lịch sử phiên bản r1 K2, chưa tự chuyển thành nghiệm thu nhãn mới; Gold chưa có số Coach.

Kiểm tra lại sau khi gom PR #8 tại commit nguồn `9e6220fe3e3fb6a186d4db0360a31bda99a20145`: **77/77 tests PASS**, ba checkpoint chạy với `PYTHONUTF8=1`, không crash encoding. Biên bản L2 ghi HA K1 hoàn tất 16h00 và HUNG K2 hoàn tất 16h19 giờ Việt Nam ngày 11/12, không phát hiện lỗi, không đổi nhãn. CSV/biên bản đã gom nguyên byte; gate máy Dương được ghi nhận theo báo cáo chủ máy, không tuyên bố máy Hải đã đọc API từ xa.

Checker cấu trúc không thay thế việc đọc các báo cáo PENDING hoặc xác minh thực hành.

## Còn cần hoàn thiện

1. T4 đã có checks.py sáu luật, test synthetic và số đo chính thức trên tám T/K1: recall 9/19, precision tối thiểu 9/104. Luật occlusion có 0/14 cờ khớp audit, còn thiếu ví dụ VF bắt đúng được xác nhận. Chưa có ca cờ nhầm được người kiểm xác nhận. Không dùng K2 để đo recall lỗi đã sửa.
2. Báo cáo v1 đã bổ sung đường cơ sở từng người, mục tiêu Dương đã ghi, kết quả QC5 từng phần và ba kết luận có số. Mục tiêu riêng trước vòng 2 của Hải/Hùng/Hạ chưa được cung cấp; không đặt hồi tố. Chưa có số theo lượt r2 để tính phần cải thiện 7 điểm. Giữ căn cứ CR/miễn duyệt theo nguồn thành viên đã báo, không tự thêm phê duyệt.
3. Đã gom đủ r2 T/K1/K2 của L1 và L2; chi tiết ở `collection_status.md`. Còn cần sáu file của L3/L4. ZIP Downloads của Hùng/Hạ vẫn chỉ có current và manifest ghi thiếu r2; ZIP Hùng có hậu tố `(1)` trùng hash ZIP cũ. Cần gói snapshot theo lượt hoặc PR mới để gom tiếp. Lead báo nhóm đã kiểm xong; không suy thiếu file là chưa kiểm. Không sao chép vòng 1 để giả làm vòng 2.
4. Lead HAI xác nhận kiểm bằng mắt và rà vật thiếu **đủ 24 frame, sáu frame mỗi phần việc**, không phát hiện lỗi, nhãn giữ nguyên K2 đã push. Đã mở rộng phiếu lên **318 hộp trong 50 m và 24 frame sweep**, reviewer HAI, nguồn/hash trong manifest. Kết quả đã báo: **0/318 hộp lỗi, 0/24 frame phát hiện E5**, độ phủ 100%. L1 92, L2 69, L3 82, L4 75 hộp; có 13 Truck/Bus và 101 hộp >30–50 m. Mười hộp L3 ngoài 50 m không tính mẫu số.
   **Đây là nghiệm thu QC5 trước khi mở lại QC L1 và nhận nhãn r2 mới.** Giữ nguyên phiếu và xác nhận lịch sử, không tự chuyển kết quả 0 lỗi sang nhãn mới. Cần khóa đúng bốn bản r2 K2 và ghi nhận QC5 cho phiên bản cuối. Bản QC5 ban đầu 109 hộp/tám frame giữ nguyên byte trong lịch sử; chỉ mốc ban đầu có giờ khoảng 11h, không gán giờ này cho phạm vi mở rộng. r0 và audit r1 giữ nguyên.
5. Gold chỉ điền số Coach cung cấp; hoàn thiện `gold_report.md` khi có nguồn. `present.pdf` có năm slide số liệu thật, kết quả kiểm đã báo và giới hạn phiên bản; chưa có số cải thiện vòng 2/Gold để chốt toàn bài.
6. PR #1 và #5 đã merge theo Lead duyệt; main sau PR #5 là `6d21333dd2ebb8de73e9151d7347abc675359e5c`. Bản ghi QC5 chi tiết tiếp tục bổ sung qua PR mới, chạy lại `round-1`, `qc`, `submit`; từng thành viên nộp URL fork trên LMS theo yêu cầu lớp.

Hiện có mốc vòng 1 và phiếu kiểm mắt chi tiết trên nguồn Lead đã xác nhận. Chưa xác nhận hoàn thành toàn bộ bài hoặc nộp LMS.
