"""Separate two-frame T1 trial. Explicit frame confirmation required before CPU/task work."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import getpass
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import day24_helper as h
from prep.visual_qc import digest, resolve_frame, write_json


def validate_frames(frames, main):
    if len(frames)!=2 or len(set(frames))!=2 or any(re.fullmatch(r's\d{2}f\d{2}',f) is None for f in frames):
        raise ValueError('T1 trial needs exactly two distinct VF frames')
    if set(frames)&set(main):
        raise ValueError('Trial frames must be outside all 24 official group frames')


def protected_hashes():
    paths=['ket-qua/frames.txt','ket-qua/allocation_manifest.json','ket-qua/schedule.csv',
           'ket-qua/schedule_r2.csv','ket-qua/snapshots/r0_L1.csv','local/task_L1.json']
    return {name:digest(ROOT/name) for name in paths}


def plan(data,frames,out):
    if not out.resolve().is_relative_to((ROOT/'local').resolve()):
        raise ValueError('Trial data stays under local/')
    validate_frames(frames,(ROOT/'ket-qua/frames.txt').read_text().split())
    h.validated_data(data,frames)
    media={}
    sections=[]
    for frame in frames:
        cloud,cameras=resolve_frame(data,frame)
        if set(cameras)!={'cam01','cam03','cam05','cam06','cam07','cam08','cam09'}:
            raise ValueError('Trial requires all seven official cameras')
        media[frame]=dict(bin=str(cloud.resolve()),timestamp=cloud.stem,cameras={cam:str(path.resolve()) for cam,path in cameras.items()})
        choices=''.join(f'<option value="{html.escape(path.resolve().as_uri(),quote=True)}">{cam}</option>' for cam,path in cameras.items())
        sections.append(f'<section><h2>{frame}</h2><select>{choices}</select><button>Hiện camera</button><button class="hide">Ẩn</button><p>Timestamp {cloud.stem}. Chưa chạy pre-label thử.</p><img hidden alt="Camera local; chọn Hiện camera"></section>')
    out.mkdir(parents=True,exist_ok=False)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')
    doc=dict(status='WAITING_FOR_FRAME_CONFIRMATION',frames=frames,data=str(data.resolve()),media=media,
             protected_sha256=protected_hashes(),student='NHOM47-T1-TRIAL-'+stamp[:8],
             task_link=None,utc=datetime.now(timezone.utc).isoformat())
    write_json(out/'plan.json',doc)
    h.exclusive(out/'frames_proposed.txt','\n'.join(frames)+'\n')
    body='''<!doctype html><html lang="vi"><meta charset="utf-8"><title>Hai frame đề xuất T1</title><style>body{font:16px system-ui;background:#152131;color:#eee;margin:24px}section{margin:24px 0}img{display:block;max-width:100%;max-height:75vh}img[hidden]{display:none}button,select{font:inherit;padding:8px}</style><h1>Hai frame đề xuất — chờ Hải xác nhận</h1><p>Ảnh gốc chỉ mở tại máy. Xem nội dung cảnh rồi xác nhận frame trước khi chạy PointPillars hoặc tạo task. Không phải kết quả gán thử, không đánh dấu T1.</p>'''+''.join(sections)+'''<script>for(const s of document.querySelectorAll('section')){const img=s.querySelector('img'),select=s.querySelector('select');s.querySelector('button').onclick=()=>{img.src=select.value;img.hidden=false;};s.querySelector('.hide').onclick=()=>{img.removeAttribute('src');img.hidden=true;};select.onchange=()=>{img.removeAttribute('src');img.hidden=true;};}</script></html>'''
    h.exclusive(out/'camera_preview.html',body)
    print('Proposed only:',frames,'Preview:',out/'camera_preview.html')
    return doc


def run(folder,confirmed,user,host):
    if not folder.resolve().is_relative_to((ROOT/'local').resolve()):
        raise ValueError('Trial folder must be under local/')
    doc=json.loads((folder/'plan.json').read_text(encoding='utf-8'))
    if confirmed!=doc['frames']:
        raise ValueError('Explicit confirmation must match the two proposed frames and order')
    validate_frames(confirmed,(ROOT/'ket-qua/frames.txt').read_text().split())
    if protected_hashes()!=doc['protected_sha256']:
        raise ValueError('Main allocation/r0/binding changed; stop')
    if (folder/'task_receipt.json').exists():
        print('Trial already prepared:',json.loads((folder/'task_receipt.json').read_text())['job_urls'])
        return
    data=Path(doc['data'])
    h.validated_data(data,confirmed)
    frame_file=folder/'frames_proposed.txt'
    if frame_file.read_text(encoding='utf-8-sig').split()!=confirmed:
        raise ValueError('Frame file changed')
    previous=os.environ.get('CVAT_PASSWORD')
    os.environ['CVAT_PASSWORD']=previous or getpass.getpass('CVAT password (local only): ')
    name='D14-'+doc['student']+'-A'
    prediction=folder/'prediction.json'
    day14=ROOT/'local/day14-tools'
    try:
        with h.login(host,user) as client:
            before_main=client.tasks.retrieve(88).get_annotations().to_dict()
            write_json(folder/('main_readonly_before_'+datetime.now(timezone.utc).strftime('%H%M%S%f')+'.json'),before_main)
            existing=[task for task in client.tasks.list() if task.name==name]
            if len(existing)>1 or any(task.id==88 for task in existing):
                raise ValueError('Ambiguous or protected task; no writes')
            if existing and not prediction.exists():
                raise ValueError('Trial task exists without local prediction; preserve it and inspect manually')
        if not prediction.exists():
            from prep.run_cpu import monitor
            command=[sys.executable,'-X','utf8','scripts/pp_prelabel.py','--data',str(data),
                     '--frames',str(frame_file.resolve()),'--out',str(prediction.resolve())]
            code=monitor(command,day14,folder/('cpu_'+datetime.now(timezone.utc).strftime('%H%M%S%f')))
            if code:
                raise ValueError('CPU inference failed/stopped; no task creation')
        pred=json.loads(prediction.read_text(encoding='utf-8'))
        if set(pred['frames'])!=set(confirmed):
            raise ValueError('Prediction does not match approved frames')
        command=[sys.executable,'-X','utf8','scripts/vf_cvat.py','prelabel','--student',doc['student'],
                 '--task','A','--data',str(data),'--frames',str(frame_file.resolve()),
                 '--boxes',str(prediction.resolve()),'--host',host,'--user',user]
        subprocess.run(command,cwd=day14,check=True)
        from prep.cvat_bootstrap import verify_media, signature
        with h.login(host,user) as client:
            tasks=[task for task in client.tasks.list() if task.name==name]
            if len(tasks)!=1 or tasks[0].id==88:
                raise ValueError('New trial task identity mismatch')
            task=tasks[0]
            frames=[Path(frame.name).stem.removesuffix('_pcd') for frame in task.get_meta().frames]
            if task.dimension!='3d' or task.size!=2 or len(set(frames))!=2 or set(frames)!=set(confirmed):
                raise ValueError('Trial task must be 3D and exactly two approved frames')
            labels={label.id:label.name for label in task.get_labels()}
            if set(labels.values())!=h.CLASSES:
                raise ValueError('Trial task needs five official classes')
            ann=task.get_annotations()
            if ann.tags or ann.tracks or any(s.type.value!='cuboid' or len(s.points)!=16 for s in ann.shapes):
                raise ValueError('Trial annotations must be cuboid Shapes')
            expected=[dict(frame=f,**{'class':b['label']},x=b['x'],y=b['y'],z=b['z'],l=b['length'],w=b['width'],h=b['height'],yaw=b['yaw'],occluded=0) for f,items in pred['frames'].items() for b in items]
            actual=[dict(frame=frames[s.frame],**{'class':labels[s.label_id]},x=s.points[0],y=s.points[1],z=s.points[2],l=s.points[6],w=s.points[7],h=s.points[8],yaw=s.points[5],occluded=int(s.occluded)) for s in ann.shapes]
            if signature(expected)!=signature(actual):
                raise ValueError('Trial import geometry/class/count differs from prediction')
            media=verify_media(task)
            if client.tasks.retrieve(88).get_annotations().to_dict()!=before_main:
                raise ValueError('Task 88 changed concurrently; do not attribute this to trial tooling')
            task_id=task.id
            jobs=[job.id for job in task.get_jobs()]
        snapshot=folder/'trial_prelabel_initial.csv'
        if snapshot.exists():
            raise ValueError('Initial trial snapshot already exists; preserve history')
        subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/export_snapshot.py'),
                        '--host',host,'--user',user,'--task',str(task_id),'--out',str(snapshot)],cwd=ROOT,check=True)
        if protected_hashes()!=doc['protected_sha256']:
            raise ValueError('Protected main files changed; preserve trial and inspect')
        receipt=dict(task_id=task_id,job_ids=jobs,job_urls=[f'{host}/tasks/{task_id}/jobs/{job}' for job in jobs],
                     frames_api_order=frames,prediction_count=len(expected),imported_count=len(actual),
                     per_frame={f:dict(Counter(b['label'] for b in pred['frames'][f])) for f in confirmed},
                     media=media,main_task_unchanged=True,protected_files_unchanged=True,
                     snapshot_sha256=digest(snapshot),human_trial='PENDING',guideline_agreement='PENDING',
                     utc=datetime.now(timezone.utc).isoformat())
        write_json(folder/'task_receipt.json',receipt)
        print(json.dumps(receipt,ensure_ascii=False,indent=2),flush=True)
    finally:
        if previous is None:os.environ.pop('CVAT_PASSWORD',None)
        else:os.environ['CVAT_PASSWORD']=previous


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    proposal=sub.add_parser('plan')
    proposal.add_argument('--data',type=Path,required=True)
    proposal.add_argument('--frames',nargs=2,required=True)
    proposal.add_argument('--out',type=Path,required=True)
    execute=sub.add_parser('run')
    execute.add_argument('--folder',type=Path,required=True)
    execute.add_argument('--confirm-frames',nargs=2,required=True)
    execute.add_argument('--user',required=True)
    execute.add_argument('--host',default='http://localhost:8080')
    args=parser.parse_args()
    if args.command=='plan':plan(args.data,args.frames,args.out)
    else:run(args.folder,args.confirm_frames,args.user,args.host)


if __name__=='__main__':main()
