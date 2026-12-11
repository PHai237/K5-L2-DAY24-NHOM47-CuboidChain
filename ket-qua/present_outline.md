# Nguồn present.pdf

PDF gồm 5 slide, dựng từ số liệu thật vòng 1 và số đo evaluator. Không có ảnh VF/CVAT/BEV hoặc Gold thô. Nhóm báo đã kiểm xong; phần vòng 2/QC5/Gold chưa đủ file được nêu rõ là chưa xác minh hồ sơ, không suy chưa có file thành chưa thực hiện.

1. Frame/pre-label: 727 hộp r0, 328 hộp r1 K2; L1 cost chính thức.
2. Dây chuyền thật, 16 snapshot vòng 1 và 21 dòng audit.
3. Thống kê nguồn T, mục tiêu Dương đã báo và kết quả QC5 toàn bộ lô từng phần; không thay số T vòng 2 bằng số sau K2.
4. Sáu luật, recall 9/19 và precision tối thiểu 9/104; hạn chế occlusion.
5. Nhóm đã nghiệm thu QC5 toàn bộ lô: 318/318 hộp trong 50 m, 24/24 frame, không phát hiện lỗi/E5 theo Hải; nguồn K2 Lead xác nhận giữ nguyên, có ID/hash. Kiểm toàn bộ thay bốc mẫu; lịch sử ban đầu 109 hộp/tám frame giữ nguyên. Hồ sơ theo từng lượt r2 và Gold còn cần nguồn.

Tái lập: `python prep/finish_round1_reports.py --evidence-dir local/submission_review_ug0vei7o` sau khi có các JSON bằng chứng. Không thay số liệu nhãn hoặc audit.
