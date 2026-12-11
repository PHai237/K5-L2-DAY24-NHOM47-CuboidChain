# Nguồn present.pdf

PDF gồm 5 slide, dựng từ số liệu thật vòng 1 và số đo evaluator. Không có ảnh VF/CVAT/BEV hoặc Gold thô. Nhóm báo đã kiểm xong; phần vòng 2/QC5/Gold chưa đủ file được nêu rõ là chưa xác minh hồ sơ, không suy chưa có file thành chưa thực hiện.

1. Frame/pre-label: 727 hộp r0, 328 hộp r1 K2; L1 cost chính thức.
2. Dây chuyền thật, 16 snapshot vòng 1 và 21 dòng audit.
3. Thống kê nguồn T, mục tiêu Dương đã báo; chưa có kết quả vòng 2.
4. Sáu luật, recall 9/19 và precision tối thiểu 9/104; hạn chế occlusion.
5. Trạng thái checkpoint và phần còn thiếu; Hải báo kiểm mắt/rá E5 ở 8 frame khoảng 11h ngày 11/12, không phát hiện lỗi. r1 tham chiếu có 109 hộp trong 50 m, chưa khớp bộ v1. Chưa đưa quyết định nghiệm thu hay số Gold.

Tái lập: `python prep/finish_round1_reports.py --evidence-dir local/submission_review_ug0vei7o` sau khi có các JSON bằng chứng. Không thay số liệu nhãn hoặc audit.
