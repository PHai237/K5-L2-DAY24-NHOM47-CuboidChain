"""Synthetic allocation/credential-free orchestration regression tests."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prep import allocation as a
from prep import cvat_bootstrap as c
from prep import run_cpu
from scripts import day24_helper as h


class Phase2Test(unittest.TestCase):
    def test_sampling_is_order_independent_without_replacement_and_seed_sensitive(self):
        pool = [f"s{s:02d}f{i:02d}" for s in range(1, 6) for i in range(60)]
        first = a.sample(pool, "SYNTHETIC-1")
        self.assertEqual(first, a.sample(list(reversed(pool)), "SYNTHETIC-1"))
        self.assertEqual(len(set(first)), 24)
        self.assertNotEqual(first, a.sample(pool, "SYNTHETIC-2"))
        with self.assertRaises(ValueError):
            a.sample(pool + [pool[0]], "SYNTHETIC")

    def test_group_provenance_bootstrap_and_tamper_guard(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            pool = [f"s{s:02d}f{i:02d}" for s in range(1, 6) for i in range(60)]
            frames = a.sample(pool, "SYNTHETIC")
            source = root / "source.txt"
            source.write_bytes(a.payload(frames))
            with patch.object(h, "OUT", root / "out"), patch.object(h, "LOCAL", root / "local"):
                h.cmd_session(NS(frames=source, seed="SYNTHETIC", members=h.MEMBERS, group_allocated=True))
                manifest = dict(h.session(), algorithm=a.ALGORITHM, candidate_count=300,
                                frames=frames, candidate_pool_sha256=a.hashlib.sha256(a.payload(pool)).hexdigest())
                self.assertFalse(manifest["coach_assignment_confirmed"])
                a.bootstrap(manifest)
                a.bootstrap(manifest)  # Reuse identical session on author machines, without schedule overwrite.
                bad = copy.deepcopy(manifest)
                bad["frames"][0], bad["frames"][1] = bad["frames"][1], bad["frames"][0]
                with self.assertRaises(ValueError):
                    a.bootstrap(bad)
                local = h.LOCAL / "frames.txt"
                local.write_text("different session\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    a.bootstrap(manifest)

    def test_reconciliation_checks_geometry_and_ignores_only_ids_yaw_period(self):
        row = dict(frame="s01f00", id="p1", **{"class": "Car"}, x=1, y=2, z=3, l=4, w=2, h=1, yaw=0, occluded=0)
        other = dict(row, id="902", yaw=6.283185307179586)
        self.assertEqual(c.signature([row]), c.signature([other]))
        self.assertNotEqual(c.signature([row]), c.signature([dict(other, x=1.2)]))
        self.assertNotEqual(c.signature([row]), c.signature([dict(other, occluded=1)]))

    def test_low_ram_does_not_launch_any_child(self):
        with tempfile.TemporaryDirectory() as td, patch.object(h, "free_memory", return_value=1024**3), patch.object(run_cpu.subprocess, "Popen") as start:
            with self.assertRaises(ValueError):
                run_cpu.monitor(["never-launch"], ROOT, Path(td) / "logs")
            start.assert_not_called()

    def test_stale_conversion_with_same_box_count_is_rejected(self):
        prediction = {"s01f00": [dict(label="Car", x=1, y=2, z=3, length=4, width=2, height=1, yaw=0)]}
        csv = [dict(frame="s01f00", **{"class": "Car"}, x=1, y=2, z=3, l=4, w=2, h=1, yaw=0, occluded=0)]
        c.verify_prediction(prediction, ["s01f00"], csv)
        with self.assertRaises(ValueError):
            c.verify_prediction(prediction, ["s01f00"], [dict(csv[0], x=2)])

    def test_git_preserves_snapshot_and_schedule_bytes_with_autocrlf(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout
            git("init", "-q")
            git("config", "core.autocrlf", "true")
            (root / ".gitattributes").write_bytes((ROOT / ".gitattributes").read_bytes())
            (root / ".gitignore").write_bytes((ROOT / ".gitignore").read_bytes())
            private = ["ket-qua/pp_L1.json", "ket-qua/private/pred_A.json", "ket-qua/calib.json"]
            ignored = git("check-ignore", "--", *private, "ket-qua/allocation_manifest.json").decode().splitlines()
            self.assertEqual(ignored, private)
            fixtures = {"ket-qua/snapshots/r0_L1.csv": b"frame,id\r\ns01f00,1\r\n",
                        "ket-qua/schedule.csv": b"lat,frames\nL1,s01f00\n",
                        "ket-qua/frames.txt": b"s01f00\ns01f01\n"}
            for name, content in fixtures.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
                git("add", "--", name)
                self.assertEqual(git("show", f":{name}"), content)
            git("diff", "--cached", "--check")

    @unittest.skipUnless(os.name == "nt", "Windows process-tree accounting")
    def test_windows_venv_real_interpreter_is_in_monitored_tree(self):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(2)"], stdout=subprocess.DEVNULL)
        try:
            time.sleep(.25)
            tree = run_cpu.process_tree_stats(child)
            self.assertIn(str(child.pid), tree)
            self.assertGreaterEqual(len(tree), 2)  # venv launcher + actual Python interpreter
            self.assertGreater(sum(x["rss_bytes"] for x in tree.values()), 5*1024**2)
        finally:
            child.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
