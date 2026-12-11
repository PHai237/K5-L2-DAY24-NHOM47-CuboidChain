# Nguồn present.pdf

PDF gồm 5 slide, dựng từ số liệu thật vòng 1 và số đo evaluator. Không có ảnh VF/CVAT/BEV hoặc Gold thô. Nhóm báo đã kiểm xong; phần vòng 2/QC5/Gold chưa đủ file được nêu rõ là chưa xác minh hồ sơ, không suy chưa có file thành chưa thực hiện.

1. Frame/pre-label: 727 hộp r0, 328 hộp r1 K2; L1 cost chính thức.
2. Dây chuyền thật, 16 snapshot vòng 1 và 21 dòng audit.
3. Thống kê nguồn T, mục tiêu Dương đã báo; chưa có kết quả vòng 2.
4. Sáu luật, recall 9/19 và precision tối thiểu 9/104; hạn chế occlusion.
5. Phiếu 109 hộp và tám frame, 0 lỗi/E5 theo Hải; nguồn r1 K2 Lead xác nhận giữ nguyên, có ID/hash. Đủ quota số lượng/mỗi phần/class/khoảng cách; Hold về hồ sơ vì chưa khóa bộ r2 K2 v1 và thiếu căn cứ frame khó/lấy mẫu theo đề. Chưa có số Gold.

Tái lập: `python prep/finish_round1_reports.py --evidence-dir local/submission_review_ug0vei7o` sau khi có các JSON bằng chứng. Không thay số liệu nhãn hoặc audit.
