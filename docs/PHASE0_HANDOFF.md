> Lưu vết Phase 0/1. Phase 2 đã được Lead cho phép tự phân bổ và push; dùng [workflow hiện hành](PHASE2_WORKFLOW.md). Các bước chờ frame Coach trong tài liệu cũ đã được thay thế.

# Bàn giao Day 24 — Phase 0 — 10/12/2026

> Báo cáo lịch sử trước Phase 1; trạng thái môi trường hiện hành xem `PHASE1_HANDOFF.md`. PDF PENDING trong báo cáo này đã chuyển sang `local/templates/present_PENDING.pdf`; không đưa vào commit hồ sơ.

Đã triển khai phần chuẩn bị local và kiểm thử. **Chưa sẵn sàng thực hành CVAT/PointPillars:** thiếu API CVAT đang chạy, dữ liệu chính thức, môi trường model và đề Coach. Không tạo session thật, chọn frame, tạo/sửa task, gán/kiểm nhãn hoặc tự quyết định QC.

## 1. Repo, branch, commit, git status

- Repo: `C:\My Future\K5-L2-DAY24-NHOM47-CuboidChain`.
- Origin: https://github.com/PHai237/K5-L2-DAY24-NHOM47-CuboidChain — API xác minh **Public**, là fork của Student chính thức.
- Upstream: https://github.com/VinUni-AI20k/K5-L23-Day24-Cuboid-Chain-Student.
- HEAD local: `4be293bccb6ee9a00cc9b6a0a1865420552c684d`, cùng HEAD upstream và origin đã kiểm qua `ls-remote`.
- Nhánh local: `prep/phase0`, tách từ working tree sạch ban đầu. Chưa tạo commit mới.
- Thay đổi: 1 file tracked sửa (`.gitignore`), 25 file mới ở `scripts/day24_helper.py`, `prep/`, `tests/test_phase0.py`, tài liệu Phase 0 và template `ket-qua/`. Tất cả chưa stage; không push/merge.
- GitHub CLI xác thực `PHai237`. Danh sách collaborator hiện chỉ `PHai237` (admin); chưa có ba bạn còn lại, chưa gửi lời mời.

Đã đọc README, RULES, SUBMISSION, RUBRIC, CHECKPOINTS, TEAM, `docs/lab-day24.html`, `ngay-24/lab-24.md`, toàn bộ scripts/labkit/tests gốc. Hash các nguồn gốc ở `local/evidence/official_sources_sha256.json`; các file này và evaluator không bị sửa. Không có AGENTS.md áp dụng ở repo/cha đã kiểm.

## 2. Python, CVAT, SDK và phần cứng

| Mục | Thực tế đã kiểm |
| --- | --- |
| Windows | Windows 11 Home Single Language, 10.0.26300 |
| CPU/RAM | i7-1165G7, 4 nhân/8 luồng; RAM khả dụng cho OS 15,77 GiB (máy 16 GB) |
| RAM trống | Biến động khi kiểm; lần ghi evidence cuối khoảng 1,08 GiB; chưa phù hợp mở thêm inference nặng |
| GPU | Iris Xe OK; MX450 2 GiB đang disable, ConfigManagerErrorCode=22; giữ nguyên |
| WSL2 | Ubuntu, kernel 6.18.58.1; cấu hình vẫn memory=6GB/processors=4/swap=2GB; đọc trong WSL tổng RAM 5928 MiB, swap 2048 MiB |
| Ổ C | Evidence cuối còn khoảng 24,83 GiB; không dùng dung lượng ảo WSL làm dung lượng đĩa vật lý |
| Python hệ thống mặc định | 3.14.7; có Python 3.11/3.12/3.13 |
| Python Day 24 | `.venv`, **3.11.9**, riêng repo |
| Packages | cvat-sdk **2.83.0**, NumPy 2.4.6, matplotlib 3.11.2; pypdf 7.3.1 dùng đọc lại PDF |
| CVAT checkout hiện tại | Ubuntu `/home/phai237/cvat-day2`, tag **v2.83.0**, commit `678221a53665cded90e20822ba50704fd21e44ca`; detached HEAD, có file nuctl untracked cũ, không chỉnh |
| CVAT runtime/API | **PENDING**: Docker daemon không kết nối được, `localhost:8080/api/server/about` không truy cập được |
| Docker CLI | 29.9.2, context desktop-linux; chưa xác minh được container/image/task hiện tại |

SDK khớp nhánh checkout CVAT; **chưa thể kết luận khớp server runtime**. Bản compose sao lưu tháng 11 ghi 2.74.1 là bản cũ, không dùng thay bằng chứng runtime. Không nâng cấp CVAT, thay DB/container/volume hoặc bật MX450.

## 3. Kết quả baseline và kiểm tra

| Kiểm tra thật | Kết quả |
| --- | --- |
| Baseline gốc trước triển khai, `python -m unittest discover -s tests -v` | **15/15 PASS**, 9,751 giây; dùng synthetic và fake CVAT theo tests gốc, không phải server thật |
| Suite với test Phase 0 | **30/30 PASS**; 15 gốc + 15 mới, thời gian lần chạy cuối trong log |
| `python check_setup.py` không đối số | PASS: chỉ chứng minh lệnh starter mở được |
| `python -m pip check` | PASS, không broken requirements |
| `labkit --checkpoint round-1` | FAIL dự kiến (exit 1): thiếu schedule thật |
| `labkit --checkpoint qc` | FAIL dự kiến (exit 1): thiếu schedule thật |
| `labkit --checkpoint submit` | FAIL dự kiến (exit 1): thiếu schedule thật và checks.py đã chọn |
| CSV template | 5 file đúng byte/schema nguồn gốc, mỗi file chỉ header, không có dòng thực hành |
| PDF template | 5 trang, mỗi trang có PENDING, đọc lại tiếng Việt; 0 ảnh raster nhúng |
| Snapshot/session thật | 0 snapshot; chưa có schedule, SEED hoặc session manifest thật |

Checker dừng sớm ở schedule nên các thiếu sót downstream vẫn còn: toàn bộ snapshot, số đo, CR, QC, Gold và kiểm thủ công. Không coi file PENDING là hoàn tất. Log UTF-8 và summary ở `local/evidence/` (`tests_final.txt`, `verification.json`, các log checkpoint).

Lần cài requirements đầu lỗi decode cp1252 do comment tiếng Việt; đã xử lý bằng `PYTHONUTF8=1`/`-X utf8`, không sửa requirements gốc. Cài lại thành công và các kiểm tra trên đã chạy sau đó.

## 4. Data-VF và Day 14

Đường dẫn cũ `C:\My Future\Day14_Lab` không còn; `C:\My Future\Day13_Lab\data\Data-VF` không tìm thấy trong lần quét hiện tại. Đã tìm tên `pp_selftest.py`, `best_config.json`, Data-VF, weights PointPillars và `epoch_160.pth` trong các vị trí dự án/user, các file có thể truy cập trên C và `/home`, `/opt` Ubuntu. Không tìm thấy bản dữ liệu/config/weights/môi trường Day 14 cũ. Không đọc nội dung archive sao lưu hoặc truy tìm Gold.

Đã clone **chỉ code Student Day 14** vào `local/day14-tools`, commit `d86c24f47036ef0d261c02e0b45ce086ce37c525`; thư mục được ignore. Đây là code chuẩn bị mới, không phải môi trường thực hành cũ đã phục hồi. Không tải lại VF, torch hay model.

## 5. PointPillars và khả năng chạy

Day 14 chính thức hỗ trợ PyTorch CPU và ops thay CUDA; không cần bật MX450. Tuy nhiên hiện chưa có torch/weights/upstream model đã setup trong môi trường Day 24, chưa có dữ liệu và RAM trống thấp. **Chưa chạy `pp_selftest.py`, chưa inference, chưa đo tốc độ/peak RAM và chưa khẳng định máy chạy được sáu frame trong thời hạn.**

Khi có gói chính thức và đủ RAM, khôi phục venv CPU riêng rồi chạy selftest gốc với `--data`; script này có inference một frame cố định, vì vậy không tự chạy trước khi đủ điều kiện. Nếu Coach có pre-label/task chuẩn bị sẵn, kiểm đúng sáu frame rồi nạp/xuất r0 theo đề. Không tự tune hoặc dùng config cũ trong memory thay bản thật của nhóm.

## 6. Công cụ, hồ sơ và lệnh chạy

- `scripts/day24_helper.py`: gọi script gốc cho setup, session hai vòng, file sáu frame, tạo/bind task, convert/push, snapshot, gom audit, evaluator và checkpoint. Task binding kiểm local/3D/sáu frame/năm lớp/Shape; snapshot ghi mới, kiểm schema và lưu task ID/hash receipt riêng. Chưa test API thật.
- `prep/qc_candidates.py`: ba ứng viên IoU/PCA/phân bố điểm, cộng ba luật starter khi thử synthetic. Không tạo `ket-qua/checks.py` hoặc chọn luật chính thức. PCA không kết luận ngược đầu 180°; occlusion, thưa điểm, một mặt hoặc nhiều hộp gần nhau làm luật mới abstain.
- `prep/QC_RESEARCH.md`: contract, giả định/ngưỡng, giới hạn, numerator/denominator/null và quy trình xem audit r1 rồi mới chọn luật. AI chỉ dùng synthetic theo xác nhận của Lead.
- `ket-qua/`: TEAM/session; guideline v0/v1; hai audit; CR; script/member reports; QC5/frame sweep; decision; gold report; nguồn outline và PDF 5 slide PENDING; checklist đủ rubric. Vai phụ trách chưa được giao vẫn PENDING.
- `.gitignore`: bổ sung weights và chặn XML, BEV/camera/credentials dưới hồ sơ. Không stage dữ liệu; không có dữ liệu VF/Gold/screenshot/credentials được thêm. PDF chỉ có chữ.

```powershell
$env:PYTHONUTF8 = '1'
$py = (Resolve-Path '.\.venv\Scripts\python.exe').Path
& $py -X utf8 scripts/day24_helper.py --help
& $py -X utf8 scripts/day24_helper.py setup
& $py -X utf8 -m unittest discover -s tests -v
```

Các lệnh có tham số thật cho session/task/pre-label/snapshot/eval ở **`docs/PHASE0_WORKFLOW.md`**. Chỉ chạy theo chặng thực hành sau khi có đề. K1/K2 phải Save, kiểm bằng mắt và ghi audit trên máy tác giả; helper không làm thay. Ảnh BEV phục vụ xem cờ để `local/bev`, không đưa vào public/PDF.

## 7. Blocker

1. Docker daemon chưa chạy/kết nối được; chưa xác minh API version, đăng nhập, task API hoặc task cũ. Khởi động Docker Desktop tự động bị bộ duyệt từ chối với “blocked by policy”, không có lý do chi tiết; không thử vượt chặn.
2. Không tìm thấy Data-VF bản dùng được, weights/config/venv PointPillars cũ. Thiếu torch và model; selftest chưa thực hiện.
3. Chưa có SEED, danh sách 24 frame, frame khó hoặc các chỉ thị đặc thù Coach. Không sinh lịch thật trước đề.
4. RAM trống thấp; cần giảm tải ứng dụng trước CVAT/inference. Không tự đóng ứng dụng của Lead.
5. Ba thành viên chưa có collaborator trong danh sách hiện tại; cần tài khoản GitHub và Lead quản lý lời mời.
6. Chưa phân vai guideline/script/audit/QA; từng máy tác giả chưa được kiểm riêng. Guideline Day 13/Bảng 4.3 và các tiêu chí mơ hồ cần nhóm đối chiếu trước T1.

## 8. Lead cần cung cấp khi Coach phát đề

1. **SEED nguyên văn + đúng 24 frame theo đúng thứ tự Coach cấp**, nguồn/thời điểm nhận, frame khó và các chỉ thị đi kèm. Không cần agent chọn frame.
2. **Đường dẫn/gói Data-VF chính thức**, dấu vết phiên bản/hash nếu Coach cung cấp; xác nhận có được tái dùng gói Day 13/14 hay phải bản Day 24 riêng. Không gửi VF lên AI.
3. **Task Coach chuẩn bị sẵn hay cần tạo mới**, task ID thật và máy tác giả tương ứng cho L1–L4; ai có pre-label chuẩn bị sẵn. Tên đăng nhập local nhập ở terminal; mật khẩu nhập kín, không gửi trong chat.
4. **Bản Day 14 thật còn lưu ở đâu**, `best_config.json` của từng người và đường dẫn weights/venv nếu có. Nhóm chọn config chung theo T2 hoặc xác nhận dùng mặc định nếu không ai có; không cần tải lại khi tìm được bản hợp lệ.
5. **Người phụ trách guideline/script/audit/QA, GitHub login ba bạn**, và xác nhận setup từng máy tác giả. NHOM47/L2/thứ tự Hải–Dương–Hùng–Hạ đã chốt, không cần xác nhận lại.
6. **Guideline/Bảng 4.3 Day 13, yêu cầu bổ sung/phạm vi AI, deadline và kênh nộp** Coach công bố; CR/đơn đổi yêu cầu chỉ ghi khi được phát và duyệt.

Gold không phải đầu vào chuẩn bị. Đợi Coach mở ở T8 rồi chỉ ghi số được phép vào report. Lead kiểm báo cáo trước bất kỳ commit/push/merge hay nộp LMS nào.
