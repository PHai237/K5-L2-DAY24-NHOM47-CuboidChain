# Chốt guideline và gán thử hai frame

Đã có bản nháp 6 Rule ID trong `ket-qua/guideline_v0.md`. Nhóm chưa chốt guideline và chưa gán thử hai frame. Các bước dưới đây là hướng dẫn làm tiếp, không phải biên bản hoàn thành.

1. Dương dẫn cả nhóm đọc sáu quy tắc: occlusion, thưa điểm, hướng đầu, đáy, Car/Truck và độ khít. Với mỗi quy tắc, thống nhất dấu hiệu quan sát, cách xử lý khi thiếu bằng chứng và E-code liên quan. Phân biệt tiêu chí căn nhãn với ngưỡng phân loại lỗi.
2. Dùng task thử riêng cho hai frame s05f40 và s01f47 ngoài bộ 24, đã được Lead xác nhận. Cùng mở pre-label tạm và gán thử để phát hiện chỗ mơ hồ. Đối chiếu point cloud qua Top/Side/Front và camera. Không dùng Task 88 để thử, không nạp lại pre-label lên task chính, không ghi đè r0. Nếu Coach cấp frame thử riêng thì dùng danh sách đó sau khi Lead xác nhận.
3. Ghi vào `templates/t1_trial_record.md`: hai mã frame, ca mơ hồ, ý kiến từng thành viên, quy tắc thống nhất và thời điểm chốt thật. Nếu chưa có ca mơ hồ thì ghi đúng như vậy, không tự tạo lỗi minh họa. Việc chỉ đọc guideline chưa thay cho gán thử.
4. Sửa câu chữ của bản nháp theo kết luận nhóm, giữ bản guideline tối đa một trang. Chỉ bỏ nhãn “BẢN NHÁP” và cập nhật T1 khi nhóm đã thực hiện và thống nhất thật.
5. Hải rà lại sáu frame L1 theo guideline đã chốt. Khi kết thúc lượt T, Save rồi xuất snapshot T mới bằng workflow hiện có; giữ nguyên r0. Không cần chạy lại PointPillars hoặc xóa toàn bộ nhãn đã sửa.

Chỉ ghi các việc đã xảy ra; thông tin chưa có vẫn để PENDING. Ghi chú gán thử tách khỏi kết quả checker. K1/K2 kiểm độc lập trên máy tác giả theo lịch, không nhận trước danh sách cờ của tác giả.
