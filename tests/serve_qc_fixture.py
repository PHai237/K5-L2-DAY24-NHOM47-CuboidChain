"""Serve only generated synthetic points for browser smoke; never read real VF."""
import json
from pathlib import Path
import sys
import tempfile
import threading

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prep.visual_qc import make_server
from test_visual_qc import fixture

with tempfile.TemporaryDirectory(prefix='day24-SYNTHETIC-qc-browser-') as folder:
    _,report=fixture(Path(folder))
    # A flag supports selection/queue tests, but remains unconfirmed.
    for boxes in report['frames']['s01f00']['versions'].values():
        boxes[0]['flags']=[dict(code='E2',rule='SYNTHETIC',detail='SYNTHETIC visual case')]
    with make_server(report,Path(folder),0) as server:
        threading.Thread(target=lambda: (sys.stdin.readline(),server.shutdown()),daemon=True).start()
        print(server.viewer_url,flush=True)
        server.serve_forever()
