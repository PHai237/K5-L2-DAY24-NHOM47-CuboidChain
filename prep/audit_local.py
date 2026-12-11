"""Offline audit form served on loopback; stdlib only, no CVAT writes or flag import."""
import argparse
import csv
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import re
import secrets
import sys
import threading
import uuid
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import day24_helper as h


class AuditStore:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.folder = self.root / "local/audit"
        self.path = self.folder / "drafts.json"
        self.lock = threading.RLock()
        self.state = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {"contexts": {}}

    def context(self, part, round_number, turn):
        if part not in {"L1", "L2", "L3", "L4"} or str(round_number) not in {"1", "2"} or str(turn) not in {"2", "3"}:
            raise ValueError("Chọn L1–L4, round 1/2, lượt 2 (K1) hoặc 3 (K2)")
        round_number, turn = int(round_number), str(turn)
        out = self.root / "ket-qua"
        manifest = json.loads((out / "allocation_manifest.json").read_text(encoding="utf-8"))
        for name, sha in manifest["schedule_sha256"].items():
            if h.digest(out / name) != sha:
                raise ValueError("Schedule khác phiên phân bổ đã khóa")
        schedule = h.load_schedule(out / ("schedule.csv" if round_number == 1 else "schedule_r2.csv"))
        row = schedule[part]
        role, before = ("K1", "T") if turn == "2" else ("K2", "K1")
        name = f"r{round_number}_{part}_{before}.csv"
        path = out / "snapshots" / name
        boxes = h.snapshot_rows(path, row["frames"].split()) if path.exists() else None
        guideline = out / f"guideline_v{round_number-1}.md"
        rule_ids = sorted(set(re.findall(r"R-[A-Z0-9_-]+", guideline.read_text(encoding="utf-8")))) if guideline.exists() else []
        return dict(key=f"r{round_number}_{part}_{turn}", part=part, round=round_number, turn=turn,
                    author=row["T"], reviewer=row[role], role=role, frames=row["frames"].split(),
                    snapshot=name, snapshot_sha256=h.digest(path) if boxes is not None else None,
                    boxes=boxes, rule_ids=rule_ids, next_snapshot=f"r{round_number}_{part}_{role}.csv")

    def view(self, part, round_number, turn):
        with self.lock:
            context = self.context(part, round_number, turn)
            state = self.state["contexts"].get(context["key"], {})
            return dict(context=context, revision=state.get("revision", 0), draft=state.get("draft", {}),
                        entries=state.get("entries", []))

    def persist(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        data = (json.dumps(self.state, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        temp = self.folder / (uuid.uuid4().hex + ".tmp")
        with temp.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if self.path.exists():
            backup = self.folder / "drafts.previous.json"
            backup_tmp = self.folder / (uuid.uuid4().hex + ".tmp")
            backup_tmp.write_bytes(self.path.read_bytes())
            os.replace(backup_tmp, backup)
        os.replace(temp, self.path)

    def validate(self, context, form):
        if context["boxes"] is None:
            raise ValueError(f"Chờ {context['snapshot']}; không thay bằng r0 hoặc snapshot sau sửa")
        if form.get("reviewer") != context["reviewer"]:
            raise ValueError(f"Sai người kiểm: {context['role']} phải là {context['reviewer']}")
        if form.get("confirmed") is not True:
            raise ValueError("Người kiểm phải xác nhận đã quan sát bằng chứng; cờ script chưa phải lỗi")
        frame, box_id = form.get("frame", ""), str(form.get("box_id", "")).strip()
        error = form.get("ma_loi")
        if frame not in context["frames"] or error not in {f"E{i}" for i in range(1, 9)}:
            raise ValueError("Sai frame hoặc mã E1–E8")
        if error != "E5" and not any(b["frame"] == frame and b["id"] == box_id for b in context["boxes"]):
            raise ValueError("Box ID phải có trong snapshot trước lượt kiểm; chỉ E5 cho phép vật chưa có hộp")
        if error == "E5" and box_id and not any(b["frame"] == frame and b["id"] == box_id for b in context["boxes"]):
            raise ValueError("E5 chưa có hộp: để trống box ID, mô tả vật/vị trí trong bằng chứng")
        enums = {"class": h.CLASSES, "muc": {"nang", "chinh", "nhe"}, "nguon_loi": {"T", "K1", "PL"},
                 "da_sua": {"co", "khong"}}
        for key, options in enums.items():
            if form.get(key) not in options:
                raise ValueError(f"Thiếu/sai {key}")
        evidence, rule = str(form.get("evidence", "")).strip(), str(form.get("rule_id", "")).strip()
        if not evidence or not rule or len(evidence) > 4000 or len(rule) > 120 or any(c in rule for c in "\r\n[]"):
            raise ValueError("Cần bằng chứng cụ thể và Rule ID hợp lệ, không chỉ chép cờ script")
        row = dict(round=str(context["round"]), lat=context["part"], frame=frame, box_id=box_id,
                   **{"class": form["class"]}, tac_gia=context["author"], nguoi_kiem=context["reviewer"],
                   luot=context["turn"], ma_loi=error, muc=form["muc"], da_sua=form["da_sua"],
                   nguon_loi=form["nguon_loi"], ghi_chu=f"[Rule ID: {rule}] {evidence}")
        if context["round"] == 2:
            if form.get("co_bi_script_co") not in {"co", "khong"}:
                raise ValueError("Vòng 2 cần ghi người kiểm có thấy cờ script hay không")
            row["co_bi_script_co"] = form["co_bi_script_co"]
        return row

    def change(self, action, request):
        with self.lock:
            context = self.context(request["part"], request["round"], request["turn"])
            state = self.state["contexts"].setdefault(context["key"], {"revision": 0, "draft": {}, "entries": []})
            if request.get("revision") != state["revision"]:
                raise ValueError("Bản nháp đã đổi ở tab khác; tải lại trước khi ghi, không ghi đè")
            form = request.get("form", {})
            if not isinstance(form, dict) or len(json.dumps(form)) > 16000:
                raise ValueError("Bản nháp không hợp lệ/quá lớn")
            if action == "draft":
                state["draft"] = form  # Incomplete form is retained but never counted/exported as an error.
            elif action == "record":
                row = self.validate(context, form)
                if request.get("snapshot_sha256") != context["snapshot_sha256"]:
                    raise ValueError("Snapshot đã đổi khi đang ghi; dừng và kiểm bản trước lượt")
                entry_id = request.get("entry_id")
                old = next((x for x in state["entries"] if x["id"] == entry_id), None)
                if entry_id and old is None:
                    raise ValueError("Không tìm thấy dòng cần sửa")
                if any(x["row"] == row and x["id"] != entry_id for x in state["entries"]):
                    raise ValueError("Dòng trùng đã có; sửa dòng cũ thay vì ghi lặp")
                entry = dict(id=entry_id or uuid.uuid4().hex, row=row, form=dict(form, confirmed=False),
                             snapshot_sha256=context["snapshot_sha256"], utc=datetime.now(timezone.utc).isoformat())
                if old:
                    state["entries"][state["entries"].index(old)] = entry
                else:
                    state["entries"].append(entry)
                state["draft"] = {}
            else:
                raise ValueError("Thao tác không được hỗ trợ")
            state["revision"] += 1
            self.persist()
            return self.view(request["part"], request["round"], request["turn"])

    def export(self, request):
        with self.lock:
            context = self.context(request["part"], request["round"], request["turn"])
            state = self.state["contexts"].get(context["key"], {})
            if request.get("revision") != state.get("revision", 0):
                raise ValueError("Bản audit đã đổi; tải lại trước export")
            entries = state.get("entries", [])
            if not entries:
                raise ValueError("Chưa có lỗi đã xác nhận; không tạo audit giả hoặc kết luận không lỗi")
            fields, _ = h.table(self.root / f"templates/audit_log_r{context['round']}.csv")
            for entry in entries:
                if entry["snapshot_sha256"] != context["snapshot_sha256"]:
                    raise ValueError("Snapshot nguồn đã đổi; không export audit sang phiên khác")
                if self.validate(context, dict(entry["form"], confirmed=True)) != entry["row"]:
                    raise ValueError("Dòng nháp không khớp schema/nguồn; cần người kiểm sửa")
            stream = io.StringIO(newline="")
            writer = csv.DictWriter(stream, fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(x["row"] for x in entries)
            content = "\ufeff" + stream.getvalue()
            name = f"{context['key']}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')}.csv"
            path = self.folder / "exports" / name
            h.exclusive(path, content.encode("utf-8"))
            return dict(filename=name, csv=content, path=str(path), rows=len(entries), sha256=h.digest(path))


def make_server(store, port=8764):
    token = secrets.token_urlsafe(32)
    assets = ROOT / "prep/audit_ui"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, status, content, content_type="application/json; charset=utf-8"):
            data = content if isinstance(content, bytes) else json.dumps(content, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def trusted(self):
            host = f"127.0.0.1:{self.server.server_port}"
            origin = self.headers.get("Origin")
            if (self.headers.get("Host") != host or (origin and origin != "http://" + host)
                    or self.headers.get("X-Audit-Token") != token):
                raise ValueError("Chỉ nhận thao tác từ giao diện local đang mở")

        def do_GET(self):
            try:
                if self.path in {"/", "/audit.js", "/audit.css"}:
                    name = "index.html" if self.path == "/" else self.path[1:]
                    data = (assets / name).read_bytes()
                    if name == "index.html":
                        data = data.replace(b"__AUDIT_TOKEN__", token.encode())
                    kind = {"index.html": "text/html", "audit.js": "text/javascript", "audit.css": "text/css"}[name]
                    self.send(200, data, kind + "; charset=utf-8")
                else:
                    self.send(404, {"error": "Không có đường dẫn này"})
            except OSError:
                self.send(500, {"error": "Không đọc được giao diện local"})

        def do_POST(self):
            try:
                self.trusted()
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536 or self.headers.get_content_type() != "application/json":
                    raise ValueError("Chỉ nhận JSON dưới 64 KiB")
                request = json.loads(self.rfile.read(size))
                if self.path == "/api/context":
                    result = store.view(request["part"], request["round"], request["turn"])
                elif self.path in {"/api/draft", "/api/record"}:
                    result = store.change(self.path.rsplit("/", 1)[1], request)
                elif self.path == "/api/export":
                    result = store.export(request)
                else:
                    raise ValueError("Thao tác không được hỗ trợ")
                self.send(200, result)
            except (ValueError, OSError, KeyError, TypeError) as exc:
                self.send(400, {"error": str(exc)})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8764)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        store = AuditStore()
    except (OSError, ValueError):
        parser.exit(2, "STOP: Không đọc được local/audit/drafts.json. Giữ nguyên file và kiểm bản drafts.previous.json; không tự tạo nháp thay thế.\n")
    store.folder.mkdir(parents=True, exist_ok=True)
    lock = store.folder / "server.lock"
    try:
        h.exclusive(lock, f"PID={os.getpid()}\n")
    except FileExistsError:
        parser.exit(2, "STOP: audit server đang chạy hoặc lần trước dừng đột ngột. Kiểm PID trong local/audit/server.lock; chỉ bỏ file lock khi PID đó đã kết thúc.\n")
    try:
        with make_server(store, args.port) as server:
            url = f"http://127.0.0.1:{server.server_port}"
            print(url, "— giữ terminal mở; Ctrl+C dừng, nháp nằm local/audit", flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        parser.exit(2, f"STOP: Không mở được cổng audit local ({exc}); kiểm tiến trình cũ hoặc chọn --port khác.\n")
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()
