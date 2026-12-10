"""Private, read-only, low-memory QC viewer. No annotation/audit writes or model inference."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import getpass
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import math
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from urllib.parse import parse_qs, urlsplit

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import checks_starter as checks
from scripts.prelabel import read_snapshot


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def write_json(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)


def capture(part, user, host, out):
    """Read existing bound author task, then delegate export to the unchanged official CLI."""
    from types import SimpleNamespace
    from scripts import day24_helper as h
    if not out.resolve().is_relative_to((ROOT/'local').resolve()):
        raise ValueError('Capture output must stay under local/')
    assignment = h.part(part)
    _, binding = h.registry(SimpleNamespace(part=part,author=assignment['T'],host=host))
    r0 = h.OUT/'snapshots'/f'r0_{part}.csv'
    r0_hash = digest(r0)
    out.mkdir(parents=True,exist_ok=False)
    previous = os.environ.get('CVAT_PASSWORD')
    os.environ['CVAT_PASSWORD'] = previous or getpass.getpass('CVAT password (local only): ')
    try:
        with h.login(host,user) as client:
            task = client.tasks.retrieve(binding['task'])
            frames, annotations = h.verify_task(task,assignment['frames'].split())
            jobs = list(task.get_jobs())
            if len(jobs) != 1:
                raise ValueError('Expected one job for six frames')
            labels = {label.id:label.name for label in task.get_labels()}
            expected = sorted((frames[s.frame],str(s.id),labels[s.label_id],
                               *s.points[:3],*s.points[6:9],s.points[5] % math.tau,int(s.occluded))
                              for s in annotations.shapes)
            task_name, dimension = task.name, str(task.dimension)
        snapshot = out/f'current_{datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")}.csv'
        subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/export_snapshot.py'),
                        '--host',host,'--user',user,'--task',str(binding['task']),'--out',str(snapshot)],
                       cwd=ROOT,check=True)
        actual = sorted((r['frame'],r['id'],r['class'],*(float(r[k]) for k in ('x','y','z','l','w','h','yaw')),int(r['occluded']))
                        for r in h.snapshot_rows(snapshot,frames))
        if actual != expected or digest(r0) != r0_hash:
            raise ValueError('Export differs from SDK read or r0 changed; preserve files for diagnosis')
        receipt = dict(task=binding['task'],job=jobs[0].id,task_name=task_name,dimension=dimension,
                       frames=frames,frame_count=len(frames),shape_count=len(actual),snapshot=str(snapshot),
                       snapshot_sha256=digest(snapshot),r0_sha256=r0_hash,read_only=True,
                       utc=datetime.now(timezone.utc).isoformat())
        write_json(out/'export_receipt.json',receipt)
        print('QC EXPORT READY:',out,flush=True)
        return receipt
    finally:
        if previous is None:
            os.environ.pop('CVAT_PASSWORD',None)
        else:
            os.environ['CVAT_PASSWORD'] = previous


def resolve_frame(data, frame):
    match = re.fullmatch(r's(\d{2})f(\d{2})', frame)
    if not match:
        raise ValueError('Invalid VF frame')
    sequence, index = match.groups()
    folder = data / f'sequence_{sequence}'
    bins = sorted((folder / 'lidar').glob('*.bin'))
    if int(index) >= len(bins):
        raise ValueError('VF frame BIN missing')
    path = bins[int(index)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError('VF BIN size invalid')
    cameras = {camera.name: camera / (path.stem + '.jpg')
               for camera in sorted((folder / 'cameras').glob('cam*')) if camera.is_dir()}
    if any(not image.is_file() for image in cameras.values()):
        raise ValueError('Camera timestamp does not match BIN')
    return path, cameras


def summarize(rows, flags):
    classes = {(r['frame'], r['id']): r['class'] for r in rows}
    if any((r['frame'], r['box_id']) not in classes for r in flags):
        raise ValueError('Flag does not belong to matching snapshot')
    grouped = []
    for frame, cls, code in sorted({(r['frame'], classes[r['frame'], r['box_id']], r['ma_loi']) for r in flags}):
        selection = [r for r in flags if r['frame'] == frame and classes[r['frame'], r['box_id']] == cls and r['ma_loi'] == code]
        grouped.append(dict(frame=frame, cls=cls, code=code, flags=len(selection),
                            unique_boxes=len({r['box_id'] for r in selection})))
    def counts(key):
        return dict(Counter(key(r) for r in flags))
    distributions = {}
    for dimension in ('frame','class','code'):
        def key(row):
            return row['frame'] if dimension == 'frame' else classes[row['frame'],row['box_id']] if dimension == 'class' else row['ma_loi']
        values = sorted({key(row) for row in flags})
        if dimension in {'frame','class'}:
            values = sorted(set(values) | {row['frame' if dimension=='frame' else 'class'] for row in rows})
        distributions[dimension] = {value:dict(flags=sum(key(row)==value for row in flags),
             unique_boxes=len({(row['frame'],row['box_id']) for row in flags if key(row)==value})) for value in values}
    return dict(total_boxes=len(rows), within_50m=sum(math.hypot(float(r['x']), float(r['y'])) <= 50 for r in rows),
                flags=len(flags), unique_flagged_boxes=len({(r['frame'], r['box_id']) for r in flags}),
                by_code=counts(lambda r: r['ma_loi']), by_frame=counts(lambda r: r['frame']),
                by_class=counts(lambda r: classes[r['frame'], r['box_id']]), breakdown=grouped,
                distributions=distributions)


def describe(box, ctx, flags):
    ground = ctx.ground_z(box)
    points = len(ctx.points_in_box(box))
    bottom = box['z'] - box['h'] / 2
    reasons = []
    bounds = ctx.size_range(box['cls'])
    for flag in flags:
        rule = flag['luat']
        if rule == 'R_DAY':
            detail = f'bottom={bottom:.4f} m; ground={ground:.4f} m; |delta|={abs(bottom-ground):.4f} > 0.3 m' if ground is not None else 'Ground unavailable'
        elif rule == 'R_SIZE':
            detail = '; '.join(f'{axis}={box[axis]:.3f} outside [{low:.3f}, {high:.3f}] m'
                               for axis, (low, high) in zip(('l','w','h'), bounds) if not low <= box[axis] <= high)
        elif rule == 'R_PTS':
            detail = f'{points} points < 5; sparse/occluded objects need human review; not proof of a ghost'
        else:
            detail = 'Research flag; human confirmation required'
        reasons.append(dict(code=flag['ma_loi'], rule=rule, detail=detail))
    return dict(box, point_count=points, ground=ground, bottom=bottom, flags=reasons)


def prepare(snapshot, r0, receipt, data, out):
    if not out.resolve().is_relative_to((ROOT / 'local').resolve()):
        raise ValueError('QC results must stay under local/')
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads(receipt.read_text(encoding='utf-8'))
    if digest(snapshot) != meta['snapshot_sha256'] or digest(r0) != meta['r0_sha256']:
        raise ValueError('Snapshot/r0 hash differs from export receipt')
    sources = {'r0': r0, 'current': snapshot}
    results, series = {}, {}
    for name, path in sources.items():
        flags_path = out / (name + '_flags.csv')
        if flags_path.exists():
            raise ValueError('QC flags already exist; use a fresh output directory')
        run = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT/'scripts/checks_starter.py'), str(path),
                              '--data-vf', str(data), '--out', str(flags_path)], capture_output=True,
                             text=True, encoding='utf-8', check=True, cwd=ROOT)
        flags = read_csv(flags_path)
        rows = read_csv(path)
        results[name] = summarize(rows, flags)
        results[name]['sha256'] = digest(path)
        results[name]['official_stdout'] = run.stdout
        results[name]['official_stderr'] = run.stderr
        boxes = read_snapshot(path)
        for box in boxes:
            box['occluded'] = box['occluded'] == '1'
        series[name] = (boxes, flags)
    if (len(meta['frames']) != 6 or len(set(meta['frames'])) != 6
            or not {r['frame'] for r in read_csv(snapshot)} <= set(meta['frames'])
            or len(read_csv(snapshot)) != meta['shape_count']):
        raise ValueError('Snapshot differs from verified task metadata')
    if any(box['frame'] not in meta['frames'] for boxes, _ in series.values() for box in boxes):
        raise ValueError('Snapshot/prelabel frame outside verified task')
    cost = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT/'scripts/prelabel.py'), 'cost', str(r0), str(snapshot)],
                          capture_output=True, text=True, encoding='utf-8', check=True, cwd=ROOT)
    results['cost'] = json.loads(cost.stdout)
    frames = {}
    for index, frame in enumerate(meta['frames']):
        _, cameras = resolve_frame(data, frame)
        points = checks.load_points(data, frame)
        if not np.isfinite(points).all():
            raise ValueError('Nonfinite VF points')
        item = dict(index=index, cameras=sorted(cameras), total_points=len(points), versions={})
        for name, (boxes, flags) in series.items():
            frame_boxes = [box for box in boxes if box['frame'] == frame]
            ctx = checks.Context(points, frame_boxes)
            item['versions'][name] = [describe(box, ctx, [r for r in flags if (r['frame'], r['box_id']) == (frame, box['id'])]) for box in frame_boxes]
        frames[frame] = item
        del points
    results.update(metadata=meta, frames=frames, candidates='NOT RUN ON VF: permission recorded for synthetic only',
                   warning='Flags are not confirmed errors or human audit. ROI of official checker is center distance <=50 m; all snapshot boxes remain visible. E5 requires a full manual sweep.')
    if digest(r0) != meta['r0_sha256'] or digest(snapshot) != meta['snapshot_sha256']:
        raise ValueError('Source snapshot changed during QC')
    write_json(out/'report.json', results)
    write_json(out/'viewer.json', results)
    flagged = []
    for frame, item in frames.items():
        for box in item['versions']['current']:
            if box['flags']:
                flagged.append(dict(frame=frame, cvat_index=item['index'], server_id=box['id'], cls=box['cls'],
                                    points=box['point_count'], flags='; '.join(r['code'] for r in box['flags']),
                                    reasons='; '.join(r['detail'] for r in box['flags']),
                                    url=f"http://localhost:8080/tasks/{meta['task']}/jobs/{meta['job']}?frame={item['index']}&type=shape&serverID={box['id']}"))
    with (out/'review_boxes.csv').open('x',encoding='utf-8-sig',newline='') as handle:
        writer = csv.DictWriter(handle, ['frame','cvat_index','server_id','cls','points','flags','reasons','url'])
        writer.writeheader()
        writer.writerows(flagged)
    print(json.dumps({key: value for key, value in results.items() if key in {'r0','current','cost'}},ensure_ascii=False,indent=2))
    return results


def make_server(report, data, port=8765):
    token = secrets.token_urlsafe(32)
    assets = ROOT/'prep/qc_ui'
    frame_files = {frame: resolve_frame(data, frame) for frame in report['frames']}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, status, data, kind='application/json; charset=utf-8'):
            body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False,allow_nan=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            try:
                host = f'127.0.0.1:{self.server.server_port}'
                if self.headers.get('Host') != host or self.headers.get('Origin', 'http://'+host) != 'http://'+host:
                    return self.send(403, {'error':'Loopback origin only'})
                url = urlsplit(self.path)
                if url.path in {'/','/qc.js','/qc.css'}:
                    name = 'index.html' if url.path == '/' else url.path[1:]
                    kind = {'index.html':'text/html','qc.js':'text/javascript','qc.css':'text/css'}[name]
                    return self.send(200,(assets/name).read_bytes(),kind+'; charset=utf-8')
                supplied = self.headers.get('X-QC-Token') or parse_qs(url.query).get('token',[''])[0]
                if not secrets.compare_digest(supplied, token):
                    return self.send(403,{'error':'Open the private viewer URL from its local terminal'})
                if url.path == '/api/report':
                    return self.send(200,report)
                match = re.fullmatch(r'/api/frame/(s\d{2}f\d{2})/(points|cam\d{2})',url.path)
                if not match or match[1] not in frame_files:
                    return self.send(404,{'error':'Frame/path not allowed'})
                points_path,cameras = frame_files[match[1]]
                if match[2] == 'points':
                    return self.send(200,points_path.read_bytes(),'application/octet-stream')
                if match[2] not in cameras:
                    return self.send(404,{'error':'Camera unavailable'})
                return self.send(200,cameras[match[2]].read_bytes(),'image/jpeg')
            except (OSError,ValueError) as exc:
                self.send(400,{'error':str(exc)})

    server = HTTPServer(('127.0.0.1',port),Handler)  # Sequential requests keep peak memory small.
    server.viewer_url = f'http://127.0.0.1:{server.server_port}/#'+token
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command',required=True)
    export = commands.add_parser('capture',help='Read-only versioned export; does not freeze a T/K snapshot')
    export.add_argument('--part',required=True,choices=('L1','L2','L3','L4'))
    export.add_argument('--user',required=True)
    export.add_argument('--host',default='http://localhost:8080')
    export.add_argument('--out',type=Path,required=True)
    build = commands.add_parser('prepare')
    for name in ('snapshot','r0','receipt','data-vf','out'):
        build.add_argument('--'+name,type=Path,required=True)
    serve = commands.add_parser('serve')
    serve.add_argument('--report',type=Path,required=True)
    serve.add_argument('--data-vf',type=Path,required=True)
    serve.add_argument('--port',type=int,default=8765)
    args = parser.parse_args()
    if args.command == 'capture':
        capture(args.part,args.user,args.host,args.out)
    elif args.command == 'prepare':
        prepare(args.snapshot,args.r0,args.receipt,args.data_vf,args.out)
    else:
        if not args.report.resolve().is_relative_to((ROOT/'local').resolve()):
            parser.error('Viewer report must be under local/')
        with make_server(json.loads(args.report.read_text(encoding='utf-8')),args.data_vf,args.port) as server:
            print(server.viewer_url,flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == '__main__':
    main()
