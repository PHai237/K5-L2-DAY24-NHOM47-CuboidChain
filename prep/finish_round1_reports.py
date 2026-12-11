"""Publish measured round-one statistics; never invent round-two/QC5/Gold results."""
import csv
import hashlib
import json
from pathlib import Path
import textwrap
import argparse

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'local/submission_review_ug0vei7o'
OUT=ROOT/'ket-qua'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path,text):
    path.write_text(text.rstrip()+'\n',encoding='utf-8')


def main(evidence_dir=None):
    global EVIDENCE
    if evidence_dir is not None:
        EVIDENCE=evidence_dir
    metric=read(EVIDENCE/'eval_r1.json')
    audit=read(EVIDENCE/'audit_summary.json')
    cost=read(EVIDENCE/'cost_final_L1.json')
    sha=hashlib.sha256((OUT/'checks.py').read_bytes()).hexdigest()
    source=hashlib.sha256((OUT/'audit_log_r1.csv').read_bytes()).hexdigest()
    lines=['# Script report · NHOM47', '',
      'Số đo thực từ `scripts/script_eval.py` trên tám snapshot T/K1 vòng 1 của L1–L4. Không đo trên K2. Cờ script là gợi ý cần người kiểm xác nhận; không phải audit tự động.', '',
      f'- SHA256 checks.py: `{sha}`.',f'- SHA256 audit vòng 1: `{source}`.',
      f"- Khớp: **{metric['khop']}**; audit so được: **{metric['audit_so_duoc']}**; cờ duy nhất: **{metric['co']}**.",
      f"- Recall: **9/19 = {metric['recall']}**. Precision tối thiểu theo audit: **9/104 = {metric['precision_toi_thieu']}**.",
      '- Hai dòng E5 không có box ID được evaluator báo ngoài mẫu; không cộng chúng vào mẫu số recall so hộp.',
      '- L1 có cung cấp hàng đợi gợi ý script; không mô tả toàn bộ bộ audit như đánh giá mù độc lập.', '',
      '## Theo mã lỗi', '', '| Mã | Audit so được | Cờ | Khớp | Recall | Precision tối thiểu |', '| --- | ---: | ---: | ---: | ---: | ---: |']
    fmt=lambda x:'null' if x is None else str(x)
    for code,v in metric['theo_ma_loi'].items():
        lines.append(f"| {code} | {v['audit']} | {v['co']} | {v['khop']} | {fmt(v['recall'])} | {fmt(v['precision_toi_thieu'])} |")
    lines += ['', '## Sáu luật và căn cứ', '', '| Luật | Căn cứ / giới hạn | Cờ | Khớp audit | Precision tối thiểu |', '| --- | --- | ---: | ---: | ---: |']
    descriptions={
      'R_DAY':'Gốc: khoảng hở đáy >0,30 m; audit E2 L3. Ground có thể sai trên dốc.',
      'R_SIZE':'Gốc: khoảng kích thước tham chiếu; audit E3 L3. Không tự co hộp để hết cờ.',
      'R_PTS':'Gốc: <5 điểm, chỉ nhắc kiểm E6; ít điểm không chứng minh hộp ma.',
      'R_AXIS_DIMENSIONS':'Mới: dài/rộng xe đảo và hoán đổi lại khớp khoảng tham chiếu; audit Bus L3. Không phát hiện ngược đầu 180°.',
      'R_CLASS_DIMENSIONS':'Mới: Car quá cao, không khớp kích thước Car nhưng khớp xe lớn; audit E4 L3. Camera quyết định công năng.',
      'R_OCCLUSION_GEOMETRY':'Mới: hộp gần che bề rộng góc nhìn và ≥50% chiều cao hộp xa; audit E8 là căn cứ nghiên cứu. Không phát hiện cây/rào chưa gán nhãn.'}
    for rule,description in descriptions.items():
        v=metric['theo_luat'].get(rule,dict(co=0,khop=0,precision_toi_thieu=None))
        lines.append(f"| {rule} | {description} | {v['co']} | {v['khop']} | {fmt(v['precision_toi_thieu'])} |")
    lines += ['', 'Ba luật mới đã có test synthetic bắt được ca mục tiêu và các ca phải bỏ qua. Luật occlusion hiện có 14 cờ nhưng 0 khớp audit: chưa có ví dụ bắt đúng trên VF được xác nhận; chưa đạt yêu cầu ví dụ thật cho luật này. Không gọi 14 cờ đó là cờ nhầm khi chưa kiểm bằng mắt.', '',
      '## Ví dụ khớp audit', '', '| Snapshot | Frame | ID nguồn | Mã | Luật |', '| --- | --- | --- | --- | --- |']
    with (EVIDENCE/'eval_r1_flags.csv').open(encoding='utf-8-sig',newline='') as f:flags=list(csv.DictReader(f))
    examples=[];seen=set()
    for row in flags:
        if row['khop_audit']!='1' or row['ma_loi'] in seen:continue
        examples.append(row);seen.add(row['ma_loi'])
        if len(examples)==3:break
    for r in examples:lines.append(f"| {r['snapshot']} | {r['frame']} | {r['box_id']} | {r['ma_loi']} | {r['luat']} |")
    lines += ['', 'Ví dụ cờ nhầm được người kiểm xác nhận: chưa cung cấp, không tự điền. File cờ chi tiết giữ local, không commit.', '',
      '## Lệnh tái lập', '', '```powershell',
      '.venv/Scripts/python.exe scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --data-vf data/Data-VF --round 1 --schedule ket-qua/schedule.csv --out local/eval_r1_new.json --flags-out local/eval_r1_new_flags.csv', '```', '',
      'Dùng tên mới cho mỗi lần đo. `null` chỉ khi mẫu số bằng 0; chưa đo thì không thay bằng 0. Lead báo nhóm đã kiểm xong; chưa có snapshot/audit/gate vòng 2 để đo theo từng lượt. Sáu luật chỉ sinh cờ, không thay guideline hay tự sửa nhãn. Các luật PCA/duplicate nghiên cứu trước đây vẫn không được dùng trên VF.']
    lines += ['', 'Hai dòng audit L4 ghi E1 mức nhẹ, dùng Rule ID về đáy và mô tả “hơi lệch”; cần người kiểm làm rõ góc và Rule ID vì E1 theo bảng Day 24 dùng mức chính/nặng. Giữ nguyên dòng gốc, không tự sửa bằng chứng hoặc mức.']
    write(OUT/'script_report.md','\n'.join(lines))
    counts={(x['tac_gia'],x['ma_loi']):x['so_loi'] for x in audit['loi_tac_gia']}
    member=(OUT/'member_report_v0.md').read_text(encoding='utf-8')
    import re
    for author in ('HAI','DUONG','HUNG','HA'):
        vals=[counts.get((author,'E'+str(i)),0) for i in range(1,9)]
        replacement='| '+author+' | '+' | '.join(map(str,vals+[sum(vals)]))+' |'
        member=re.sub(r'^\| '+author+r' \|(?: (?:PENDING|\d+) \|){9}$',lambda m:replacement,member,flags=re.M)
    member=member.replace('Nguồn audit / hash / số dòng / số lỗi sau lượt 3: PENDING.',
       f'Nguồn: audit_log_r1.csv, SHA256 `{source}`, 21 dòng. Bảng dưới lấy từ audit_report.py, chỉ đếm nguồn T và khử trùng theo định nghĩa chính thức; 0 nghĩa là không có dòng tương ứng, không kết luận nhãn hoàn hảo.')
    member=member.replace('Bảng K1 bỏ lọt (K2 mới bắt) theo E1–E8 / gây thêm / snapshot chứng minh: PENDING.',
       'Theo audit_report.py, lỗi T/PL K2 mới ghi: K1 HUNG còn 4 E8; K1 HA còn 1 E1 và 1 E2. Có 1 dòng E4 nguồn K1 ở L3. Đây là thống kê audit, không tự kết luận theo Gold.')
    write(OUT/'member_report_v0.md',member)
    # Public slides contain only measured label statistics and explicit missing stages.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    plt.rcParams['font.family']='DejaVu Sans'
    slides=[
      ('1 · Gói frame và pre-label',[
       'NHOM47 · L2 · 24 frame, bốn phần việc × sáu frame.',
       'SEED nhóm: NHOM47-DAY24-20261210; không phải Coach cấp.',
       'r0 toàn nhóm: 727 hộp; r1 K2 toàn nhóm: 328 hộp.',
       f"L1 theo prelabel.py cost: giữ {cost['kept']}, sửa {cost['edited']}, xóa {cost['deleted']}, thêm {cost['added']}.",
       f"Chi phí sửa L1: {cost['chi_phi_sua']} so với {cost['final']} nếu vẽ từ đầu; tiết kiệm {cost['tiet_kiem']*100:.1f}% theo cách ghép chính thức.",
       'Các số ghép hình học không phải số lỗi người kiểm xác nhận.']),
      ('2 · Dây chuyền và bằng chứng',[
       'L1: HAI → DUONG → HUNG; L2: DUONG → HUNG → HA.',
       'L3: HUNG → HA → HAI; L4: HA → HAI → DUONG.',
       'Vòng 1: đủ 16 snapshot r0/T/K1/K2; 21 dòng audit.',
       'L1/L2/L3/L4 K2: 92 / 69 / 92 / 75 hộp.',
       'K1/K2 kiểm trên máy tác giả; vòng 2 đổi K1 và K2.']),
      ('3 · Điểm yếu → hành động → kết quả',[
       'Nguồn T trong audit: DUONG 4 E8 + 2 E5; HUNG 2 E8 + 1 E1 + 1 E3 + 1 E4; HA 2 E1; HAI 0 dòng.',
       'Dương đã đề xuất mở camera kiểm occluded từng hộp: từ 4/69 × 10 = 0,58 lỗi/10 hộp, mục tiêu ≤0,3.',
       'Kết quả QC5 L1/L2/L3/L4: 0/32, 0/30, 0/29, 0/18 hộp lỗi theo xác nhận Lead.',
       'QC5 khác phạm vi/stage T vòng 2; chưa dùng để tự tính tỷ lệ đạt mục tiêu cải thiện.',
       'Mục tiêu của các thành viên còn lại cần tự xác nhận; không xếp hạng người kiểm.']),
      ('4 · Script QC: số đo vòng 1',[
       'Sáu luật: đáy, kích thước, số điểm, đảo trục kích thước, nghi vấn class, occlusion hình học.',
       'Chạy đúng tám snapshot T/K1; không chạy K2 để đo recall.',
       'Recall: 9/19 = 47,4%. Precision tối thiểu: 9/104 = 8,7%.',
       'R_AXIS_DIMENSIONS: 1/1 khớp; R_DAY: 6/64; R_CLASS_DIMENSIONS: 1/3.',
       'Occlusion hình học: 0/14 khớp. Chưa chứng minh hiệu quả trên cây/rào chưa có hộp.',
       'Hai E5 không có hộp nằm ngoài mẫu recall; cờ không khớp chưa tự coi là nhầm.']),
      ('5 · Quyết định và phần còn thiếu',[
       'Checkpoint round-1 PASS cấu trúc. qc/submit chưa PASS.',
       'Repo thiếu 12 snapshot vòng 2; nhóm báo đã kiểm xong, không phát hiện lỗi.',
       'Nhóm đã chốt QC5: Hải kiểm khoảng 11h ngày 11/12, 0/109 hộp lỗi và 0/8 frame phát hiện E5.',
       'Phiếu đã có ID/hash: L1/L2/L3/L4 = 32/30/29/18; 5 Truck/Bus, 33 hộp >30–50 m.',
       'Kết quả kiểm nhóm đã chốt; đối chiếu hồ sơ còn thiếu bộ r2 K2 v1, căn cứ frame khó/cách lấy mẫu.',
       'Chưa nhận số Gold: chưa có bài học định lượng từ Gold.',
       'Cần gom đúng hồ sơ theo lượt và hoàn tất exit ticket cá nhân.'])]
    with PdfPages(OUT/'present.pdf') as pdf:
        for index,(title,items) in enumerate(slides,1):
            fig=plt.figure(figsize=(13.333,7.5),facecolor='#f5f8fb')
            fig.text(.055,.88,title,fontsize=25,weight='bold',color='#123f56')
            y=.75
            for item in items:
                wrapped=textwrap.fill(item,width=100)
                fig.text(.07,y,'• '+wrapped,fontsize=16,color='#173044',va='top',linespacing=1.5)
                y-=(wrapped.count('\n')+1)*.051+.035
            fig.text(.055,.045,'NHOM47 · Báo cáo số liệu và kết quả kiểm đã xác nhận',fontsize=11,color='#52667a')
            fig.text(.92,.045,str(index)+'/5',fontsize=11)
            pdf.savefig(fig);plt.close(fig)
    write(OUT/'present_outline.md','''# Nguồn present.pdf

PDF gồm 5 slide, dựng từ số liệu thật vòng 1 và số đo evaluator. Không có ảnh VF/CVAT/BEV hoặc Gold thô. Nhóm báo đã kiểm xong; phần vòng 2/QC5/Gold chưa đủ file được nêu rõ là chưa xác minh hồ sơ, không suy chưa có file thành chưa thực hiện.

1. Frame/pre-label: 727 hộp r0, 328 hộp r1 K2; L1 cost chính thức.
2. Dây chuyền thật, 16 snapshot vòng 1 và 21 dòng audit.
3. Thống kê nguồn T, mục tiêu Dương đã báo và kết quả QC5 từng phần; không thay số T vòng 2 bằng tập QC5 khác phạm vi.
4. Sáu luật, recall 9/19 và precision tối thiểu 9/104; hạn chế occlusion.
5. Nhóm đã chốt QC5: phiếu 109 hộp và tám frame, 0 lỗi/E5 theo Hải; nguồn r1 K2 Lead xác nhận giữ nguyên, có ID/hash. Đủ quota số lượng/mỗi phần/class/khoảng cách. Phần đối chiếu hồ sơ vẫn thiếu bộ r2 K2 v1 và căn cứ frame khó/lấy mẫu theo đề; không phủ nhận kết quả kiểm nhóm đã chốt. Chưa có số Gold.

Tái lập: `python prep/finish_round1_reports.py --evidence-dir local/submission_review_ug0vei7o` sau khi có các JSON bằng chứng. Không thay số liệu nhãn hoặc audit.
''')
    print('Measured reports and five-slide progress PDF written; no human review or round-two results created')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-dir',type=Path,default=EVIDENCE)
    main(parser.parse_args().evidence_dir)
