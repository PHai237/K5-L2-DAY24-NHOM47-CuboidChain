# Chốt guideline và gán thử hai frame

Lead đã xác nhận nhóm hoàn thành T1: Hải trực tiếp gán thử hai frame, cả nhóm cùng bàn bạc và áp dụng guideline Day 14. Ghi nhận ở `ket-qua/t1_record.md`; sáu Rule ID trong `ket-qua/guideline_v0.md`. Các bước dưới đây giữ làm hướng dẫn thao tác tham khảo.

1. Dương cùng nhóm đối chiếu sáu quy tắc đã chọn từ Day 14: occlusion, thưa điểm, hướng đầu, đáy, lớp và độ khít. Phân biệt tiêu chí căn nhãn với ngưỡng phân loại lỗi E1–E8 của Day 24.
2. Dùng task thử riêng cho hai frame s05f40 và s01f47 ngoài bộ 24, đã được Lead xác nhận. Cùng mở pre-label tạm và gán thử để phát hiện chỗ mơ hồ. Đối chiếu point cloud qua Top/Side/Front và camera. Không dùng Task 88 để thử, không nạp lại pre-label lên task chính, không ghi đè r0. Nếu Coach cấp frame thử riêng thì dùng danh sách đó sau khi Lead xác nhận.
3. Ghi vào `templates/t1_trial_record.md`: hai mã frame, ca mơ hồ, ý kiến từng thành viên, quy tắc thống nhất và thời điểm chốt thật. Nếu chưa có ca mơ hồ thì ghi đúng như vậy, không tự tạo lỗi minh họa. Việc chỉ đọc guideline chưa thay cho gán thử.
4. Giữ chuẩn Day 14 đã chọn; ghi cách áp dụng và chỗ cần làm rõ từ hai frame thử. Bản tóm tắt guideline tối đa một trang. Chỉ cập nhật T1 hoàn thành khi đã có phần thực hành và xác nhận thật.
5. Hải rà lại sáu frame L1 theo guideline đã chốt. Khi kết thúc lượt T, Save rồi xuất snapshot T mới bằng workflow hiện có; giữ nguyên r0. Không cần chạy lại PointPillars hoặc xóa toàn bộ nhãn đã sửa.

Chỉ ghi các việc đã xảy ra; thông tin chưa có vẫn để PENDING. Ghi chú gán thử tách khỏi kết quả checker. K1/K2 kiểm độc lập trên máy tác giả theo lịch, không nhận trước danh sách cờ của tác giả.
