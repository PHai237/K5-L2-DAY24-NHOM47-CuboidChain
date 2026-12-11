> Lưu vết Phase 0/1. Phase 2 đã được Lead cho phép tự phân bổ và push; dùng [workflow hiện hành](PHASE2_WORKFLOW.md). Các bước chờ frame Coach trong tài liệu cũ đã được thay thế.

# Day 24 — bàn giao Phase 1 — 10/12/2026

Đã bootstrap CVAT/PointPillars CPU và chuẩn bị công cụ local. T1 và thực hành nhãn chưa hoàn thành: chưa nhận SEED/24 frame Coach cấp; không tạo task, session, snapshot, audit thực hành hoặc kết quả Gold. Nhánh giữ `prep/phase0`, không push/merge.

## CVAT và tài nguyên

- Docker Desktop do Lead bật thủ công, daemon **29.9.2**, Desktop **4.98.0**. Đã nhận diện đúng project `cvat`, checkout WSL `/home/phai237/cvat-day2`, không dựng stack mới.
- Proxy `traefik` ban đầu dừng, báo lỗi mount socket cũ; `docker start traefik` khởi động lại container hiện có thành công, giữ binding loopback `127.0.0.1:8080/8090`.
- **GET `http://localhost:8080/api/server/about` HTTP 200, runtime 2.83.0. SDK 2.83.0 khớp runtime.**
- Lead nhập credential trực tiếp trong cửa sổ local: đăng nhập thành công, task API đọc được **71 task**, filter 3D đọc được metadata và đếm **4 task 3D**. Không tải media/annotation, không tạo/sửa/xóa task. Đây chưa phải kiểm trải nghiệm editor 3D bằng mắt trên task Day24.
- `cvat_vector` còn dừng. Lệnh có thao tác start bị bộ duyệt từ chối “blocked by policy”, không nêu lý do chi tiết; không thử vượt chặn. API chính và login/read task đã kiểm được; logging/event pipeline chưa xác minh hoàn chỉnh. Nuclio/model serverless cũ không được khởi động vì lab 3D này dùng script CPU.
- Không tìm thấy file lowspec Day13 trong các thư mục dự án/Downloads và các vị trí WSL đã kiểm. Server hiện có `NUMPROCS=2`; không thay worker/config để giả nhận đã áp dụng lowspec.

| Mốc RAM thật | RAM trống hệ thống |
| --- | ---: |
| Lần quan sát đầu Phase1, Docker đã chạy 16 service, proxy chưa bật | 488,2 MiB |
| Sau bật lại proxy, API runtime đã trả lời | 380,6 MiB |
| Trước selftest không-data | 2,474 GiB |
| Thấp nhất trong các mẫu selftest (mỗi 0,5 giây) | 2,269 GiB |
| Sau selftest | 2,468 GiB |

**Không có phép đo trước khi khởi động lạnh CVAT:** Lead đã bật Docker trước lần quan sát đầu. Hai dòng proxy không phải phép đo chi phí RAM của toàn stack; ứng dụng nền vẫn hoạt động. Các số selftest là RAM trống toàn hệ thống, không phải peak RSS riêng model. MX450 giữ disable; WSL vẫn 6 GB/4 processors/2 GB swap. WorkChatMini PID 3916 được quan sát đang chạy, không đóng/kill app, không đổi cấu hình Windows. Không khẳng định trạng thái đăng nhập/mạng Zalo/Discord từ việc process còn chạy.

## Python và PointPillars

- Dùng lại `.venv` Python **3.11.9** vì requirements Day14 và Day24 tương thích; `pip check` đạt. Không cần venv thứ hai.
- **torch 2.15.0+cpu**, cài từ `https://download.pytorch.org/whl/cpu`; SDK 2.83.0, NumPy 2.4.6, Pillow 13.0.0. Không cài CUDA hoặc model khác.
- Chạy requirements và `scripts/setup_pp.py` **từ gốc `local/day14-tools`**, code Student commit `d86c24f47036ef0d261c02e0b45ce086ce37c525`.
- Upstream đúng commit ghim `620e6b0d07e4cb37b7b0114f26b934e8be92a0ba`; weights **19.410.013 byte**. Không sửa upstream/script chính thức.
- `python scripts/pp_selftest.py` **PASS**, exit 0, khoảng **5,016 giây** toàn tiến trình với giới hạn 2 thread: Python/torch, voxelize 4950 pillar, rotated IoU 0,7071, load model+weights 0,2 giây, `TẤT CẢ OK`.
- Selftest chạy **không `--data`**: voxelization synthetic và kiểm model load, **chưa inference VF**. Nhánh `--data` của script mới inference s05f40; chưa dùng, chưa đo tốc độ hay peak RAM inference sáu frame.

## Dữ liệu

Tìm thấy C:\Users\Admin\Downloads\Data-VF.zip (602.346.287 byte), có mật khẩu Coach. Lead nhập kín tại terminal. Lần đầu Lead đóng cửa sổ giữa chừng; đã tiếp tục bằng kiểm CRC từng file, giữ bản dở trong local và không sửa archive nguồn.

Đã giải nén/kiểm hợp lệ tại data/Data-VF: trực tiếp sequence_01–05, mỗi sequence 60 BIN và 7 camera × 60 ảnh; tổng **300 BIN, 2.100 ảnh, 35 calibration**. BIN được kiểm size và finite, ảnh verify bằng Pillow, calibration đọc bằng helper Day14 chính thức và kiểm finite; receipt chứa SHA256 **2.405 file**. Không có dữ liệu VF được gửi ra dịch vụ AI hoặc đưa vào Git.

Receipt: local/data_vf_receipt.json. **Cấu trúc/integrity đã đạt; revision gói dùng cho đề Day24 chưa được Coach xác nhận.** Chưa dùng để chọn frame hoặc inference.

Không tìm được `best_config.json` cũ; không tự phục dựng cấu hình từ memory. Khi Coach phát đề, nhóm chọn config chung theo T2 hoặc chốt mặc định nếu không ai có, ghi lại căn cứ. Không tune bằng Gold.

## Tooling và hồ sơ

- Helper dùng mã **HAI–DUONG–HUNG–HA** theo thứ tự mới. Vai phụ trách trong TEAM/session ghi là **đề xuất**, không giả chữ ký/xác nhận nhóm.
- Guideline v0 nháp có **6 Rule ID**, đủ occlusion/thưa điểm/hướng/đáy/Car–Truck/độ khít. Đã sửa nhầm lẫn Phase0 về 15–20%: đó là điều kiện vật thưa điểm, không phải ngưỡng `occluded`. Tách mức căn nhãn Day13/14 (±5%/±10%, đáy chạm đường, hướng đúng) với mức phân loại lỗi Day24 (E1/E2/E3…). Bản preview local kiểm đúng 1 trang, chưa xác nhận T1.
- `data-check` kiểm gói/hashes; `prelabel` gọi detector CPU gốc, tuần tự frame, lock chống chạy chồng, kiểm RAM và chặn chạy lại khi task đã có pre-label. Ngưỡng RAM mặc định 2 GiB là dự phòng, chưa phải benchmark bảo đảm.
- `gate` xuất candidate local, chạy checks đã chọn ≥6 luật, yêu cầu xử lý/lý do từng cờ; snapshot r2 chỉ chốt nếu nội dung còn khớp bản đã qua gate và luật chưa đổi. Không thay kiểm bằng mắt hoặc tự chọn luật từ synthetic.
- Giữ snapshot lịch sử, xác minh task/frame/class/schema, gom audit theo lịch và ID của snapshot trước sửa. Evaluator gốc giữ nguyên: T/K1 mọi phần việc, không K2; báo tử/mẫu/null và outside audit.
- PDF PENDING 5 slide chuyển sang `local/templates/present_PENDING.pdf`; không stage/commit dưới hồ sơ hoàn thành. `ket-qua/` chỉ có template Markdown/CSV header và `.gitkeep`, mọi số thực hành chưa có vẫn PENDING.

Các lệnh có thứ tự và validation: **[PHASE1_WORKFLOW.md](PHASE1_WORKFLOW.md)**. Tài liệu Phase0 giữ làm lịch sử và đã dẫn sang workflow hiện hành.

## Kiểm tra và Git

Baseline gốc Phase0: **15/15 PASS**; suite Phase0: **30/30 PASS**. Suite cuối Phase1: **38/38 PASS** (log local/evidence/phase1/tests.txt). pip check và starter setup PASS. Các checkpoint round-1/qc/submit đều **FAIL dự kiến, exit 1**: thiếu lịch/snapshot thật, checks.py chưa được chọn; submit còn thiếu present.pdf thật sau khi chuyển PDF PENDING ra local. Checker dừng sớm ở schedule nên không coi các mục downstream là đã đủ.

Các test bổ sung kiểm data tamper, khóa inference, tránh inference khi đã có nhãn, vai vòng2, gate bắt buộc và hash snapshot sau gate, tiếp tục ZIP giữ bản dở/CRC và chặn traversal. Chỉ là test tạm synthetic, không tạo kết quả thực hành vào hồ sơ. Kiểm 18 đường dẫn nhạy cảm đều được ignore; Gold report Markdown hợp lệ vẫn theo dõi được.

Đã review toàn bộ file Phase0/1; nguồn gốc README/RULES/SUBMISSION/RUBRIC/CHECKPOINTS/TEAM, script chính thức/labkit/tests gốc và requirements giữ nguyên theo manifest hash. `.gitignore` kiểm venv, local/data, BIN/PCD, camera/BEV/CVAT screenshot, weights, Gold nhiều kiểu hoa-thường và credentials. Không dùng `git add -f`.

Branch `prep/phase0`, base `4be293bccb6ee9a00cc9b6a0a1865420552c684d`. Commit local chứa tooling/tài liệu chuẩn bị sau review; SHA xem `git log -1` hoặc báo cáo chat cuối. Không push hoặc merge main. Không có raw VF, receipt private, weights, credential hoặc PDF PENDING trong commit.

Evidence riêng ở `local/evidence/phase1/`: login/API, selftest + RAM samples, pip freeze, test/checkpoint logs, verification summary. Dữ liệu và hash từng file ở receipt local, không gửi public.

## Lead thực hiện tiếp

1. Coach cấp **SEED nguyên văn + đúng 24 frame theo thứ tự**, frame khó và chỉ thị bổ sung; xác nhận đúng gói/revision VF dùng cho đề. Không tự chọn frame thay.
2. Nhóm xác nhận guideline/6 Rule ID, vai đề xuất và gán thử **hai frame được cấp**. Giữ T1 PENDING đến khi có bằng chứng.
3. Nếu Coach có task/pre-label, cung cấp ID thật trên từng máy tác giả: ưu tiên bind/kiểm camera rồi xuất r0, bỏ inference dư. Nếu chưa có, dùng helper sau khi lịch và dữ liệu được xác nhận.
4. Cấp GitHub login và collaborator cho ba bạn; kiểm setup riêng từng máy tác giả. Phase1 chỉ kiểm máy Lead.
5. Theo dõi RAM, giữ WorkChatMini/Zalo/Discord/Vencord. Nếu thiếu RAM cho inference, chờ tài nguyên hoặc dùng pre-label Coach; không tự đóng ứng dụng. Logging `cvat_vector` còn cần Lead xem xét do lệnh tự động bị chặn.
6. Audit r1 rồi nhóm mới chọn luật chính thức; CR/Coach duyệt mọi thay guideline. Chưa có `ket-qua/checks.py`, QC5/Gold/decision hoặc kết luận nhãn thật. Lead duyệt trước push/merge/nộp.
