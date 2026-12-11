"""Synthetic-only safety/contract checks; never contacts CVAT or loads VF data."""
import csv
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import day24_helper as helper
from prep import qc_candidates as qc


def box(**kwargs):
    return dict(dict(frame="s01f00", id="1", cls="Car", x=10., y=0., z=.75,
                     l=4.4, w=1.8, h=1.5, yaw=0., occluded=False), **kwargs)


def cloud(angle=0., offset=0., count=2000, face_only=False):
    rng = np.random.default_rng(24)
    ground = np.c_[rng.uniform([3, -7], [17, 7], (12000, 2)), np.zeros(12000)]
    uv = rng.uniform([-2.1, -.8], [2.1, .8], (count, 2))
    if face_only:
        uv[:, 1] = .7
    c, s = math.cos(angle), math.sin(angle)
    xy = uv @ np.array([[c, s], [-s, c]]) + [10 + offset, 0]
    objects = np.c_[xy, rng.uniform(.4, 1.3, count)]
    pts = np.vstack((ground, objects))
    return np.c_[pts, np.zeros(len(pts))].astype("<f4")


class HelperSafetyTest(unittest.TestCase):
    def test_exclusive_preserves_historical_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "r0_L1.csv"
            path.write_bytes(b"history\r\n")
            with self.assertRaises(FileExistsError):
                helper.exclusive(path, "replacement")
            self.assertEqual(path.read_bytes(), b"history\r\n")

    def test_task_requires_exact_six_frames_five_cuboid_labels_and_3d(self):
        names = [f"s01f{i:02d}" for i in range(6)]
        task = NS(dimension="3d", size=6,
                  get_meta=lambda: NS(frames=[NS(name=f + ".pcd") for f in names]),
                  get_labels=lambda: [NS(id=i, name=c, type="cuboid") for i, c in enumerate(helper.CLASSES)],
                  get_annotations=lambda: NS(tracks=[], tags=[], shapes=[]))
        self.assertEqual(helper.verify_task(task, names)[0], names)
        for dimension, count in (("2d", 6), ("3d", 24), ("3d", 5)):
            task.dimension, task.size = dimension, count
            with self.assertRaises(ValueError):
                helper.verify_task(task, names)

    def test_task_wrong_frames_or_tracks_are_rejected(self):
        task = NS(dimension="3d", size=6,
                  get_meta=lambda: NS(frames=[NS(name=f"s01f{i:02d}.pcd") for i in range(6)]),
                  get_labels=lambda: [NS(id=i, name=c, type="cuboid") for i, c in enumerate(helper.CLASSES)],
                  get_annotations=lambda: NS(tracks=["track"], tags=[], shapes=[]))
        with self.assertRaises(ValueError):
            helper.verify_task(task, [f"s02f{i:02d}" for i in range(6)])
        with self.assertRaises(ValueError):
            helper.verify_task(task, [f"s01f{i:02d}" for i in range(6)])

    def test_host_rejects_external_or_embedded_credentials(self):
        for host in ("https://example.org", "http://user:secret@localhost:8080", "http://localhost:8080/api"):
            with self.assertRaises(ValueError):
                helper.local_host(host)

    def test_pending_seed_does_not_create_a_session(self):
        with patch.object(helper, "exclusive") as write:
            with self.assertRaises(ValueError):
                helper.cmd_session(NS(members=["HAI", "DUONG", "HUNG", "HA"], seed="PENDING"))
            write.assert_not_called()

    def test_snapshot_rejects_nan_wrong_class_and_outside_frame(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "snap.csv"
            for changed in ({"x": "nan"}, {"class": "Other"}, {"frame": "s02f00"}, {"l": 0}):
                row = box()
                row["class"] = row.pop("cls")
                row["occluded"] = "0"
                row.update(changed)
                with path.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.DictWriter(handle, helper.FIELDS)
                    writer.writeheader()
                    writer.writerow(row)
                with self.assertRaises(ValueError):
                    helper.snapshot_rows(path, ["s01f00"])

    def test_session_uses_official_schedule_and_rejects_tampering_or_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            frames = root / "synthetic_frames.txt"
            frames.write_text("\n".join(f"s01f{i:02d}" for i in range(24)), encoding="utf-8")
            args = NS(frames=frames, seed="SYNTHETIC_TEST_ONLY", members=["HAI", "DUONG", "HUNG", "HA"])
            with patch.object(helper, "OUT", root / "ket-qua"), patch.object(helper, "LOCAL", root / "local"):
                helper.cmd_session(args)
                helper.cmd_frames(NS(part="L1"))
                first = helper.part("L1")
                second = helper.part("L1", 2)
                self.assertEqual((first["T"], first["K1"], first["K2"]), ("HAI", "DUONG", "HUNG"))
                self.assertEqual((second["K1"], second["K2"]), ("HUNG", "DUONG"))
                self.assertEqual((root / "local/frames_L1.txt").read_text().split(), frames.read_text().split()[:6])
                with self.assertRaises(ValueError):
                    helper.cmd_session(args)
                schedule = root / "ket-qua/schedule.csv"
                schedule.write_text(schedule.read_text(encoding="utf-8") + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    helper.session()


class CandidateTest(unittest.TestCase):
    def test_oriented_iou_known_rotation_and_symmetry(self):
        a = box(l=2., w=2.)
        b = box(l=2., w=2., yaw=math.pi / 4)
        self.assertAlmostEqual(qc.oriented_iou(a, b), math.sqrt(.5))
        self.assertAlmostEqual(qc.oriented_iou(a, b), qc.oriented_iou(b, a))
        self.assertAlmostEqual(qc.oriented_iou(a, a), 1.)
        self.assertEqual(qc.oriented_iou(a, box(x=30)), 0.)

    def test_duplicate_flags_pair_but_not_self_or_disjoint_height(self):
        a, b = box(), box(id="2", yaw=.2)
        points = np.empty((0, 4))
        self.assertEqual(qc.rule_duplicate(a, qc.Context(points, [a, b])), ["E6"])
        self.assertEqual(qc.rule_duplicate(b, qc.Context(points, [a, b])), ["E6"])
        self.assertEqual(qc.rule_duplicate(a, qc.Context(points, [a])), [])
        self.assertEqual(qc.rule_duplicate(a, qc.Context(points, [a, box(id="2", z=10)])), [])

    def test_axis_detects_40_degrees_on_confident_elongated_cluster(self):
        a = box()
        self.assertEqual(qc.rule_axis_pca(a, qc.Context(cloud(math.radians(40)), [a])), ["E1"])

    def test_pca_cannot_claim_180_degree_reversal(self):
        a = box(yaw=math.pi)
        self.assertEqual(qc.rule_axis_pca(a, qc.Context(cloud(), [a])), [])

    def test_occlusion_sparse_points_or_one_face_abstain(self):
        for a, points in ((box(occluded=True), cloud(offset=.6)),
                          (box(), cloud(count=12)), (box(), cloud(offset=.6, face_only=True))):
            ctx = qc.Context(points, [a])
            self.assertEqual(qc.rule_axis_pca(a, ctx), [])
            self.assertEqual(qc.rule_center_distribution(a, ctx), [])

    def test_center_distribution_flags_offset_and_keeps_centered_cluster(self):
        a = box()
        self.assertEqual(qc.rule_center_distribution(a, qc.Context(cloud(offset=.6), [a])), ["E7"])
        self.assertEqual(qc.rule_center_distribution(a, qc.Context(cloud(), [a])), [])

    def test_multiple_objects_abstain_from_pca_and_center(self):
        a, b = box(), box(id="2", x=12)
        ctx = qc.Context(cloud(offset=.6), [a, b])
        self.assertEqual(qc.rule_axis_pca(a, ctx), [])
        self.assertEqual(qc.rule_center_distribution(a, ctx), [])

    def test_official_eval_contract_counts_denominators_and_null_in_both_rounds(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            lidar = root / "vf/sequence_01/lidar"
            lidar.mkdir(parents=True)
            schedule = root / "schedule.csv"
            schedule.write_text("lat\nL1\n", encoding="utf-8")
            audit = root / "audit.csv"
            for round_number in (1, 2):
                for stage in ("T", "K1"):
                    row = box()
                    row["class"] = row.pop("cls")
                    row["occluded"] = "0"
                    with (root / f"r{round_number}_L1_{stage}.csv").open("w", newline="", encoding="utf-8") as handle:
                        writer = csv.DictWriter(handle, helper.FIELDS)
                        writer.writeheader()
                        writer.writerow(row)
                for angle, expected in ((0., (0, 0, 0, None, None)),
                                        (math.radians(40), (1, 1, 2, 1., .5))):
                    cloud(angle).tofile(lidar / "000000.bin")
                    content = "round,lat,frame,box_id,luot,ma_loi\n"
                    if angle:
                        content += f"{round_number},L1,s01f00,1,2,E1\n{round_number},L1,s01f00,,3,E5\n"
                    audit.write_text(content, encoding="utf-8")
                    result = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/script_eval.py"),
                                             str(ROOT / "prep/qc_candidates.py"), str(audit),
                                             "--snapshots", str(root), "--schedule", str(schedule),
                                             "--data-vf", str(root / "vf"), "--round", str(round_number)],
                                            capture_output=True, text=True, encoding="utf-8", check=True)
                    report = json.loads(result.stdout)
                    self.assertEqual(tuple(report[k] for k in ("khop", "audit_so_duoc", "co", "recall", "precision_toi_thieu")), expected)
                    self.assertTrue(all("K2" not in name for name in report["snapshot_da_chay"]))
                    if angle:
                        self.assertEqual(report["audit_ngoai_mau"], {"E5": 1})


if __name__ == "__main__":
    unittest.main()
