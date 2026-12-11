"""Synthetic regression and HTTP tests; no real CVAT operation or inference."""
from contextlib import nullcontext
import csv
import io
import json
import os
from pathlib import Path
import re
import tempfile
import threading
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from audit_fixture import create_fixture
from prep.audit_local import AuditStore, make_server
from prep import member_ready as member
from prep import snapshot_quick as quick
from scripts import day24_helper as h


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="day24-SYNTHETIC-")
        self.root = create_fixture(self.temp.name)
        self.store = AuditStore(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def request(self, round_number=1, turn="2", part="L1", **changes):
        view = self.store.view(part, round_number, turn)
        c = view["context"]
        form = dict(reviewer=c["reviewer"], frame=c["frames"][0], box_id=c["boxes"][0]["id"],
                    **{"class": "Car"}, ma_loi="E2", muc="chinh", nguon_loi="T", da_sua="co",
                    rule_id="R-SYNTHETIC-04", evidence='SYNTHETIC: đáy cao 0,45 m ở Side, cần sửa.\nĐối chiếu lần hai.',
                    confirmed=True, co_bi_script_co="khong")
        form.update(changes)
        return dict(part=part, round=round_number, turn=turn, revision=view["revision"],
                    snapshot_sha256=c["snapshot_sha256"], form=form)

    def test_both_rounds_turns_use_exact_pre_snapshot_and_schema(self):
        for n in (1, 2):
            for turn in ("2", "3"):
                request = self.request(n, turn)
                context = self.store.view("L1", n, turn)["context"]
                self.assertEqual(context["snapshot"], f"r{n}_L1_{'T' if turn=='2' else 'K1'}.csv")
                self.store.change("record", request)
                output = self.store.export(dict(request, revision=1))
                with (self.root / f"templates/audit_log_r{n}.csv").open(encoding="utf-8-sig") as handle:
                    schema = next(csv.reader(handle))
                rows = list(csv.DictReader(io.StringIO(output["csv"].lstrip('\ufeff'))))
                self.assertEqual(list(rows[0]), schema)
                self.assertEqual(rows[0]["nguoi_kiem"], context["reviewer"])
                self.assertIn("[Rule ID: R-SYNTHETIC-04]", rows[0]["ghi_chu"])
                self.assertIn("\n", rows[0]["ghi_chu"])
                self.assertEqual(Path(output["path"]).read_bytes(), output["csv"].encode("utf-8"))

    def test_wrong_reviewer_flag_without_confirmation_and_wrong_id_are_rejected(self):
        for change in (dict(reviewer="HAI"), dict(confirmed=False, co_bi_script_co="co"),
                       dict(box_id="999"), dict(frame="s05f59"), dict(ma_loi="E9"),
                       dict(rule_id=""), dict(evidence="")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.store.change("record", self.request(**change))
        self.assertEqual(self.store.view("L1", 1, "2")["entries"], [])

    def test_e5_without_box_empty_frame_and_missing_predecessor(self):
        request = self.request(ma_loi="E5", box_id="", frame="s01f05")
        self.store.change("record", request)
        self.assertEqual(self.store.view("L1", 1, "2")["entries"][0]["row"]["box_id"], "")
        path = self.root / "ket-qua/snapshots/r1_L1_K1.csv"
        path.unlink()  # Synthetic fixture only.
        context = self.store.view("L1", 1, "3")["context"]
        self.assertIsNone(context["boxes"])
        with self.assertRaises(ValueError):
            self.store.change("record", dict(request, turn="3", revision=0))

    def test_draft_and_unicode_survive_restart_but_do_not_export_as_confirmed_error(self):
        request = self.request(confirmed=False, evidence="SYNTHETIC bản nháp chưa kiểm")
        self.store.change("draft", request)
        restored = AuditStore(self.root)
        view = restored.view("L1", 1, "2")
        self.assertEqual(view["draft"]["evidence"], request["form"]["evidence"])
        self.assertEqual(view["entries"], [])
        with self.assertRaises(ValueError):
            restored.export(dict(request, revision=1))

    def test_conflict_edit_duplicate_and_changed_source_are_guarded(self):
        request = self.request()
        view = self.store.change("record", request)
        with self.assertRaises(ValueError):
            self.store.change("record", request)  # Stale tab revision.
        with self.assertRaises(ValueError):
            self.store.change("record", dict(request, revision=1))  # Duplicate.
        edited = self.request(evidence="SYNTHETIC sửa mô tả, vẫn cần xác nhận")
        edited["entry_id"] = view["entries"][0]["id"]
        view = self.store.change("record", edited)
        self.assertEqual(len(view["entries"]), 1)
        source = self.root / "ket-qua/snapshots/r1_L1_T.csv"
        source.write_text(source.read_text(encoding="utf-8").replace(",10,", ",11,"), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.store.export(dict(edited, revision=view["revision"]))

    def test_http_rejects_cross_origin_and_requires_local_token(self):
        server = make_server(self.store, 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            html = urlopen(base).read().decode()
            token = re.search('name="audit-token" content="([^"]+)"', html)[1]
            request = json.dumps(dict(part="L1", round=1, turn="2")).encode()
            for headers in ({}, {"X-Audit-Token": token, "Origin": "https://example.org"}):
                with self.assertRaises(HTTPError):
                    urlopen(Request(base+"/api/context", data=request, headers={"Content-Type": "application/json", **headers}))
            with urlopen(Request(base+"/api/context", data=request, headers={"Content-Type": "application/json", "X-Audit-Token": token})) as response:
                self.assertEqual(json.load(response)["context"]["reviewer"], "DUONG")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)


class QuickAndMemberTest(unittest.TestCase):
    def test_foreign_day14_revision_stops_before_install_or_inference(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "local/day14-tools").mkdir(parents=True)
            with (patch.object(member,"ROOT",root),patch.object(member,"resource_budget"),
                  patch.object(member.subprocess,"check_output",return_value="foreign-revision\n"),
                  patch.object(member,"run") as run):
                with self.assertRaises(ValueError):
                    member.setup_environment()
                run.assert_not_called()

    def test_snapshot_wrong_operator_skipped_stage_and_overwrite_are_rejected(self):
        with tempfile.TemporaryDirectory() as td, patch.object(h, "OUT", Path(td)), patch.object(h, "part", return_value={"T":"HAI","K1":"DUONG","K2":"HUNG","frames":"s01f00"}):
            snapshots = Path(td) / "snapshots"
            snapshots.mkdir()
            (snapshots / "r0_L1.csv").write_text("SYNTHETIC", encoding="utf-8")
            self.assertEqual(quick.plan("L1", 1, "T", "HAI")["stage"], "r1_T")
            for role, operator in (("T", "DUONG"), ("K1", "DUONG")):
                with self.assertRaises(ValueError):
                    quick.plan("L1", 1, role, operator)
            (snapshots / "r1_L1_T.csv").write_text("SYNTHETIC", encoding="utf-8")
            with self.assertRaises(ValueError):
                quick.plan("L1", 1, "T", "HAI")

    def test_existing_task_and_r0_skip_all_inference_import_export(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "snapshots").mkdir()
            (root / "snapshots/r0_L2.csv").write_text("SYNTHETIC", encoding="utf-8")
            (root / "task_L2.json").write_text("{}", encoding="utf-8")
            task = NS(id=901, name="D14-DAY24-NHOM47-L2-A")
            client = NS(tasks=NS(list=lambda:[task]))
            response = io.BytesIO(b'{"version":"2.83.0"}')
            with (patch.object(h,"OUT",root), patch.object(h,"LOCAL",root),
                  patch.object(h,"part",return_value={"T":"DUONG","frames":"s01f00"}),
                  patch.object(member,"frame_file"),patch.object(h,"validated_data"),
                  patch.object(member,"urlopen",return_value=response),patch("builtins.input",return_value="synthetic-user"),
                  patch.object(member.getpass,"getpass",return_value="synthetic-test-secret"),
                  patch.object(h,"login",return_value=nullcontext(client)),
                  patch.object(h,"verify_task",return_value=([],NS(shapes=["synthetic-shape"]))),
                  patch.object(h,"registry"),patch.object(member,"python") as run,
                  patch.object(h,"cmd_snapshot") as snapshot,patch.dict(os.environ,{},clear=False)):
                old = os.environ.get("CVAT_PASSWORD")
                member.ready_task("L2",root)
                run.assert_not_called()
                snapshot.assert_not_called()
                self.assertEqual(os.environ.get("CVAT_PASSWORD"),old)

    def test_prelabel_task_skips_detector_and_existing_prediction_is_reused(self):
        from prep import cvat_bootstrap as cv
        for has_labels in (True, False):
            with self.subTest(has_labels=has_labels), tempfile.TemporaryDirectory() as td:
                root=Path(td)
                (root / "task_L2.json").write_text("{}",encoding="utf-8")
                (root / "pp_L2.json").write_text('{"synthetic_only":true}',encoding="utf-8")
                task=NS(id=902,name="D14-DAY24-NHOM47-L2-A")
                client=NS(tasks=NS(list=lambda:[task]))
                with (patch.object(h,"OUT",root),patch.object(h,"LOCAL",root),
                      patch.object(h,"part",return_value={"T":"DUONG","frames":"s01f00"}),
                      patch.object(member,"frame_file"),patch.object(h,"validated_data"),
                      patch.object(member,"urlopen",return_value=io.BytesIO(b'{"version":"2.83.0"}')),
                      patch("builtins.input",side_effect=["synthetic-user","R0 L2"]),
                      patch.object(member.getpass,"getpass",return_value="synthetic-test-secret"),
                      patch.object(h,"login",return_value=nullcontext(client)),
                      patch.object(h,"verify_task",return_value=([],NS(shapes=["synthetic"] if has_labels else []))),
                      patch.object(h,"registry"),patch.object(cv,"verify_media"),
                      patch.object(cv,"bootstrap") as bootstrap,patch.object(h,"cmd_snapshot") as snapshot,
                      patch.object(member,"python") as run,patch.dict(os.environ,{},clear=False)):
                    member.ready_task("L2",root)
                    run.assert_not_called()
                    self.assertEqual(snapshot.call_count,1 if has_labels else 0)
                    self.assertEqual(bootstrap.call_count,0 if has_labels else 1)


if __name__ == "__main__":
    unittest.main()
