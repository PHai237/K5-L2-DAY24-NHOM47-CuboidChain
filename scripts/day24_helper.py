"""Day 24 local orchestration. Official scripts remain authoritative.

No model download, task replacement, annotation review or publication.
Run with the Day 24 venv and PYTHONUTF8=1 (see docs/PHASE0_WORKFLOW.md).
"""
import argparse
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import getpass
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from labkit.__main__ import load_schedule
from scripts.prelabel import CLASSES, FIELDS

OUT = ROOT / "ket-qua"
LOCAL = ROOT / "local"
STAGES = ("r0", "r1_T", "r1_K1", "r1_K2", "r2_T", "r2_K1", "r2_K2")


MEMBERS = ["HAI", "DUONG", "HUNG", "HA"]


def run(script, *args, cwd=ROOT, python=sys.executable, environment=None):
    subprocess.run([str(python), "-X", "utf8", str(script), *map(str, args)], cwd=cwd,
                   env=dict(os.environ, PYTHONUTF8="1", **(environment or {})), check=True)


def exclusive(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        with path.open("xb") as handle:
            handle.write(content)
        return
    with path.open("x", encoding="utf-8", newline="") as handle:
        handle.write(content)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path, fields=None):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        header = reader.fieldnames
        if not header or len(set(header)) != len(header) or (fields and header != fields):
            raise ValueError(f"{path}: sai schema hoặc trùng cột")
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f"{path}: số cột không khớp")
        return header, rows


def session():
    receipt = json.loads((LOCAL / "session_manifest.json").read_text(encoding="utf-8"))
    for name, sha in receipt["schedule_sha256"].items():
        if digest(OUT / name) != sha:
            raise ValueError(f"{name} đã đổi so với phiên đã chốt")
    return receipt


def part(name, round_number=1):
    session()
    return load_schedule(OUT / ("schedule.csv" if round_number == 1 else "schedule_r2.csv"))[name]


def local_host(host):
    url = urlsplit(host)
    if (url.scheme not in {"http", "https"} or url.hostname not in {"localhost", "127.0.0.1", "::1"}
            or url.username or url.password or url.path not in {"", "/"} or url.query or url.fragment):
        raise ValueError("Chỉ dùng CVAT local trên máy tác giả; host không chứa tài khoản")
    return host.rstrip("/")


def login(host, user):
    from cvat_sdk import make_client
    # Same branch and supported server required before any task operation.
    from check_setup import cvat_branch
    from importlib.metadata import version
    from urllib.request import urlopen
    with urlopen(local_host(host) + "/api/server/about", timeout=5) as response:
        server = json.load(response)["version"]
    branch = cvat_branch(server)
    if not (2, 83) <= branch < (3, 0) or branch != cvat_branch(version("cvat-sdk")):
        raise ValueError(f"CVAT {server}: server/SDK không tương thích với Day 24")
    return make_client(host, credentials=(user, os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu CVAT: ")))


def verify_task(task, frames):
    actual = [Path(frame.name).stem.removesuffix("_pcd") for frame in task.get_meta().frames]
    labels = task.get_labels()
    if task.dimension != "3d" or task.size != 6 or len(actual) != 6 or set(actual) != set(frames):
        raise ValueError("Task phải là 3D, đúng 6 frame duy nhất của phần việc")
    if len(set(actual)) != 6 or {label.name for label in labels} != CLASSES:
        raise ValueError("Task sai frame hoặc bộ 5 lớp VF")
    if any(label.type != "cuboid" for label in labels):
        raise ValueError("Nhãn task phải có type cuboid")
    ann = task.get_annotations()
    if ann.tracks or ann.tags:
        raise ValueError("Chỉ dùng Shape; task có Track/Tag")
    label_ids = {label.id for label in labels}
    for shape in ann.shapes:
        values = list(shape.points)
        if (shape.type.value != "cuboid" or len(values) != 16 or shape.label_id not in label_ids
                or not 0 <= shape.frame < 6 or not all(math.isfinite(v) for v in values)
                or abs(values[3]) > 1e-6 or abs(values[4]) > 1e-6 or min(values[6:9]) <= 0):
            raise ValueError("Task có cuboid không hợp lệ")
    return actual, ann


def snapshot_rows(path, frames):
    _, rows = table(path, FIELDS)
    seen = set()
    for row in rows:
        key = row["frame"], row["id"]
        nums = [float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")]
        if (key in seen or not key[1].strip() or key[0] not in frames or row["class"] not in CLASSES
                or not all(math.isfinite(v) for v in nums) or min(nums[3:6]) <= 0
                or row["occluded"] not in {"0", "1"}):
            raise ValueError(f"{path}: cuboid sai frame, ID, lớp hoặc hình học")
        seen.add(key)
    return rows


def registry(a):
    assignment = part(a.part)
    if a.author != assignment["T"]:
        raise ValueError("--author phải là tác giả; K1/K2 sang máy tác giả")
    record = json.loads((LOCAL / f"task_{a.part}.json").read_text(encoding="utf-8"))
    if (record["author"] != a.author or record["host"] != local_host(a.host)
            or record["frames"] != assignment["frames"].split()
            or record["session_sha256"] != digest(LOCAL / "session_manifest.json")):
        raise ValueError("Task binding không khớp phiên/host/tác giả")
    return assignment, record


def cmd_session(a):
    if a.members != MEMBERS:
        raise ValueError("Nhóm được Lead xác nhận theo thứ tự HAI DUONG HUNG HA")
    if not a.seed.strip() or a.seed.strip().upper() == "PENDING":
        raise ValueError("Cần SEED đã xác nhận, kèm nguồn Coach hoặc nhóm")
    targets = [OUT / "schedule.csv", OUT / "schedule_r2.csv", LOCAL / "session_manifest.json"]
    if any(p.exists() for p in targets) or any((OUT / "snapshots").glob("*.csv")):
        raise ValueError("Phiên/lịch/snapshot đã tồn tại; không tự thay phiên")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        schedules = {}
        for round_number, filename in ((1, "schedule.csv"), (2, "schedule_r2.csv")):
            run(ROOT / "scripts/session.py", a.frames.resolve(), *a.members, "--round", round_number,
                "--out", tmp / filename)
            load_schedule(tmp / filename)
            schedules[filename] = (tmp / filename).read_text(encoding="utf-8")
        for filename, payload in schedules.items():
            exclusive(OUT / filename, payload)
    frames = a.frames.read_text(encoding="utf-8-sig").split()
    manifest = dict(team="NHOM47", level="L2", members=a.members, seed=a.seed,
                    coach_assignment_confirmed=not getattr(a, "group_allocated", False),
                    allocation_source="group" if getattr(a, "group_allocated", False) else "coach",
                    frames_sha256=hashlib.sha256(("\n".join(frames) + "\n").encode()).hexdigest(),
                    schedule_sha256={p.name: digest(p) for p in targets[:2]})
    exclusive(LOCAL / "session_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    print("Chép SEED và SHA256 vào ket-qua/session.md; bind task trên máy tác giả.")


def cmd_setup(a):
    extra = ["--data-vf", a.data.resolve()] if a.data else []
    if a.user:
        extra.extend(("--cvat-url", local_host(a.host), "--cvat-user", a.user))
    run(ROOT / "check_setup.py", *extra)


def cmd_frames(a):
    row = part(a.part)
    exclusive(LOCAL / f"frames_{a.part}.txt", "\n".join(row["frames"].split()) + "\n")


def cmd_create(a):
    row = part(a.part)
    if a.author != row["T"]:
        raise ValueError("Chạy trên máy tác giả; --author phải khớp lịch")
    local_host(a.host)
    frames = LOCAL / f"frames_{a.part}.txt"
    if frames.read_text(encoding="utf-8-sig").split() != row["frames"].split():
        raise ValueError("File 6 frame không khớp lịch")
    validated_data(a.data, row["frames"].split())
    run(ROOT / "check_setup.py", "--data-vf", a.data.resolve(), "--cvat-url", a.host, "--cvat-user", a.user,
        python=a.python.resolve())
    run(a.day14.resolve() / "scripts/vf_cvat.py", "prelabel", "--student", f"DAY24-NHOM47-{a.part}",
        "--task", "A", "--data", a.data.resolve(), "--frames", frames, "--host", a.host,
        "--user", a.user, python=a.python.resolve(), cwd=a.day14.resolve())
    print("Đọc ID thật từ URL vừa in, mở camera rồi dùng bind. Không dùng --replace.")


def cmd_bind(a):
    row = part(a.part)
    if a.author != row["T"] or a.task <= 0:
        raise ValueError("Tác giả hoặc task ID không hợp lệ")
    for path in LOCAL.glob("task_L*.json"):
        old = json.loads(path.read_text(encoding="utf-8"))
        if old["host"] == local_host(a.host) and old["task"] == a.task:
            raise ValueError("Task ID đã gắn với một phần việc")
    with login(a.host, a.user) as client:
        task = client.tasks.retrieve(a.task)
        actual, _ = verify_task(task, row["frames"].split())
        record = dict(task=a.task, host=local_host(a.host), author=a.author,
                      frames=row["frames"].split(), api_frame_order=actual,
                      session_sha256=digest(LOCAL / "session_manifest.json"))
    exclusive(LOCAL / f"task_{a.part}.json", json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    print("Đã xác minh metadata; camera và hình học vẫn phải kiểm trực tiếp trên CVAT.")


def cmd_convert(a):
    frames = part(a.part)["frames"].split()
    doc = json.loads(a.input.read_text(encoding="utf-8-sig"))
    if set(doc["frames"]) != set(frames):
        raise ValueError("JSON dự đoán phải có đúng cả 6 frame, gồm frame không có hộp")
    if any(b["label"] not in CLASSES for bs in doc["frames"].values() for b in bs):
        raise ValueError("JSON chứa lớp ngoài 5 lớp VF")
    out = LOCAL / f"pre_{a.part}.csv"
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "pre.csv"
        run(ROOT / "scripts/prelabel.py", "to-csv", a.input.resolve(), "--out", tmp)
        snapshot_rows(tmp, frames)
        exclusive(out, tmp.read_text(encoding="utf-8"))


def cmd_push(a):
    row, binding = registry(a)
    source = LOCAL / f"pre_{a.part}.csv"
    snapshot_rows(source, row["frames"].split())
    if (OUT / "snapshots" / f"r0_{a.part}.csv").exists():
        raise ValueError("Đã có r0; không nạp lại pre-label")
    with login(a.host, a.user) as client:
        _, ann = verify_task(client.tasks.retrieve(binding["task"]), row["frames"].split())
        if ann.shapes:
            raise ValueError("Chỉ nạp pre-label vào task trống")
    run(ROOT / "scripts/prelabel.py", "push", source, "--host", a.host,
        "--user", a.user, "--task", binding["task"])


def cmd_snapshot(a):
    row, binding = registry(a)
    name = f"r0_{a.part}.csv" if a.stage == "r0" else f"{a.stage.split('_')[0]}_{a.part}_{a.stage.split('_')[1]}.csv"
    dest = OUT / "snapshots" / name
    if dest.exists():
        raise FileExistsError(f"Snapshot lịch sử đã có: {dest}")
    gate = None
    if a.stage.startswith("r2_"):
        gate = json.loads((LOCAL / "gates" / f"accepted_{name}.json").read_text(encoding="utf-8"))
        if gate["task"] != binding["task"] or digest(Path(gate["checks"])) != gate["checks_sha256"]:
            raise ValueError("Task hoặc luật đã đổi sau QC gate; chạy gate lại")
    index = STAGES.index(a.stage)
    if index:
        prev = STAGES[index - 1]
        prior = f"r0_{a.part}.csv" if prev == "r0" else f"{prev.split('_')[0]}_{a.part}_{prev.split('_')[1]}.csv"
        if not (dest.parent / prior).exists():
            raise ValueError(f"Thiếu snapshot trước {prior}; không tái dựng lịch sử")
    with login(a.host, a.user) as client:
        actual, _ = verify_task(client.tasks.retrieve(binding["task"]), row["frames"].split())
        if actual != binding["api_frame_order"]:
            raise ValueError("Thứ tự frame task đã đổi")
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td) / name
        run(ROOT / "scripts/export_snapshot.py", "--host", a.host, "--user", a.user,
            "--task", binding["task"], "--out", temp)
        rows = snapshot_rows(temp, row["frames"].split())
        if gate is not None and digest(temp) != gate["snapshot_sha256"]:
            raise ValueError("Nhãn đã đổi sau QC gate; chạy gate lại trước khi chốt snapshot")
        exclusive(dest, temp.read_bytes())
    record = dict(snapshot=name, task=binding["task"], sha256=digest(dest), cuboids=len(rows),
                  metadata_frames=actual, utc=datetime.now(timezone.utc).isoformat(),
                  save_confirmed_by_operator=True)
    exclusive(LOCAL / "receipts" / (name + ".json"), json.dumps(record, ensure_ascii=False, indent=2) + "\n")


def free_memory():
    if os.name != "nt":
        return os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    import ctypes
    class Memory(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong) for name in ("total", "available", "total_page", "available_page", "total_virtual", "available_virtual", "extended")]
    status = Memory()
    status.length = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise OSError("Không đọc được RAM Windows")
    return status.available


def validated_data(data, frames):
    data = data.resolve()
    receipt = json.loads((LOCAL / "data_vf_receipt.json").read_text(encoding="utf-8"))
    if not receipt["structure_valid"] or Path(receipt["data"]).resolve() != data:
        raise ValueError("Data-VF chưa được data-check xác minh đúng đường dẫn")
    for frame in frames:
        sequence, index = frame[1:3], int(frame[4:])
        folder = data / f"sequence_{sequence}"
        bins = sorted((folder / "lidar").glob("*.bin"))
        if len(bins) != 60 or index >= len(bins):
            raise ValueError(f"{frame}: không có trong Data-VF đã kiểm")
        paths = [bins[index], folder / "calib.json"] + [
            folder / "cameras" / cam / (bins[index].stem + ".jpg")
            for cam in ("cam01", "cam03", "cam05", "cam06", "cam07", "cam08", "cam09")]
        for path in paths:
            key = path.relative_to(data).as_posix()
            with path.open("rb") as handle:
                sha = hashlib.file_digest(handle, "sha256").hexdigest()
            if receipt["files_sha256"].get(key) != sha:
                raise ValueError(f"{frame}: dữ liệu đã đổi sau data-check")


@contextmanager
def heavy_lock():
    path = LOCAL / "pointpillars.lock"
    exclusive(path, f"PID={os.getpid()}\n")
    try:
        yield
    finally:
        path.unlink()


def cmd_data_check(a):
    run(ROOT / "prep/data_vf.py", a.data.resolve(), "--receipt", LOCAL / "data_vf_receipt.json")


def cmd_prelabel(a):
    row, binding = registry(a)
    validated_data(a.data, row["frames"].split())
    with login(a.host, a.user) as client:
        _, ann = verify_task(client.tasks.retrieve(binding["task"]), row["frames"].split())
        if ann.shapes:
            raise ValueError("Task đã có pre-label: kiểm task rồi export r0; không chạy inference lại")
    day14 = a.day14.resolve()
    if not (day14 / "third_party/PointPillars/pretrained/epoch_160.pth").is_file():
        raise ValueError("Thiếu weights chính thức; chạy setup_pp.py trước, helper không tự tải")
    out = LOCAL / f"pp_{a.part}.json"
    if out.exists():
        raise FileExistsError(f"Đã có prediction {out}; không chạy lại/ghi đè")
    frame_file = LOCAL / f"frames_{a.part}.txt"
    if frame_file.read_text(encoding="utf-8-sig").split() != row["frames"].split():
        raise ValueError("File sáu frame không khớp lịch")
    if not math.isfinite(a.min_free_gib) or a.min_free_gib < 1 or free_memory() < a.min_free_gib * 1024**3:
        raise ValueError("RAM trống dưới ngưỡng (mặc định 2 GiB, tối thiểu 1 GiB); chưa chạy inference, không tự tắt ứng dụng")
    args = ["--data", a.data.resolve(), "--frames", frame_file, "--out", out]
    if a.config:
        args.extend(("--config", a.config.resolve()))
    with heavy_lock():
        run(day14 / "scripts/pp_prelabel.py", *args, cwd=day14, environment={
            "OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2", "CUDA_VISIBLE_DEVICES": ""})
    print("Đã chạy tuần tự sáu frame bằng detector CPU mặc định chính thức; chưa thay người kiểm.")


def cmd_gate(a):
    row, binding = registry(a)
    assignment = part(a.part, 2)
    stage = a.stage.split("_")[1]
    if a.operator != assignment[stage]:
        raise ValueError("--operator phải khớp T/K1/K2 của lịch vòng 2")
    validated_data(a.data, row["frames"].split())
    from scripts.script_eval import load_checks
    checks = load_checks(a.checks.resolve())
    if sum(name.startswith("rule_") and callable(fn) for name, fn in vars(checks).items()) < 6:
        raise ValueError("QC gate cần checks.py đã chọn, ít nhất 6 rule_*; không tự chọn code nghiên cứu")
    name = f"r2_{a.part}_{stage}.csv"
    directory = LOCAL / "gates" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f") + "_" + name[:-4])
    directory.mkdir(parents=True)
    candidate, flags = directory / name, directory / "flags.csv"
    with login(a.host, a.user) as client:
        verify_task(client.tasks.retrieve(binding["task"]), row["frames"].split())
    run(ROOT / "scripts/export_snapshot.py", "--host", a.host, "--user", a.user, "--task", binding["task"], "--out", candidate)
    snapshot_rows(candidate, row["frames"].split())
    run(a.checks.resolve(), candidate, "--data-vf", a.data.resolve(), "--out", flags)
    fields = ["frame", "box_id", "ma_loi", "luat"]
    _, raised = table(flags, fields)
    keys = {tuple(r[f] for f in fields) for r in raised}
    if keys:
        if not a.decisions:
            raise ValueError(f"Còn {len(keys)} cờ: xem {flags}; sửa trên CVAT và chạy gate lại, hoặc ghi lý do giữ từng cờ trong --decisions")
        _, decisions = table(a.decisions, fields + ["action", "reason", "reviewer"])
        if (len(decisions) != len(keys) or {tuple(r[f] for f in fields) for r in decisions} != keys
                or any(r["action"] != "keep" or not r["reason"].strip() or r["reviewer"] != a.operator for r in decisions)):
            raise ValueError("Decisions phải khớp mọi cờ hiện tại, action=keep, có reason và đúng reviewer; đã sửa thì chạy gate lại")
        exclusive(directory / "decisions.csv", a.decisions.read_text(encoding="utf-8-sig"))
    receipt = dict(task=binding["task"], snapshot_sha256=digest(candidate), checks=str(a.checks.resolve()),
                   checks_sha256=digest(a.checks), operator=a.operator, flags=len(keys),
                   kept_with_reason=len(keys), history=str(directory), visual_qc="operator responsibility")
    exclusive(directory / "receipt.json", json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    # Current acceptance pointer may advance; immutable history above is always retained.
    (LOCAL / "gates" / f"accepted_{name}.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print("QC gate có đủ xử lý cờ. Kiểm bằng mắt vẫn do thành viên thực hiện; có thể chốt snapshot nếu nhãn không đổi.")


def cmd_merge(a):
    schedule = load_schedule(OUT / ("schedule.csv" if a.round == 1 else "schedule_r2.csv"))
    session()
    header, _ = table(ROOT / f"templates/audit_log_r{a.round}.csv")
    merged, seen = [], set()
    for source in a.inputs:
        _, rows = table(source, header)
        for row in rows:
            assignment = schedule[row["lat"]]
            stage = {"2": "T", "3": "K1"}.get(row["luot"])
            reviewer = assignment["K1" if row["luot"] == "2" else "K2"]
            if (row["round"] != str(a.round) or row["frame"] not in assignment["frames"].split()
                    or stage is None or row["tac_gia"] != assignment["T"] or row["nguoi_kiem"] != reviewer
                    or row["class"] not in CLASSES or row["ma_loi"] not in {f"E{i}" for i in range(1, 9)}
                    or row["muc"] not in {"nang", "chinh", "nhe"} or row["da_sua"] not in {"co", "khong"}
                    or row["nguon_loi"] not in {"T", "K1", "PL"} or not row["ghi_chu"].strip()
                    or (a.round == 2 and row["co_bi_script_co"] not in {"co", "khong"})):
                raise ValueError(f"{source}: audit sai vai, phạm vi, enum hoặc thiếu bằng chứng")
            snap = OUT / "snapshots" / f"r{a.round}_{row['lat']}_{stage}.csv"
            ids = {(r["frame"], r["id"]) for r in snapshot_rows(snap, assignment["frames"].split())}
            if row["ma_loi"] != "E5" and (row["frame"], row["box_id"]) not in ids:
                raise ValueError(f"{source}: ID không nằm trong snapshot trước lượt kiểm")
            key = tuple(row[k] for k in header)
            if key in seen:
                raise ValueError("Dòng audit bị lặp giữa các nguồn; kiểm thủ công, không tự gộp")
            seen.add(key)
            merged.append(row)
    payload = io.StringIO(newline="")
    writer = csv.DictWriter(payload, header, lineterminator="\n")
    writer.writeheader()
    writer.writerows(merged)
    exclusive(a.out, payload.getvalue())
    print(f"{len(merged)} dòng. Đọc lại rồi chép vào audit chính thức; không coi đây là QC bằng mắt.")


def cmd_eval(a):
    session()
    out = a.out.resolve()
    flags = out.with_name(out.stem + "_flags.csv")
    if out.exists() or flags.exists():
        raise FileExistsError("Không ghi đè số đo/cờ; dùng tên lần đo mới")
    out.parent.mkdir(parents=True, exist_ok=True)
    run(ROOT / "scripts/script_eval.py", a.checks.resolve(), OUT / f"audit_log_r{a.round}.csv",
        "--snapshots", OUT / "snapshots", "--schedule", OUT / ("schedule.csv" if a.round == 1 else "schedule_r2.csv"),
        "--data-vf", a.data.resolve(), "--round", a.round, "--out", out, "--flags-out", flags)
    report = json.loads(out.read_text(encoding="utf-8"))
    print(f"recall: {report['khop']}/{report['audit_so_duoc']} = {report['recall']}")
    print(f"precision_toi_thieu: {report['khop']}/{report['co']} = {report['precision_toi_thieu']}")
    print(f"audit_ngoai_mau: {report['audit_ngoai_mau']}; không đổi null thành 0")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="cmd", required=True)
    a = subs.add_parser("setup")
    a.add_argument("--data", type=Path)
    a.add_argument("--user")
    a.add_argument("--host", default="http://localhost:8080")
    a.set_defaults(fn=cmd_setup)
    a = subs.add_parser("session")
    a.add_argument("--frames", required=True, type=Path)
    a.add_argument("--seed", required=True)
    a.add_argument("--members", nargs=4, required=True)
    source = a.add_mutually_exclusive_group(required=True)
    source.add_argument("--coach-assigned", action="store_true")
    source.add_argument("--group-allocated", action="store_true", help="Lead cho phép nhóm tự phân bổ; SEED không phải Coach cấp")
    a.set_defaults(fn=cmd_session)
    a = subs.add_parser("data-check")
    a.add_argument("--data", type=Path, required=True)
    a.set_defaults(fn=cmd_data_check)
    for command, fn in (("frames", cmd_frames), ("task-create", cmd_create), ("bind", cmd_bind),
                        ("convert", cmd_convert), ("push", cmd_push), ("snapshot", cmd_snapshot),
                        ("prelabel", cmd_prelabel), ("gate", cmd_gate)):
        a = subs.add_parser(command)
        a.add_argument("--part", choices=("L1", "L2", "L3", "L4"), required=True)
        a.set_defaults(fn=fn)
        if command in {"task-create", "bind", "push", "snapshot", "prelabel", "gate"}:
            a.add_argument("--author", required=True)
            a.add_argument("--host", default="http://localhost:8080")
            a.add_argument("--user", required=True)
        if command in {"task-create", "prelabel"}:
            a.add_argument("--day14", type=Path, required=True)
        if command == "task-create":
            a.add_argument("--python", type=Path, required=True, help="Python Day 14, SDK cùng nhánh")
        if command in {"task-create", "prelabel", "gate"}:
            a.add_argument("--data", type=Path, required=True)
        if command == "prelabel":
            a.add_argument("--data-approved", required=True, action="store_true", help="Coach/Lead xác nhận đúng gói dùng cho đề")
            a.add_argument("--config", type=Path)
            a.add_argument("--min-free-gib", type=float, default=2.0)
        if command == "gate":
            a.add_argument("--stage", choices=("r2_T", "r2_K1", "r2_K2"), required=True)
            a.add_argument("--operator", required=True)
            a.add_argument("--checks", type=Path, required=True)
            a.add_argument("--rules-approved", required=True, action="store_true")
            a.add_argument("--saved", required=True, action="store_true")
            a.add_argument("--decisions", type=Path)
        if command == "bind":
            a.add_argument("--task", type=int, required=True)
        if command == "convert":
            a.add_argument("--input", type=Path, required=True)
        if command == "snapshot":
            a.add_argument("--stage", choices=STAGES, required=True)
            a.add_argument("--saved", required=True, action="store_true", help="Người thao tác đã Save trên CVAT")
    a = subs.add_parser("merge-audit")
    a.add_argument("--round", type=int, choices=(1, 2), required=True)
    a.add_argument("--inputs", type=Path, nargs="+", required=True)
    a.add_argument("--out", type=Path, required=True)
    a.set_defaults(fn=cmd_merge)
    a = subs.add_parser("eval")
    a.add_argument("--round", type=int, choices=(1, 2), required=True)
    a.add_argument("--data", type=Path, required=True)
    a.add_argument("--checks", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    a.set_defaults(fn=cmd_eval)
    a = subs.add_parser("checkpoint")
    a.add_argument("name", choices=("round-1", "qc", "submit"))
    a.set_defaults(fn=lambda a: run(ROOT / "labkit/__main__.py", "--checkpoint", a.name))
    args = p.parse_args()
    try:
        args.fn(args)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        p.exit(2, f"STOP: {exc}\n")


if __name__ == "__main__":
    main()
