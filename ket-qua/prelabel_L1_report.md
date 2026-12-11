# Pre-label L1 · NHOM47 · dữ liệu thật

Đã chạy CPU chính thức trên đúng sáu frame L1 và nạp vào task trống trên máy Hải. Đây là nhãn gợi ý ban đầu, **chưa được Hải/K1/K2 kiểm bằng mắt**; không phải số liệu QC hoặc Gold. Không sửa annotation thay thành viên.

- CVAT runtime / SDK: 2.83.0 / 2.83.0; Python 3.11.9; torch 2.15.0+cpu, CUDA build = null.
- Task **88**, Job **77**, tên `D14-DAY24-NHOM47-L1-A`.
- Job chỉ mở trên máy Hải: http://localhost:8080/tasks/88/jobs/77.
- API kiểm đủ 6 PCD có nội dung và 7 camera/frame; đã đọc ZIP context và verify ảnh tại máy, không gửi media ra ngoài.
- 5 class cuboid: Car, Truck, Bus, Cyclist, Pedestrian. Tất cả annotation là Shape; không Track/Tag.
- Config mặc định chính thức `Config()`, không có best_config chung đã được nhóm thống nhất. 4 passes tuần tự/frame, score_thr=0.1, min_points=0; không điều chỉnh sau khi thấy kết quả.
- Day14 commit `d86c24f47036ef0d261c02e0b45ce086ce37c525`; upstream PointPillars `620e6b0d07e4cb37b7b0114f26b934e8be92a0ba`.

| Frame theo thứ tự phân bổ | Prediction | Import Shape | Export r0 |
| --- | ---: | ---: | ---: |
| s05f05 | 30 | 30 | 30 |
| s05f43 | 25 | 25 | 25 |
| s04f17 | 22 | 22 | 22 |
| s01f48 | 40 | 40 | 40 |
| s03f02 | 20 | 20 | 20 |
| s02f04 | 29 | 29 | 29 |
| Tổng | 166 | 166 | 166 |

| Class | Cuboid pre-label |
| --- | ---: |
| Bus | 0 |
| Car | 128 |
| Cyclist | 33 |
| Pedestrian | 5 |
| Truck | 0 |

Prediction JSON và CSV chuyển đổi giữ trong `local/`, không commit. Import dùng `scripts/prelabel.py push` chính thức, export bằng `scripts/export_snapshot.py`. Không bỏ qua hộp; multiset frame/class/tọa độ/kích thước/yaw/occlusion khớp ở độ chính xác 5 chữ số thập phân. ID `p<n>` của bản chuyển đổi được server cấp ID annotation thật, không dùng ID prediction làm ID audit. CVAT sắp frame từ điển: s01f48 s02f04 s03f02 s04f17 s05f05 s05f43; khác thứ tự lấy mẫu, đã đối chiếu theo tên.

Snapshot bất biến: [r0_L1.csv](snapshots/r0_L1.csv), 166 dòng nhãn + header, 12065 byte. SHA256 **`7104c3d19687d125eb9be0159fe05c6a7bc97171dd363720937f8da6756dc20d`**. `.gitattributes` giữ nguyên byte CRLF của export khi stage/checkout trên Windows. r0 chỉ phản ánh SDK đã lưu thành công; xác nhận bằng mắt và lượt Save của người gán chưa diễn ra. Chưa có snapshot T/K1/K2, audit lỗi hay kết quả nghiệm thu.

| Lần chạy | Kết quả | Inference trong script | Toàn tiến trình | RAM khả dụng trước / thấp nhất / sau (GiB) |
| --- | --- | ---: | ---: | --- |
| Selftest VF s05f40 | PASS, 35 box, mọi kiểm tra OK | 5,4 s | 12.625 s | 3.515 / 2.939 / 3.563 |
| Sáu frame L1 | PASS, 166 box | 25,5 s (cộng các số đã làm tròn) | 29.156 s | 3.784 / 3.291 / 3.803 |

Đây là RAM khả dụng **toàn hệ thống**, không phải RAM riêng model. Monitor lấy mẫu mỗi khoảng 0,5 s và kiểm API khoảng 10 s: mọi lần đọc trong cả hai lượt đều HTTP 200, runtime 2.83.0; không chạm ngưỡng dừng. OMP/MKL/OpenBLAS giới hạn 2 thread, chỉ một inference chạy tại một thời điểm. WorkChatMini vẫn chạy, không đổi WSL/GPU hoặc tắt ứng dụng.

Giới hạn phép đo CPU/RSS: bản monitor lúc chạy VF đo nhầm PID redirector của venv Windows, nên các trường cpu_seconds/peak_rss_bytes trong receipt đầu **không đại diện model** và không dùng làm số CPU/peak RAM model. Một quan sát CIM khi L1 đang chạy thấy Python thực PID 8356 có working set 422801408 byte (~403 MiB), CPU tích lũy 38,328125 CPU-s; đây không phải tổng cuối/peak. Tool đã sửa để đo cả cây tiến trình và regression test đã PASS; không chạy lại VF chỉ để lấy số đẹp. Log/resource gốc vẫn giữ local, không viết lại thành kết quả đo mới.

Hải tiếp tục mở đủ 6 frame và camera/Top/Side/Front, cùng nhóm thử hai frame và chốt guideline; sau đó làm lượt T, Save và xuất r1_L1_T. Không chỉnh hoặc xuất lại r0. K1 vòng 1 DUONG rồi K2 HUNG sang máy Hải; vòng 2 dự kiến HUNG rồi DUONG.
