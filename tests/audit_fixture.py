"""SYNTHETIC ONLY. Fixtures live in TemporaryDirectory, never in ket-qua of the repo."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def create_fixture(root):
    root = Path(root)
    (root / "ket-qua/snapshots").mkdir(parents=True)
    (root / "templates").mkdir()
    for n in (1, 2):
        shutil.copyfile(ROOT / f"templates/audit_log_r{n}.csv", root / f"templates/audit_log_r{n}.csv")
    frames = root / "SYNTHETIC_frames.txt"
    frames.write_text("".join(f"s01f{i:02d}\n" for i in range(24)), encoding="utf-8")
    hashes = {}
    for n, name in ((1, "schedule.csv"), (2, "schedule_r2.csv")):
        path = root / "ket-qua" / name
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/session.py"), str(frames),
                        "HAI", "DUONG", "HUNG", "HA", "--round", str(n), "--out", str(path)],
                       check=True, capture_output=True)
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        for i in range(4):
            for stage in ("T", "K1"):
                snapshot = root / f"ket-qua/snapshots/r{n}_L{i+1}_{stage}.csv"
                snapshot.write_text("frame,id,class,x,y,z,l,w,h,yaw,occluded\n"
                                    f"s01f{i*6:02d},{100+i},Car,10,0,0.75,4.4,1.8,1.5,0,0\n", encoding="utf-8")
    (root / "ket-qua/allocation_manifest.json").write_text(json.dumps({"synthetic_only": True, "schedule_sha256": hashes}), encoding="utf-8")
    return root
