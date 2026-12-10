# Chốt guideline và gán thử hai frame

Đã có bản nháp 6 Rule ID trong `ket-qua/guideline_v0.md`. Nhóm chưa chốt guideline và chưa gán thử hai frame. Các bước dưới đây là hướng dẫn làm tiếp, không phải biên bản hoàn thành.

1. Dương dẫn cả nhóm đọc sáu quy tắc: occlusion, thưa điểm, hướng đầu, đáy, Car/Truck và độ khít. Với mỗi quy tắc, thống nhất dấu hiệu quan sát, cách xử lý khi thiếu bằng chứng và E-code liên quan. Phân biệt tiêu chí căn nhãn với ngưỡng phân loại lỗi.
2. Nhóm chọn hai frame thực sự sẽ gán thử trong phân bổ hiện có, cùng mở trên máy tác giả và làm thử để phát hiện chỗ mơ hồ. Đối chiếu point cloud qua Top/Side/Front và camera. Không nạp lại pre-label lên task đã có nhãn, không ghi đè r0.
3. Ghi ngắn hai mã frame, người tham gia, ngày thực hiện, chỗ chưa rõ và kết luận thực tế. Nếu chưa có ca mơ hồ thì ghi đúng như vậy, không tự tạo lỗi minh họa. Việc chỉ đọc guideline chưa thay cho gán thử.
4. Sửa câu chữ của bản nháp theo kết luận nhóm, giữ bản guideline tối đa một trang. Chỉ bỏ nhãn “BẢN NHÁP” và cập nhật T1 khi nhóm đã thực hiện và thống nhất thật.
5. Hải rà lại sáu frame L1 theo guideline đã chốt. Khi kết thúc lượt T, Save rồi xuất snapshot T mới bằng workflow hiện có; giữ nguyên r0. Không cần chạy lại PointPillars hoặc xóa toàn bộ nhãn đã sửa.

Chỉ ghi các việc đã xảy ra; thông tin chưa có vẫn để PENDING. Ghi chú gán thử tách khỏi kết quả checker. K1/K2 kiểm độc lập trên máy tác giả theo lịch, không nhận trước danh sách cờ của tác giả.
