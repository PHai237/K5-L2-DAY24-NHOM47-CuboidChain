"""Interactive Windows member entrypoint. Reuses official commands and existing artifacts.

No automatic CVAT/Docker start, configuration change, reallocation or rerun of predictions.
"""
import argparse
import getpass
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace as NS
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
DAY14_COMMIT = "d86c24f47036ef0d261c02e0b45ce086ce37c525"
DAY14_URL = "https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel"
sys.path.insert(0, str(ROOT))


def run(*args, cwd=ROOT):
    subprocess.run(list(map(str, args)), cwd=cwd, env=dict(os.environ, PYTHONUTF8="1"), check=True)


def python(script, *args, cwd=ROOT):
    run(sys.executable, "-X", "utf8", ROOT / script, *args, cwd=cwd)


def resource_budget():
    from scripts.day24_helper import free_memory
    free, disk = free_memory(), shutil.disk_usage(ROOT).free
    print(f"RAM khả dụng {free/2**30:.2f} GiB; ổ đĩa còn {disk/2**30:.2f} GiB")
    if free < 2 * 2**30 or disk < 4 * 2**30:
        raise ValueError("Cần RAM khả dụng >=2 GiB và ổ đĩa trống >=4 GiB; không tự tắt ứng dụng")


def setup_environment():
    if sys.version_info < (3, 11):
        raise ValueError("Dùng Python >=3.11 trong venv Day24")
    resource_budget()
    day14 = ROOT / "local/day14-tools"
    if not day14.exists():
        day14.parent.mkdir(parents=True, exist_ok=True)
        run("git", "clone", DAY14_URL, day14)
        run("git", "-C", day14, "checkout", DAY14_COMMIT)
    head = subprocess.check_output(["git", "-C", str(day14), "rev-parse", "HEAD"], text=True).strip()
    if head != DAY14_COMMIT:
        raise ValueError("Day14 hiện có khác revision nhóm; không tự checkout hoặc sửa WIP")
    run("git", "-C", day14, "diff", "--quiet")
    run("git", "-C", day14, "diff", "--cached", "--quiet")
    probe = "import torch; assert torch.version.cuda is None"
    if subprocess.run([sys.executable, "-c", probe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        import importlib.util
        if importlib.util.find_spec("torch"):
            raise ValueError("Torch hiện có không phải bản CPU tương thích; tạo venv riêng, không tự gỡ/thay bản cũ")
        run(sys.executable, "-m", "pip", "install", "torch", "--index-url", "https://download.pytorch.org/whl/cpu")
    run(sys.executable, "-m", "pip", "install", "-r", ROOT / "requirements.txt", "-r", day14 / "requirements.txt", "cvat-sdk==2.83.0")
    run(sys.executable, "-m", "pip", "check")
    weights = day14 / "third_party/PointPillars/pretrained/epoch_160.pth"
    if not weights.is_file():
        if (day14 / "third_party/PointPillars").exists():
            raise ValueError("Upstream đã có nhưng thiếu weights: dừng để kiểm, không để setup_pp xóa cây hiện có")
        python("local/day14-tools/scripts/setup_pp.py", cwd=day14)
    print("Môi trường CPU sẵn sàng; chưa chạy inference.")


def prepare_data(data):
    python("scripts/day24_helper.py", "data-check", "--data", data)
    python("prep/allocation.py", "bootstrap", "--data", data)


def frame_file(part):
    from scripts import day24_helper as h
    frames = h.part(part)["frames"].split()
    path = h.LOCAL / f"frames_{part}.txt"
    if path.exists():
        if path.read_text(encoding="utf-8-sig").split() != frames:
            raise ValueError("File frame local khác lịch; không ghi đè")
    else:
        h.cmd_frames(NS(part=part))


def ready_task(part, data):
    from scripts import day24_helper as h
    from prep import cvat_bootstrap as cv
    from prep.snapshot_quick import filename
    author = h.part(part)["T"]
    frame_file(part)
    h.validated_data(data, h.part(part)["frames"].split())
    host = "http://localhost:8080"
    with urlopen(host + "/api/server/about", timeout=5) as response:
        if json.load(response)["version"] != "2.83.0":
            raise ValueError("Entrypoint ghim SDK/server 2.83.0; không tự nâng CVAT")
    user = input("Tên đăng nhập CVAT local: ").strip()
    previous = os.environ.get("CVAT_PASSWORD")
    os.environ["CVAT_PASSWORD"] = getpass.getpass("Mật khẩu (chỉ trong RAM): ")
    try:
        name = f"D14-DAY24-NHOM47-{part}-A"
        with h.login(host, user) as client:
            tasks = [t for t in client.tasks.list() if t.name == name]
            if len(tasks) > 1:
                raise ValueError("Nhiều task cùng tên; Lead cần xác định, không xóa")
            task = tasks[0] if tasks else None
            if task:
                _, ann = h.verify_task(task, h.part(part)["frames"].split())
                args = NS(part=part, author=author, task=task.id, host=host, user=user)
                if not (h.LOCAL / f"task_{part}.json").exists():
                    h.cmd_bind(args)
                h.registry(args)
                if (h.OUT / "snapshots" / filename(part, "r0")).exists():
                    print(f"Đã có r0, task {task.id}. Không inference/import/export lại; mở CVAT kiểm trực tiếp.")
                    return
                if ann.shapes:
                    cv.verify_media(task)
                    if input(f"Xác nhận nhãn hiện tại là pre-label ban đầu CHƯA sửa, nhập R0 {part}: ").strip() != f"R0 {part}":
                        raise ValueError("Chưa xác nhận bản r0; giữ nguyên task")
                    args.stage = "r0"
                    h.cmd_snapshot(args)
                    return
        if (h.OUT / "snapshots" / filename(part, "r0")).exists():
            raise ValueError("Có r0 nhưng không tìm thấy đúng task local: kiểm binding, không tạo task mới")
        predictions = h.LOCAL / f"pp_{part}.json"
        if not predictions.exists():
            prior = h.LOCAL / "evidence/phase2/selftest_vf/resources.json"
            if prior.exists():
                result = json.loads(prior.read_text(encoding="utf-8"))
                if result["exit_code"] or result["stop_reason"]:
                    raise ValueError("Selftest cũ chưa PASS; xem log, không tự ghi đè/chạy lại")
            else:
                resource_budget()
                python("prep/run_cpu.py", "selftest", "--data", data)
            resource_budget()
            python("prep/run_cpu.py", "prelabel", "--data", data, "--part", part)
        else:
            print("Tái dùng prediction hiện có, không inference lại.")
        cv.bootstrap(NS(part=part, author=author, data=data, day14=ROOT / "local/day14-tools",
                        python=Path(sys.executable), host=host, user=user))
    finally:
        if previous is None:
            os.environ.pop("CVAT_PASSWORD", None)
        else:
            os.environ["CVAT_PASSWORD"] = previous


def inspect():
    """Read-only check usable on Hai's machine; no installation, task operation or inference."""
    from scripts import day24_helper as h
    from prep.allocation import sample
    manifest = json.loads((ROOT / "ket-qua/allocation_manifest.json").read_text(encoding="utf-8"))
    pool = [f"s{s:02d}f{i:02d}" for s in range(1, 6) for i in range(60)]
    if sample(pool, manifest["seed"]) != manifest["frames"]:
        raise ValueError("Phân bổ khác SEED; không triển khai")
    for name, sha in manifest["schedule_sha256"].items():
        if h.digest(ROOT / "ket-qua" / name) != sha:
            raise ValueError("Hash lịch không khớp")
    print("PASS: phân bổ và lịch giữ nguyên; CLI/data/bootstrap/inference/snapshot dùng script chính thức.")
    resource_budget()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    try:
        if args.check_only:
            inspect()
            return
        choice = input("Phần việc trên máy bạn [L2/L3/L4]: ").strip().upper()
        if choice not in {"L2", "L3", "L4"}:
            raise ValueError("Entrypoint thành viên chỉ dùng L2, L3 hoặc L4 trên máy đúng tác giả")
        author = {"L2": "DUONG", "L3": "HUNG", "L4": "HA"}[choice]
        if input(f"Đây là máy tác giả {author}? Nhập {author}: ").strip().upper() != author:
            raise ValueError("K1/K2 cần sang máy tác giả; không dựng phần việc người khác tại đây")
        mode = input("1=setup + kiểm data; 2=tiếp tục task/r0; 3=setup → data → task/r0: ").strip()
        if mode not in {"1", "2", "3"}:
            raise ValueError("Chọn 1, 2 hoặc 3")
        data = Path(input("Đường dẫn Data-VF có sequence_01…05 trực tiếp: ").strip().strip('"')).resolve()
        if mode in {"1", "3"}:
            setup_environment()
        prepare_data(data)
        frame_file(choice)
        if mode in {"2", "3"}:
            ready_task(choice, data)
    except Exception as exc:
        if isinstance(exc, (ValueError, OSError, subprocess.CalledProcessError)):
            parser.exit(2, f"STOP: {exc}\n")
        parser.exit(2, f"STOP: {type(exc).__name__}; không ghi credential vào log.\n")


if __name__ == "__main__":
    main()
