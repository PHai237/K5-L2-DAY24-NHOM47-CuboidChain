# Nguồn present.pdf

PDF gồm 5 slide, dựng từ số liệu thật vòng 1 và số đo evaluator. Không có ảnh VF/CVAT/BEV hoặc Gold thô. Các phần vòng 2/QC5/Gold chưa có bằng chứng được nêu rõ là chưa thực hiện, không trình bày như kết quả hoàn tất.

1. Frame/pre-label: 727 hộp r0, 328 hộp r1 K2; L1 cost chính thức.
2. Dây chuyền thật, 16 snapshot vòng 1 và 21 dòng audit.
3. Thống kê nguồn T, mục tiêu Dương đã báo; chưa có kết quả vòng 2.
4. Sáu luật, recall 9/19 và precision tối thiểu 9/104; hạn chế occlusion.
5. Trạng thái checkpoint và phần còn thiếu; Lead báo đã rà nhãn, chưa lập danh sách QC5. Chưa đưa quyết định nghiệm thu hay số Gold.

Tái lập: `python prep/finish_round1_reports.py --evidence-dir local/submission_review_ug0vei7o` sau khi có các JSON bằng chứng. Không thay số liệu nhãn hoặc audit.
