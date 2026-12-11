"""Synthetic-only browser fixture server; writes only within its TemporaryDirectory."""
from pathlib import Path
import sys
import tempfile
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_fixture import create_fixture
from prep.audit_local import AuditStore, make_server

with tempfile.TemporaryDirectory(prefix="day24-SYNTHETIC-browser-") as folder:
    server = make_server(AuditStore(create_fixture(folder)), 0)
    Parent = server.RequestHandlerClass
    class Handler(Parent):
        def do_POST(self):
            if self.path == "/__test_stop":
                self.send(200, {"test_server_only": True})
                threading.Thread(target=self.server.shutdown, daemon=True).start()
            else:
                super().do_POST()
    server.RequestHandlerClass = Handler
    print(f"http://127.0.0.1:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
