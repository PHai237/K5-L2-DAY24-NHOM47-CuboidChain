# Tình trạng gom hồ sơ · NHOM47

Đã gom **16 snapshot r0/r1 và 12/12 snapshot vòng 2**, audit r1 và audit r2 đúng schema. Vòng 2 không có dòng lỗi được báo; không tạo audit giả khi người kiểm xác nhận không lỗi.

| Phần việc | T → K1 → K2 | Hộp mỗi snapshot r2 | Nguồn |
| --- | --- | ---: | --- |
| L1 | HAI → HUNG → DUONG | 92 | PR #10 và #11 |
| L2 | DUONG → HA → HUNG | 71 | PR #8, đã gom qua PR #9 và #12 |
| L3 | HUNG → HAI → HA | 92 | Commit `62c570c`, ba receipt ghi xuất muộn và giới hạn capture |
| L4 | HA → DUONG → HAI | 75 | ZIP `handoff_r2_L4_full_20261211T172042.zip` khớp PR #13 nguyên byte |

Bộ v1 gồm bốn r2 K2 khóa tại `62c570c7249fab66fa0ab0bbffc967d9231a13d6`; **330 hộp/24 frame**, [hash](review_records/v1_lock_manifest.json). ZIP current L3/L4 cũ không được đổi tên thành r2; các file mới đến từ hồ sơ theo lượt do máy tác giả cung cấp. Gate máy thành viên ghi nhận theo receipt/biên bản, không tự tuyên bố máy Hải đã đọc API từ xa.

QC5 bản mới: DUONG kiểm toàn bộ **320 hộp trong 50 m và 24 frame**, Lead HAI xác nhận không phát hiện lỗi/E5 và chốt nghiệm thu; thời điểm kiểm không xác định. Phiếu 318 hộp cũ và manifest giữ nguyên byte trong lịch sử. Không còn thiếu CSV; Gold chỉ bổ sung khi có số Coach.
