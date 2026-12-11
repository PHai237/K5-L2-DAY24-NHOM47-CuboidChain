"""Six advisory QC rules; audit confirmation is always performed by a human.

New rules use label geometry only. PCA research remains separate and unused.
Compatible with the unchanged official script_eval.py contract.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.checks_starter import (Context, load_points, load_snapshot, compare_flags,
                                   write_flags, rule_day, rule_size, rule_pts)


def fits(box, cls, ctx, swap=False):
    values = (box['w'], box['l'], box['h']) if swap else (box['l'], box['w'], box['h'])
    return all(low <= value <= high for value, (low, high) in zip(values, ctx.size_range(cls)))


def rule_axis_dimensions(box, ctx):
    """E1 candidate: vehicle axes appear swapped, not a 180-degree conclusion."""
    if box['cls'] not in {'Car', 'Truck', 'Bus'} or box['l'] >= box['w']:
        return []
    return ['E1'] if not fits(box, box['cls'], ctx) and fits(box, box['cls'], ctx, swap=True) else []


def rule_class_dimensions(box, ctx):
    """E4 candidate: oversized Car also fits a heavy-vehicle size range.

    Camera must establish vehicle function. This never changes class itself.
    """
    if box['cls'] != 'Car' or fits(box, 'Car', ctx):
        return []
    if box['h'] <= ctx.size_range('Car')[2][1]:
        return []
    return ['E4'] if any(fits(box, cls, ctx) for cls in ('Truck', 'Bus')) else []


def angular_half(box):
    distance = math.hypot(box['x'], box['y'])
    bearing = math.atan2(box['y'], box['x'])
    offset = box['yaw'] - bearing
    half_width = abs(math.sin(offset))*box['l']/2 + abs(math.cos(offset))*box['w']/2
    return bearing, math.atan2(half_width, distance), distance


def rule_occlusion_geometry(box, ctx):
    """E8 candidate: a closer labeled box covers the target's angular width.

    Conservatively requires separated footprints and vertical overlap. Static
    occluders without labels, calibration and camera reasoning are not covered.
    """
    if box['occluded']:
        return []
    angle, half, distance = angular_half(box)
    if distance < 1:
        return []
    bottom, top = box['z']-box['h']/2, box['z']+box['h']/2
    for other in ctx.boxes:
        if other['id'] == box['id']:
            continue
        oa, oh, od = angular_half(other)
        separation = (math.hypot(box['l'],box['w'])+math.hypot(other['l'],other['w']))/2
        if od < 1 or distance-od <= separation:
            continue
        difference = abs((oa-angle+math.pi) % math.tau-math.pi)
        overlap = min(top,other['z']+other['h']/2)-max(bottom,other['z']-other['h']/2)
        if difference+half <= oh and overlap >= box['h']*0.5:
            return ['E8']
    return []


if __name__ == '__main__':
    from scripts import checks_starter
    checks_starter.__dict__.update({k:v for k,v in globals().items() if k.startswith('rule_')})
    checks_starter.main()
