"""Validate the next human stage/operator, then call the official snapshot helper."""
import argparse
import json
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import day24_helper as h


def filename(part, stage):
    return f"r0_{part}.csv" if stage == "r0" else f"{stage.split('_')[0]}_{part}_{stage.split('_')[1]}.csv"


def plan(part, round_number, role, operator):
    row = h.part(part, round_number)
    if operator != row[role]:
        raise ValueError(f"Sai operator: {role} vòng {round_number} của {part} phải là {row[role]}")
    stage = f"r{round_number}_{role}"
    index = h.STAGES.index(stage)
    existing = [(h.OUT / "snapshots" / filename(part, s)).exists() for s in h.STAGES]
    if existing[index]:
        raise ValueError(f"{filename(part, stage)} đã có; không ghi đè/xuất lại lịch sử")
    if not all(existing[:index]) or any(existing[index+1:]):
        raise ValueError("Stage không phải lượt kế tiếp: kiểm đủ snapshot trước đó và không có snapshot vượt lượt")
    return dict(part=part, stage=stage, author=row["T"], operator=operator, frames=row["frames"].split(),
                output=filename(part, stage), qc_gate_required=round_number == 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", required=True, choices=("L1", "L2", "L3", "L4"))
    parser.add_argument("--round", type=int, choices=(1, 2), required=True)
    parser.add_argument("--role", choices=("T", "K1", "K2"), required=True)
    parser.add_argument("--operator", required=True)
    parser.add_argument("--inspect", action="store_true", help="Chỉ kiểm stage/lịch, không gọi API hoặc export")
    parser.add_argument("--saved", action="store_true")
    parser.add_argument("--user")
    parser.add_argument("--host", default="http://localhost:8080")
    args = parser.parse_args()
    try:
        expected = plan(args.part, args.round, args.role, args.operator)
        print(json.dumps(expected, ensure_ascii=False, indent=2))
        if args.inspect:
            return
        if not args.saved:
            raise ValueError("Save trong CVAT và xác nhận --saved trước; tool không xác nhận Save thay người thao tác")
        user = args.user or input("Tên đăng nhập CVAT local: ").strip()
        # Helper verifies task binding, exact six frames, Shape, metadata order, prior stage and QC gate.
        h.cmd_snapshot(SimpleNamespace(part=args.part, author=expected["author"], stage=expected["stage"],
                                       host=args.host, user=user))
        print("Đã export đúng lượt; giữ nguyên snapshot vừa xuất.")
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"STOP: {exc}\n")


if __name__ == "__main__":
    main()
