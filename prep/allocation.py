"""Lead-authorized, reproducible allocation; validate real VF before one-time sampling.

No model output is consulted. SHA256 ranking defines a deterministic permutation.
Public output contains frame IDs and integrity hashes only, never VF media.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import day24_helper as h

SEED = "NHOM47-DAY24-20261210"
ALGORITHM = "sha256-rank-v1: sort by SHA256(UTF8(seed + LF + frame)), tie by frame; take first 24"


def payload(frames):
    return ("\n".join(frames) + "\n").encode("utf-8")


def sample(pool, seed):
    if len(pool) < 24 or len(set(pool)) != len(pool) or not seed.strip():
        raise ValueError("Pool phải có ít nhất 24 frame duy nhất và SEED không rỗng")
    return sorted(pool, key=lambda f: (hashlib.sha256((seed + "\n" + f).encode()).digest(), f))[:24]


def bootstrap(manifest):
    frames = manifest["frames"]
    pool = [f"s{s:02d}f{i:02d}" for s in range(1, 6) for i in range(60)]
    if (manifest["team"] != "NHOM47" or manifest["level"] != "L2" or manifest["members"] != h.MEMBERS
            or manifest["candidate_count"] != 300
            or manifest["algorithm"] != ALGORITHM or manifest["allocation_source"] != "group"
            or manifest["coach_assignment_confirmed"] is not False
            or frames != sample(pool, manifest["seed"])
            or hashlib.sha256(payload(frames)).hexdigest() != manifest["frames_sha256"]
            or hashlib.sha256(payload(pool)).hexdigest() != manifest["candidate_pool_sha256"]):
        raise ValueError("Manifest phân bổ không khớp thuật toán/SEED/nguồn/hash")
    for name, sha in manifest["schedule_sha256"].items():
        if h.digest(h.OUT / name) != sha:
            raise ValueError(f"Lịch đã đổi: {name}")
    for round_number, name in ((1, "schedule.csv"), (2, "schedule_r2.csv")):
        rows = h.load_schedule(h.OUT / name)
        if set(rows) != {f"L{i}" for i in range(1, 5)}:
            raise ValueError("Lịch thiếu/thừa phần việc")
        for i, author in enumerate(h.MEMBERS):
            row = rows[f"L{i+1}"]
            step = (1, 2) if round_number == 1 else (2, 1)
            if (row["frames"].split() != frames[i*6:i*6+6] or row["T"] != author
                    or row["K1"] != h.MEMBERS[(i+step[0]) % 4]
                    or row["K2"] != h.MEMBERS[(i+step[1]) % 4]):
                raise ValueError("Lịch không khớp phân bổ/vai chính thức")
    # Identical serialization on every author's machine; task bindings use its hash.
    session = {k: manifest[k] for k in ("team", "level", "members", "seed", "coach_assignment_confirmed",
                                       "allocation_source", "frames_sha256", "schedule_sha256")}
    for path, content in ((h.LOCAL / "frames.txt", payload(frames)),
                          (h.LOCAL / "session_manifest.json", (json.dumps(session, ensure_ascii=False, indent=2) + "\n").encode())):
        if path.exists():
            if path.read_bytes() != content:
                raise ValueError(f"Không ghi đè phiên khác: {path}")
        else:
            h.exclusive(path, content)


def allocate(data):
    if any(p.exists() for p in (h.OUT / "allocation_manifest.json", h.OUT / "frames.txt",
                                h.OUT / "schedule.csv", h.LOCAL / "frames.txt", h.LOCAL / "session_manifest.json")):
        raise ValueError("Đã có phân bổ/phiên; không lấy mẫu lại hoặc ghi đè")
    # Fresh full validation includes all BINs, seven matching cameras and calibration.
    # Separate interpreter avoids the two official repositories' `scripts` namespaces colliding.
    with tempfile.TemporaryDirectory() as td:
        fresh = Path(td) / "validated.json"
        h.run(ROOT / "prep/data_vf.py", data.resolve(), "--receipt", fresh)
        current = json.loads(fresh.read_text(encoding="utf-8"))
    sequences, hashes = current["sequences"], current["files_sha256"]
    receipt = json.loads((h.LOCAL / "data_vf_receipt.json").read_text(encoding="utf-8"))
    if (not receipt["structure_valid"] or Path(receipt["data"]).resolve() != data.resolve()
            or hashes != receipt["files_sha256"]):
        raise ValueError("Revision Data-VF khác receipt; cần Lead kiểm tra trước phân bổ")
    pool = [f"s{s:02d}f{i:02d}" for s in range(1, 6) for i in range(sequences[f"sequence_{s:02d}"]["bin"])]
    if len(pool) != 300:
        raise ValueError("Cần đúng 300 frame hợp lệ")
    frames = sample(pool, SEED)
    h.exclusive(h.LOCAL / "frames.txt", payload(frames))
    h.cmd_session(SimpleNamespace(frames=h.LOCAL / "frames.txt", members=h.MEMBERS, seed=SEED, group_allocated=True))
    session = h.session()
    manifest = dict(**session, algorithm=ALGORITHM, utc=datetime.now(timezone.utc).isoformat(),
                    authorization="Lead Phase 2: group may randomly allocate 24 frames; seed chosen by group, not Coach",
                    candidate_count=len(pool), candidate_pool_sha256=hashlib.sha256(payload(pool)).hexdigest(),
                    frames=frames, dataset_revision=dict(
                        source="Data-VF.zip already present locally; Lead authorizes this revision in Phase 2",
                        archive_sha256=receipt.get("archive_sha256"),
                        files_count=len(hashes),
                        file_manifest_sha256=hashlib.sha256("".join(f"{k}\t{hashes[k]}\n" for k in sorted(hashes)).encode()).hexdigest(),
                        manifest_algorithm="SHA256 UTF8 sorted relative POSIX path + TAB + SHA256(file bytes) + LF",
                        bins=300, camera_images=2100, calibration_entries=35,
                        coach_revision_confirmation="PENDING"))
    h.exclusive(h.OUT / "frames.txt", payload(frames))
    h.exclusive(h.OUT / "allocation_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    bootstrap(manifest)
    print("ALLOCATION LOCKED", manifest["frames_sha256"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("allocate")
    a.add_argument("--data", type=Path, required=True)
    a.add_argument("--lead-authorized", action="store_true", required=True)
    a = sub.add_parser("bootstrap", help="Verify public allocation and hydrate private session on each author's machine")
    a.add_argument("--data", type=Path, help="Also verify freshly checked dataset revision against group manifest")
    a = p.parse_args()
    try:
        if a.cmd == "allocate":
            allocate(a.data)
        else:
            manifest = json.loads((h.OUT / "allocation_manifest.json").read_text(encoding="utf-8"))
            if a.data:
                receipt = json.loads((h.LOCAL / "data_vf_receipt.json").read_text(encoding="utf-8"))
                hashes = receipt["files_sha256"]
                actual = hashlib.sha256("".join(f"{k}\t{hashes[k]}\n" for k in sorted(hashes)).encode()).hexdigest()
                if (not receipt["structure_valid"] or Path(receipt["data"]).resolve() != a.data.resolve()
                        or actual != manifest["dataset_revision"]["file_manifest_sha256"]):
                    raise ValueError("Data-VF trên máy này không khớp revision nhóm đã khóa")
            bootstrap(manifest)
    except (ValueError, OSError, KeyError) as exc:
        p.exit(2, f"STOP: {exc}\n")


if __name__ == "__main__":
    main()
