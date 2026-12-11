"""Synthetic orchestration checks. No real VF, CVAT API, inference or practice records."""
import csv
import json
from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from scripts import day24_helper as helper
from prep import data_vf


class Phase1Test(unittest.TestCase):
    def test_unpack_resume_reuses_crc_and_preserves_incomplete_copy(self):
        with tempfile.TemporaryDirectory() as td, patch.object(data_vf, "ROOT", Path(td)):
            root = Path(td)
            archive, dest = root / "synthetic.zip", root / "data/Data-VF"
            dest.mkdir(parents=True)
            calib = dest / "sequence_01/calib.json"
            calib.parent.mkdir()
            calib.write_bytes(b"{}")
            image = dest / "sequence_01/cameras/cam01/synthetic.jpg"
            image.parent.mkdir(parents=True)
            image.write_bytes(b"")
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("Data-VF/sequence_01/calib.json", b"{}")
                z.writestr("Data-VF/sequence_01/cameras/cam01/synthetic.jpg", b"SYNTHETIC_ARCHIVE_TEST")
            data_vf.extract(archive, dest, resume=True)
            self.assertEqual(calib.read_bytes(), b"{}")
            self.assertEqual(image.read_bytes(), b"SYNTHETIC_ARCHIVE_TEST")
            saved = list((root / "local/extraction_incomplete").rglob("synthetic.jpg"))
            self.assertEqual(len(saved), 1)
            self.assertEqual(saved[0].read_bytes(), b"")

    def test_unpack_rejects_zip_traversal_before_any_extraction(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            archive = root / "synthetic.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("Data-VF/../escape.txt", b"test")
            with self.assertRaises(ValueError):
                data_vf.extract(archive, root / "Data-VF")
            self.assertFalse((root / "Data-VF").exists())

    def test_heavy_lock_prevents_overlapping_inference_and_cleans_own_lock(self):
        with tempfile.TemporaryDirectory() as td, patch.object(helper, "LOCAL", Path(td)):
            with helper.heavy_lock():
                with self.assertRaises(FileExistsError):
                    with helper.heavy_lock():
                        self.fail("Second inference entered")
            self.assertFalse((Path(td) / "pointpillars.lock").exists())

    def test_changed_data_stops_before_inference(self):
        with tempfile.TemporaryDirectory() as td, patch.object(helper, "LOCAL", Path(td)):
            root = Path(td)
            lidar = root / "vf/sequence_01/lidar"
            lidar.mkdir(parents=True)
            for i in range(60):
                (lidar / f"{i:06d}.bin").write_bytes(b"\0" * 16)
            receipt = dict(data=str(root / "vf"), structure_valid=True,
                           files_sha256={"sequence_01/lidar/000000.bin": "incorrect hash"})
            (root / "data_vf_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "đã đổi"):
                helper.validated_data(root / "vf", ["s01f00"])

    def test_existing_prelabels_skip_inference(self):
        from contextlib import nullcontext
        client = NS(tasks=NS(retrieve=lambda task_id: object()))
        with (patch.object(helper, "registry", return_value=({"frames": "s01f00"}, {"task": 9})),
              patch.object(helper, "validated_data"),
              patch.object(helper, "login", return_value=nullcontext(client)),
              patch.object(helper, "verify_task", return_value=([], NS(shapes=["existing"]))),
              patch.object(helper, "run") as run):
            with self.assertRaisesRegex(ValueError, "không chạy inference lại"):
                helper.cmd_prelabel(NS(data=Path("unused"), host="http://localhost:8080", user="test"))
            run.assert_not_called()

    def test_round2_snapshot_requires_a_gate_before_export(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with (patch.object(helper, "LOCAL", root / "local"), patch.object(helper, "OUT", root / "out"),
                  patch.object(helper, "registry", return_value=({"frames": "s01f00"}, {"task": 9})),
                  patch.object(helper, "run") as run):
                with self.assertRaises(FileNotFoundError):
                    helper.cmd_snapshot(NS(part="L1", stage="r2_T"))
                run.assert_not_called()

    def test_gate_rejects_wrong_round2_operator_before_export(self):
        with (patch.object(helper, "registry", return_value=({"frames": "s01f00"}, {"task": 9})),
              patch.object(helper, "part", return_value={"T": "HAI", "K1": "HUNG", "K2": "DUONG"}),
              patch.object(helper, "run") as run):
            with self.assertRaisesRegex(ValueError, "operator"):
                helper.cmd_gate(NS(part="L1", stage="r2_K1", operator="DUONG"))
            run.assert_not_called()

    def test_gate_without_flags_allows_only_the_same_snapshot(self):
        from contextlib import nullcontext
        from scripts import script_eval
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            checks = root / "checks.py"
            checks.write_text("# synthetic test module marker\n", encoding="utf-8")
            client = NS(tasks=NS(retrieve=lambda task_id: object()))
            module = NS(**{f"rule_test_{i}": lambda b, c: [] for i in range(6)})
            state = {"changed": False}
            def run(script, *args, **kwargs):
                path = Path(args[args.index("--out") + 1])
                if Path(script).name == "export_snapshot.py":
                    payload = ",".join(helper.FIELDS) + "\n"
                    if state["changed"]:
                        payload += "s01f00,1,Car,10,0,0.75,4.4,1.8,1.5,0,0\n"
                    path.write_text(payload, encoding="utf-8")
                else:
                    path.write_text("frame,box_id,ma_loi,luat\n", encoding="utf-8")
            with (patch.object(helper, "LOCAL", root / "local"), patch.object(helper, "OUT", root / "out"),
                  patch.object(helper, "registry", return_value=({"frames": "s01f00"}, {"task": 9, "api_frame_order": []})),
                  patch.object(helper, "part", return_value={"T": "HAI"}),
                  patch.object(helper, "validated_data"), patch.object(script_eval, "load_checks", return_value=module),
                  patch.object(helper, "login", return_value=nullcontext(client)),
                  patch.object(helper, "verify_task", return_value=([], NS(shapes=[]))),
                  patch.object(helper, "run", side_effect=run)):
                args = NS(part="L1", stage="r2_T", operator="HAI", data=root / "vf", checks=checks,
                          host="http://localhost:8080", user="test")
                helper.cmd_gate(args)
                receipt = json.loads((root / "local/gates/accepted_r2_L1_T.csv.json").read_text(encoding="utf-8"))
                self.assertEqual((receipt["flags"], receipt["kept_with_reason"]), (0, 0))
                # Official preceding r1 K2 is required too; only a temporary test fixture here.
                previous = root / "out/snapshots/r1_L1_K2.csv"
                helper.exclusive(previous, ",".join(helper.FIELDS) + "\n")
                state["changed"] = True
                with self.assertRaisesRegex(ValueError, "Nhãn đã đổi"):
                    helper.cmd_snapshot(NS(part="L1", stage="r2_T", host="http://localhost:8080", user="test"))
                self.assertFalse((root / "out/snapshots/r2_L1_T.csv").exists())
                state["changed"] = False
                helper.cmd_snapshot(NS(part="L1", stage="r2_T", host="http://localhost:8080", user="test"))
                self.assertTrue((root / "out/snapshots/r2_L1_T.csv").exists())
                self.assertEqual(helper.digest(root / "out/snapshots/r2_L1_T.csv"), receipt["snapshot_sha256"])


if __name__ == "__main__":
    unittest.main()
