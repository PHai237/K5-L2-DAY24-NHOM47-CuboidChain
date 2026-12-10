"""Interactive local-only login/read check. Writes no password, token or task content."""
import getpass
from importlib.metadata import version
import json
from pathlib import Path
import sys
from datetime import datetime, timezone
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.day24_helper import local_host
from check_setup import cvat_branch


def main():
    from cvat_sdk.api_client import ApiClient, Configuration, models
    host = local_host("http://localhost:8080")
    receipt = {"utc": datetime.now(timezone.utc).isoformat(), "host": host,
               "login": False, "task_api": False, "three_d_task_read": False}
    try:
        with urlopen(host + "/api/server/about", timeout=10) as response:
            receipt["server_version"] = json.load(response)["version"]
        receipt["sdk_version"] = version("cvat-sdk")
        branch = cvat_branch(receipt["server_version"])
        if branch != cvat_branch(receipt["sdk_version"]) or not (2, 83) <= branch < (3, 0):
            raise ValueError("Version mismatch")
        username = input("Tên đăng nhập CVAT local: ").strip()
        password = getpass.getpass("Mật khẩu (không ghi vào receipt): ")
        with ApiClient(Configuration(host=host)) as client:
            client.auth_api.create_login(models.LoginSerializerExRequest(username=username, password=password),
                                         _request_timeout=15)
            del password
            receipt["login"] = True
            tasks, _ = client.tasks_api.list(page_size=1, _request_timeout=15)
            receipt["task_api"] = True
            receipt["task_count"] = tasks.count
            # Read one existing 3D task's metadata only, without annotations or media.
            tasks3d, _ = client.tasks_api.list(
                page_size=1, filter=json.dumps({"==": [{"var": "dimension"}, "3d"]}), _request_timeout=15)
            receipt["existing_3d_count"] = tasks3d.count
            receipt["three_d_task_read"] = bool(tasks3d.results and tasks3d.results[0].dimension == "3d")
            receipt["no_tasks_created_or_changed"] = True
    except Exception as exc:
        receipt["error_type"] = type(exc).__name__
        receipt["http_status"] = getattr(exc, "status", None)
        print("Chưa đạt:", receipt["error_type"], receipt["http_status"])
    path = ROOT / "local/evidence/phase1/cvat_login.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    print("Receipt local:", path)
    return 0 if receipt["login"] and receipt["task_api"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
