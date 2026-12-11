"""Prepare an unreviewed QC5 sample from frozen round-2 K2 snapshots (stdlib only)."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit.__main__ import SNAPSHOT_FIELDS, load_schedule, read_csv


def digest(data):
    return hashlib.sha256(data).hexdigest()


def key(box):
    return (box['lat'], box['frame'], box['id'])


def select_sample(boxes, parts, hard_frames, seed):
    """SHA256-ranked sampling without replacement, with explicit strata quotas."""
    if not hard_frames:
        raise ValueError('Cần danh sách frame khó có căn cứ; không tự suy từ cờ script.')
    ranked = sorted(boxes, key=lambda b: (
        digest(json.dumps([seed, *key(b)], ensure_ascii=True,
                          separators=(',', ':')).encode('utf-8')), key(b)))
    if len({key(b) for b in boxes}) != len(boxes):
        raise ValueError('Trùng hộp trong đầu vào.')
    chosen = {}

    def ensure(pool, minimum, name):
        present = sum(key(b) in chosen for b in pool)
        if len(pool) < minimum:
            raise ValueError(f'Không đủ quota {name}: có {len(pool)}, cần {minimum}.')
        for b in pool:
            if present >= minimum:
                break
            if key(b) not in chosen:
                chosen[key(b)] = b
                present += 1

    for part in sorted(parts):
        ensure([b for b in ranked if b['lat'] == part], 10, part)
    ensure([b for b in ranked if b['frame'] in hard_frames], 6, 'frame khó')
    for name, pool in (
        ('Truck/Bus', [b for b in ranked if b['class'] in {'Truck', 'Bus'}]),
        ('30–50 m', [b for b in ranked if 30 < b['dist_m'] <= 50]),
    ):
        if pool:
            ensure(pool, 1, name)
    ensure(ranked, max(60, len(chosen)), 'tổng')
    return [b for b in ranked if key(b) in chosen]


def load_boxes(out_dir, schedule):
    paths = [out_dir / 'snapshots' / f'r2_{part}_K2.csv' for part in sorted(schedule)]
    missing = [p.name for p in paths if not p.is_file()]
    if missing:
        raise ValueError('Chưa có v1 vòng 2: ' + ', '.join(missing))
    boxes = []
    hashes = {}
    for part, path in zip(sorted(schedule), paths):
        hashes[path.name] = digest(path.read_bytes())
        seen = set()
        for row in read_csv(path, SNAPSHOT_FIELDS):
            if row['frame'] not in schedule[part]['frames'].split():
                raise ValueError(f'{path.name}: frame ngoài phân bổ.')
            if not row['id'] or (row['frame'], row['id']) in seen:
                raise ValueError(f'{path.name}: ID rỗng hoặc trùng.')
            seen.add((row['frame'], row['id']))
            values = {k: float(row[k]) for k in ('x', 'y', 'z', 'l', 'w', 'h', 'yaw')}
            if (not all(math.isfinite(v) for v in values.values())
                    or min(values[k] for k in ('l', 'w', 'h')) <= 0
                    or row['class'] not in {'Car', 'Truck', 'Bus', 'Cyclist', 'Pedestrian'}):
                raise ValueError(f'{path.name}: hình học/class không hợp lệ.')
            distance = math.hypot(values['x'], values['y'])
            if distance <= 50:
                boxes.append(dict(row, lat=part, dist_m=distance))
    return boxes, hashes, paths


def freeze_commit(paths, revision):
    commit = subprocess.check_output(
        ['git', 'rev-parse', '--verify', revision + '^{commit}'], cwd=ROOT,
        stderr=subprocess.PIPE).decode().strip()
    for path in paths:
        relative = path.resolve().relative_to(ROOT).as_posix()
        frozen = subprocess.check_output(['git', 'rev-parse', f'{commit}:{relative}'],
                                         cwd=ROOT, stderr=subprocess.PIPE).strip()
        # Honor Git text normalization for Markdown; snapshots/schedules are -text.
        current = subprocess.check_output(['git', 'hash-object', '--path', relative,
                                           '--', str(path.resolve())],
                                          cwd=ROOT, stderr=subprocess.PIPE).strip()
        if frozen != current:
            raise ValueError(f'{relative}: khác commit khóa, cần commit đúng bản v1 trước.')
    return commit


def write_csv(path, fields, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def prepare(out_dir, target, hard_frames, seed, revision, hard_source):
    if not seed.strip() or not hard_source.strip():
        raise ValueError('Seed và căn cứ frame khó không được rỗng.')
    schedule = load_schedule(out_dir / 'schedule_r2.csv')
    boxes, hashes, paths = load_boxes(out_dir, schedule)
    all_frames = {f for row in schedule.values() for f in row['frames'].split()}
    if not hard_frames <= all_frames:
        raise ValueError('Frame khó nằm ngoài bộ phân bổ.')
    sample = select_sample(boxes, schedule, hard_frames, seed)
    commit = freeze_commit(paths + [out_dir / 'schedule_r2.csv',
                                  out_dir / 'guideline_v1.md'], revision)
    # Prefer sparse/empty frames; all scheduled frames remain eligible for the sweep.
    sweep = []
    for part, row in sorted(schedule.items()):
        frame = min(row['frames'].split(), key=lambda f: (
            sum(b['lat'] == part and b['frame'] == f for b in boxes),
            digest(f'{seed}\0{part}\0{f}'.encode())))
        sweep.append(dict(lat=part, frame=frame))
    target.mkdir(parents=True, exist_ok=False)
    fields = (ROOT / 'docs/qc5.csv').read_text(encoding='utf-8-sig').splitlines()[0].split(',')
    write_csv(target / 'qc5.csv', fields, [dict(
        qc_id=f'QC{i:03}', lat=b['lat'], frame=b['frame'], box_id=b['id'],
        **{'class': b['class']}, dist_m=f"{b['dist_m']:.6f}")
        for i, b in enumerate(sample, 1)])
    sweep_fields = (ROOT / 'docs/qc5-frames.csv').read_text(encoding='utf-8-sig').splitlines()[0].split(',')
    write_csv(target / 'qc5-frames.csv', sweep_fields, sweep)
    write_csv(target / 'locators.csv', ['qc_id', 'lat', 'frame', 'class', 'x', 'y', 'z'], [
        dict(qc_id=f'QC{i:03}', **{k: b[k] for k in ('lat', 'frame', 'class', 'x', 'y', 'z')})
        for i, b in enumerate(sample, 1)])
    manifest = dict(status='UNREVIEWED', algorithm='SHA256 rank of compact JSON [seed,part,frame,id]; quotas then fill',
                    seed=seed, frozen_commit=commit, snapshot_sha256=hashes,
                    guideline_sha256=digest((out_dir / 'guideline_v1.md').read_bytes()),
                    schedule_sha256=digest((out_dir / 'schedule_r2.csv').read_bytes()),
                    hard_frames=sorted(hard_frames), hard_frame_source=hard_source,
                    scope='horizontal distance <=50m', population=len(boxes), sample_size=len(sample),
                    per_part={p: sum(b['lat'] == p for b in sample) for p in schedule},
                    hard_count=sum(b['frame'] in hard_frames for b in sample),
                    truck_bus_count=sum(b['class'] in {'Truck', 'Bus'} for b in sample),
                    far_count=sum(b['dist_m'] > 30 for b in sample), sweep=sweep,
                    output_sha256={p.name: digest(p.read_bytes()) for p in target.glob('*.csv')})
    (target / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, default=ROOT / 'ket-qua')
    parser.add_argument('--output', type=Path, required=True, help='Thư mục local mới; không ghi đè')
    parser.add_argument('--hard-frames', type=Path, required=True, help='Một frame khó Coach chỉ định mỗi dòng')
    parser.add_argument('--hard-frame-source', required=True, help='Căn cứ danh sách frame khó')
    parser.add_argument('--seed', required=True)
    parser.add_argument('--v1-commit', required=True)
    args = parser.parse_args()
    try:
        if not args.output.resolve().is_relative_to((ROOT / 'local').resolve()):
            raise ValueError('--output phải nằm trong local/.')
        hard = set(args.hard_frames.read_text(encoding='utf-8-sig').split())
        result = prepare(args.out_dir, args.output, hard, args.seed, args.v1_commit, args.hard_frame_source)
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'STOP: {exc}\n')
    print(f"UNREVIEWED: {result['sample_size']} hộp / {result['population']}; {args.output}")
    print('Chưa có kết quả QC. Người kiểm điền sau khi xem thật; không tự đánh tất cả là đúng.')


if __name__ == '__main__':
    main()
