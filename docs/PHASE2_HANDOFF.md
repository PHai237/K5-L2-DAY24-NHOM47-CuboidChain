# Bàn giao Phase 2 · NHOM47 · 10/12/2026

Đã khóa phân bổ ngẫu nhiên 24 frame, sinh hai lịch chính thức và tạo pre-label L1 thật. [Workflow](PHASE2_WORKFLOW.md), [phân bổ + SHA256](../ket-qua/allocation.md), [session](../ket-qua/session.md), [báo cáo pre-label L1](../ket-qua/prelabel_L1_report.md). T1 và các lượt người kiểm còn PENDING.

- Fork Public: https://github.com/PHai237/K5-L2-DAY24-NHOM47-CuboidChain ; branch `prep/phase0`. Lead đã cho phép push và mở PR vào main; không tự merge. URL PR và commit cuối xác nhận trong báo cáo bàn giao sau push.
- CVAT API HTTP 200, runtime 2.83.0; Python 3.11.9, SDK 2.83.0, torch 2.15.0+cpu. pip check PASS.
- Baseline 38/38 PASS khi đặt `PYTHONUTF8=1`; lần gọi đầu chỉ thêm `-X utf8` gặp lỗi encoding của tiến trình con trên Windows. Không sửa tests/script chính thức để che lỗi. Bộ test cuối hiện tại 45/45 PASS, gồm phân bổ/nguồn SEED, bootstrap chống thay phiên, đối chiếu hình học, RAM guard, cây Python Windows và giữ byte qua Git autocrlf.
- Selftest VF PASS s05f40: 35 box, 5,4 s inference, 12.625 s toàn tiến trình.
- L1: 166 cuboid, 29.156 s toàn tiến trình; RAM khả dụng thấp nhất 3.291 GiB. Xem giới hạn CPU/RSS trong báo cáo pre-label; không dùng thống kê launcher làm RAM/CPU model.
- Task 88 / Job 77: http://localhost:8080/tasks/88/jobs/77. Prediction/import/export 166/166/166; r0 đã khóa, chưa có lượt kiểm bằng mắt. Không tạo task L2–L4 trên máy Hải.
- WorkChatMini PID 3916 vẫn hoạt động; MX450 disable; WSL giữ 6GB/4CPU/2GB swap. Không tắt ứng dụng, sửa Windows, nâng CVAT hay xóa task/volume/DB.
- Checkpoint round-1, qc, submit đều exit 1 vì thiếu các snapshot/hồ sơ thực hành chưa làm. Không coi đây là thất bại môi trường hoặc tạo hồ sơ giả để PASS.

Handoff riêng: [DUONG/L2](handoff/DUONG_L2.md), [HUNG/L3](handoff/HUNG_L3.md), [HA/L4](handoff/HA_L4.md). Mỗi người có đúng 6 frame, lịch đến máy tác giả, lệnh setup/CPU/task/import/r0 và branch/PR riêng. K1/K2 không chuyển task sang máy mình.

Các việc còn cần Lead/nhóm:

1. Mở job L1 kiểm bằng mắt, nhóm thử hai frame và thống nhất guideline v0/vai phụ trách; hiện chưa đánh dấu T1 hoàn thành. Hải làm lượt T, Save, xuất đúng r1_L1_T rồi DUONG/HUNG đến kiểm theo lịch.
2. Ba thành viên clone đúng fork/branch, kiểm CVAT/data revision trên máy mình, làm L2–L4 theo handoff. Cần tài khoản GitHub thành viên và quyền collaborator để push branch riêng; chưa mời ai khi chưa có danh tính cụ thể.
3. Coach xác nhận phạm vi/đổi yêu cầu, frame khó QC5, CR, deadline riêng và số Gold khi đến chặng. Mốc mặc định SUBMISSION là 23:59 UTC+7 ngày lab nếu không có thông báo khác. Không truy tìm Gold ẩn.
4. Audit hai vòng, lựa chọn checks.py sau audit 1, báo cáo cá nhân, QC5/decision/Gold/present và LMS còn PENDING. Không suy chất lượng nhãn từ 45 tests hoặc việc import thành công.
5. CVAT vector logging vẫn dừng/lỗi phân giải tên vector như trước; API và vòng tạo/import/export L1 đã thành công. Không khởi động thêm service/tăng tài nguyên trong Phase 2 để sửa logging phụ trợ.

Không còn blocker kỹ thuật cho Hải bắt đầu kiểm L1. Merge main chờ Lead review. Chỉ commit văn bản, lịch, metadata phân bổ và CSV nhãn được phép; media/prediction/weights/credentials/Gold giữ ngoài Git.
