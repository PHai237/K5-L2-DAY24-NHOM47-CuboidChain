"""Interactive author-machine bootstrap using the official Day 14/24 scripts.

Prompts locally once. Credentials live only in this process and its official child
commands. Verifies local media without saving/uploading images. Never replaces tasks.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import getpass
import io
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import day24_helper as h


def signature(rows):
    # Official export normalizes yaw; ID changes from p<n> to real server ID are expected.
    import math
    return Counter((r["frame"], r["class"], *(round(float(r[k]), 5) for k in ("x", "y", "z", "l", "w", "h")),
                    round(float(r["yaw"]) % math.tau, 5), str(int(r["occluded"]))) for r in rows)


def verify_prediction(source, frames, expected):
    rows = [dict(frame=frame, **{"class": b["label"]}, x=b["x"], y=b["y"], z=b["z"],
                 l=b["length"], w=b["width"], h=b["height"], yaw=b["yaw"], occluded=0)
            for frame, boxes in source.items() for b in boxes]
    if set(source) != set(frames) or signature(rows) != signature(expected):
        raise ValueError("Prediction/conversion khác frame, class hoặc hình học; không nạp CSV cũ")


def verify_media(task):
    from PIL import Image
    result = []
    for i, meta in enumerate(task.get_meta().frames):
        cloud = task.get_frame(i, quality="original").read()
        header = cloud[:1024].decode("ascii", errors="ignore")
        if "POINTS " not in header or "DATA " not in header or len(cloud) < 1024:
            raise ValueError("Point cloud CVAT thiếu/rỗng hoặc không phải PCD")
        _, response = task.api.retrieve_data(task.id, type="context_image", number=i, quality="original")
        with zipfile.ZipFile(io.BytesIO(response.data)) as bundle:
            names = [n for n in bundle.namelist() if not n.endswith("/")]
            if {Path(n).stem for n in names} != {"cam01", "cam03", "cam05", "cam06", "cam07", "cam08", "cam09"} or len(names) != 7:
                raise ValueError(f"{meta.name}: camera không đủ đúng 7 ảnh")
            for name in names:
                with Image.open(io.BytesIO(bundle.read(name))) as image:
                    image.verify()
        result.append(dict(frame=Path(meta.name).stem.removesuffix("_pcd"), pcd_bytes=len(cloud), cameras=7))
    return result


def bootstrap(a):
    assignment = h.part(a.part)
    if assignment["T"] != a.author:
        raise ValueError("Chỉ chạy trên máy tác giả của phần việc")
    frames = assignment["frames"].split()
    h.validated_data(a.data, frames)
    final = h.OUT / "snapshots" / f"r0_{a.part}.csv"
    if final.exists():
        raise ValueError("r0 đã có: giữ nguyên lịch sử, mở task để làm lượt T")
    pre = h.LOCAL / f"pre_{a.part}.csv"
    if not pre.exists():
        h.cmd_convert(NS(part=a.part, input=h.LOCAL / f"pp_{a.part}.json"))
    expected = h.snapshot_rows(pre, frames)
    source = json.loads((h.LOCAL / f"pp_{a.part}.json").read_text(encoding="utf-8"))["frames"]
    verify_prediction(source, frames, expected)
    a.user = getattr(a, "user", None) or input("Tên đăng nhập CVAT local: ").strip()
    password = os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu (chỉ trong RAM, không lưu): ")
    old = os.environ.get("CVAT_PASSWORD")
    os.environ["CVAT_PASSWORD"] = password
    del password
    try:
        name = f"D14-DAY24-NHOM47-{a.part}-A"
        with h.login(a.host, a.user) as client:
            existing = [t for t in client.tasks.list() if t.name == name]
            if len(existing) > 1:
                raise ValueError("Nhiều task cùng tên; dừng để Lead xác định, không xóa")
        if not existing:
            h.cmd_create(a)
        with h.login(a.host, a.user) as client:
            tasks = [t for t in client.tasks.list() if t.name == name]
            if len(tasks) != 1:
                raise ValueError("Không xác định duy nhất task sau tạo")
            task = tasks[0]
            a.task = task.id
            actual, ann = h.verify_task(task, frames)
            media = verify_media(task)
            jobs = [j.id for j in task.get_jobs()]
            if len(jobs) != 1:
                raise ValueError("Sáu frame cần đúng một job")
            if ann.shapes:
                raise ValueError("Task đã có nhãn; kiểm trực tiếp và dùng export r0, không tự nạp lại")
        if not (h.LOCAL / f"task_{a.part}.json").exists():
            h.cmd_bind(a)
        h.registry(a)
        h.cmd_push(a)
        with h.login(a.host, a.user) as client:
            task = client.tasks.retrieve(a.task)
            _, ann = h.verify_task(task, frames)
            labels = {lab.id: lab.name for lab in task.get_labels()}
            imported = [dict(zip(("x", "y", "z", "rx", "ry", "yaw", "l", "w", "h"), shape.points[:9]),
                             frame=actual[shape.frame], **{"class": labels[shape.label_id]}, occluded=int(shape.occluded))
                        for shape in ann.shapes]
            if signature(expected) != signature(imported):
                raise ValueError("Import khác prediction: chưa xuất/chốt r0; kiểm task và receipt")
        # SDK update_annotations already saved to server. No human Save/QC is claimed.
        a.stage = "r0"
        h.cmd_snapshot(a)
        exported = h.snapshot_rows(final, frames)
        if signature(expected) != signature(exported):
            raise ValueError("r0 khác prediction; bảo toàn file và báo Lead")
        record = dict(utc=datetime.now(timezone.utc).isoformat(), part=a.part, author=a.author,
                      host=a.host, task_id=a.task, job_id=jobs[0], task_name=name,
                      job_url=f"{a.host}/tasks/{a.task}/jobs/{jobs[0]}",
                      frame_order=actual, media=media, shape_only=True, labels=sorted(h.CLASSES),
                      prediction_total=len(expected), imported_total=len(imported), exported_total=len(exported),
                      per_frame={f: sum(r["frame"] == f for r in exported) for f in frames},
                      per_class={c: sum(r["class"] == c for r in exported) for c in sorted(h.CLASSES)},
                      reconciliation="geometry/class/frame/occlusion multisets equal to 5 decimals; server assigned new IDs",
                      r0_sha256=h.digest(final), visual_review="PENDING: author and reviewers must inspect in CVAT")
        h.exclusive(h.LOCAL / f"evidence/phase2/cvat_{a.part}.json", json.dumps(record, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps(record, ensure_ascii=False, indent=2))
    finally:
        if old is None:
            os.environ.pop("CVAT_PASSWORD", None)
        else:
            os.environ["CVAT_PASSWORD"] = old


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--part", choices=("L1", "L2", "L3", "L4"), required=True)
    p.add_argument("--author", required=True)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--day14", type=Path, default=ROOT / "local/day14-tools")
    p.add_argument("--python", type=Path, default=Path(sys.executable))
    p.add_argument("--host", default="http://localhost:8080")
    a = p.parse_args()
    try:
        bootstrap(a)
    except Exception as exc:
        # SDK exception bodies can contain sensitive HTTP data; never dump them.
        if isinstance(exc, (ValueError, FileExistsError)):
            p.exit(2, f"STOP: {exc}\n")
        p.exit(2, f"STOP: {type(exc).__name__}; HTTP {getattr(exc, 'status', None)}. Không ghi credential vào log.\n")


if __name__ == "__main__":
    main()
