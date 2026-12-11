"""RESEARCH ONLY: AI permitted on synthetic by Lead, 2026-12-10.

Not selected for ket-qua/checks.py. Thresholds need round-1 audit and group review.
Flags invite human inspection. They do not authorize edits, deletion or guideline changes.
Implements the exact checks_starter/script_eval contract with three additional rule_* functions.
"""
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.checks_starter import (Context, load_points, load_snapshot, compare_flags,
                                    write_flags, rule_day, rule_size, rule_pts)
from scripts.prelabel import area, clip, corners


def oriented_iou(a, b):
    """Reuse official polygon clipping; no centre-distance shortcut for long rotated boxes."""
    polygon = clip(corners(a), corners(b))
    intersection = area(polygon) if len(polygon) >= 3 else 0.0
    return intersection / (a["l"] * a["w"] + b["l"] * b["w"] - intersection)


def rule_duplicate(box, ctx):
    # Different classes or separated z intervals need human reasoning, not automatic merging.
    for other in ctx.boxes:
        if other["id"] == box["id"] or other["cls"] != box["cls"]:
            continue
        z_overlap = min(box["z"] + box["h"] / 2, other["z"] + other["h"] / 2) - max(
            box["z"] - box["h"] / 2, other["z"] - other["h"] / 2)
        if z_overlap / min(box["h"], other["h"]) >= 0.5 and oriented_iou(box, other) > 0.3:
            return ["E6"]  # Both boxes are flagged for inspection; neither is declared a ghost.
    return []


def object_points(box, ctx):
    """Use an expanded ROI to avoid PCA being forced to the candidate box axis.

    Abstain on occlusion, unknown ground, too few elevated points, multiple objects in ROI,
    or support covering too little of both box axes. This is still a heuristic.
    """
    if box["occluded"] or box["cls"] not in {"Car", "Truck", "Bus"}:
        return None
    ground = ctx.ground_z(box)
    if ground is None:
        return None
    radius = math.hypot(box["l"], box["w"]) / 2 + 0.75
    if ctx.neighbors(box, radius * 2):
        return None
    points = ctx.points
    selected = points[(np.hypot(points[:, 0] - box["x"], points[:, 1] - box["y"]) <= radius)
                      & (points[:, 2] > ground + 0.25)
                      & (points[:, 2] <= box["z"] + box["h"] / 2 + 0.3), :2]
    if len(selected) < 40 or not np.isfinite(selected).all():
        return None
    centered = selected - [box["x"], box["y"]]
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    uv = centered @ np.array([[c, -s], [s, c]])
    span = np.percentile(uv, 95, axis=0) - np.percentile(uv, 5, axis=0)
    if span[0] < box["l"] * 0.6 or span[1] < box["w"] * 0.6:
        return None
    return selected


def rule_axis_pca(box, ctx):
    points = object_points(box, ctx)
    if points is None or box["l"] / box["w"] < 1.5:
        return []
    values, vectors = np.linalg.eigh(np.cov(points.T))
    if values[0] <= 1e-8 or values[1] / values[0] < 3:
        return []
    yaw = math.atan2(vectors[1, 1], vectors[0, 1])
    # Axis modulo pi: a 180-degree front/back reversal is NOT detectable with PCA.
    difference = abs((yaw - box["yaw"] + math.pi / 2) % math.pi - math.pi / 2)
    # Bootstrap stability is a confidence gate, not a calibrated error probability.
    rng = np.random.default_rng(24)
    for _ in range(12):
        sample = points[rng.integers(0, len(points), len(points))]
        _, axes = np.linalg.eigh(np.cov(sample.T))
        angle = math.atan2(axes[1, 1], axes[0, 1])
        if abs((angle - yaw + math.pi / 2) % math.pi - math.pi / 2) > math.radians(10):
            return []
    return ["E1"] if difference > math.radians(30) else []


def rule_center_distribution(box, ctx):
    points = object_points(box, ctx)
    if points is None:
        return []
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    uv = (points - [box["x"], box["y"]]) @ np.array([[c, -s], [s, c]])
    low, high = np.percentile(uv, [5, 95], axis=0)
    # Both sides need observed support; a single visible face/partial cluster abstains.
    if np.any(low >= -0.1) or np.any(high <= 0.1):
        return []
    geometric_center = (low + high) / 2
    median = np.median(uv, axis=0)
    if np.linalg.norm(geometric_center - median) > 0.2:
        return []
    return ["E7"] if np.linalg.norm(geometric_center) > 0.3 else []


def main():
    # The official CLI discovers rule_* in its own globals; bind this module's rule set
    # without editing the official source. script_eval.py imports our symbols directly.
    from scripts import checks_starter
    rules = {k: v for k, v in globals().items() if k.startswith("rule_")}
    checks_starter.__dict__.update(rules)
    checks_starter.main()


if __name__ == "__main__":
    main()
