# Phân bổ frame · NHOM47 · 10/12/2026

Theo thông tin Lead, khi chuẩn bị nhóm chưa nhận danh sách frame hoặc SEED từ Coach. Nhóm chủ động chọn ngẫu nhiên 24 frame từ Data-VF theo quyết định Lead ở Phase 2. SEED **NHOM47-DAY24-20261210** do nhóm tự chọn, **không phải Coach cấp**. Chỉ lấy mẫu một lần trước khi chạy model; không thay frame vì ít vật hoặc dự đoán kém.

Đã kiểm lại toàn bộ 300 BIN hữu hạn, 2100 ảnh khớp timestamp, 35 calibration. Pool theo sequence 01–05, chỉ số 00–59 (đánh số từ 0 theo timestamp BIN được sắp từ điển như công cụ chính thức).

Thuật toán `sha256-rank-v1`: tính `SHA256(UTF8(SEED + "\n" + frame))` cho từng frame; sắp digest tăng dần theo byte, hòa thì sắp mã frame; lấy 24 phần tử đầu theo đúng thứ tự đó. Đây là hoán vị giả ngẫu nhiên xác định từ SEED, lấy không hoàn lại, không phụ thuộc phiên bản PRNG. Không đọc nhãn/model để chọn.

Danh sách đầy đủ theo thứ tự lấy mẫu: [frames.txt](frames.txt). Bằng chứng máy đọc: [allocation_manifest.json](allocation_manifest.json).

| Mục | SHA256 |
| --- | --- |
| 24 frame, UTF-8 không BOM, mỗi frame + LF kể cả dòng cuối | `aca897ef43811ff30c5b7abeb3b0d35e910a37270fafb201f86f6739a6323a0b` |
| Pool 300 mã theo sequence/index, cùng chuẩn LF | `e09f7f54f1a934d6d1fca085f57f688cfac4f7f4a2a5c87e3ad376bc96e9020a` |
| Archive nguồn Data-VF.zip đã có trên máy | `d480cecea787435bc5abd904ae653447d811ff64b68bd637f72555d52410ca6f` |
| Manifest 2405 file dữ liệu (300 BIN, 2100 JPG, 5 JSON chứa 35 calibration) | `6899d93572395901232a034bd0e44de03e1a8e0ec9a75d7ca7391b8ea4abfaf1` |

Hash manifest dữ liệu = SHA256 của các dòng UTF-8 `relative_posix_path + TAB + SHA256(file bytes) + LF`, sắp theo đường dẫn. Chỉ công bố hash tổng; manifest từng file và media giữ local. Lead cho phép dùng revision hiện tại; xác nhận revision riêng của Coach: PENDING.

| Thứ tự lấy mẫu | Phần việc / tác giả | Sáu frame (giữ nguyên thứ tự) |
| --- | --- | --- |
| 1–6 | L1 / HAI | s05f05 s05f43 s04f17 s01f48 s03f02 s02f04 |
| 7–12 | L2 / DUONG | s01f05 s02f06 s03f41 s01f46 s02f26 s03f06 |
| 13–18 | L3 / HUNG | s03f24 s01f57 s03f37 s04f29 s04f26 s05f03 |
| 19–24 | L4 / HA | s04f55 s01f08 s05f42 s05f10 s04f18 s02f55 |

Hai lịch sinh bằng `scripts/session.py` chính thức, không sửa script. Vòng 2 là lịch dự kiến; chưa có lượt kiểm thật. Rerun allocation bị chặn; máy thành viên dùng `prep/allocation.py bootstrap --data ...`, không lấy mẫu lại.
