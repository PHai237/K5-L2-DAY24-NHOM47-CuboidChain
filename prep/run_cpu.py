"""Run unchanged official CPU scripts sequentially with Windows resource/API receipts.

Local logs only. Stops only its own child if free RAM stays below 0.75 GiB for 3 s.
No GPU/WSL settings, applications or detector configuration are changed.
"""
import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import day24_helper as h


def process_stats(handle):
    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (k, ctypes.c_size_t) for k in ("peak_rss", "rss", "peak_pool", "pool", "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile")]
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    handle = wintypes.HANDLE(int(handle))
    if not ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
        raise ctypes.WinError()
    times = [wintypes.FILETIME() for _ in range(4)]
    if not ctypes.windll.kernel32.GetProcessTimes(handle, *(ctypes.byref(t) for t in times)):
        raise ctypes.WinError()
    cpu = sum((t.dwHighDateTime << 32) + t.dwLowDateTime for t in times[2:]) / 1e7
    return dict(rss_bytes=counters.rss, peak_rss_bytes=counters.peak_rss, cpu_seconds=cpu)


def process_tree_stats(parent):
    # Windows venv python.exe is a redirector: measure its real interpreter child too.
    class Entry(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD), ("pid", wintypes.DWORD),
                    ("heap", ctypes.c_size_t), ("module", wintypes.DWORD), ("threads", wintypes.DWORD),
                    ("parent", wintypes.DWORD), ("priority", wintypes.LONG), ("flags", wintypes.DWORD),
                    ("exe", wintypes.WCHAR * 260)]
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel.Process32FirstW.argtypes = kernel.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.OpenProcess.restype = wintypes.HANDLE
    snapshot = kernel.CreateToolhelp32Snapshot(2, 0)
    if snapshot == ctypes.c_void_p(-1).value:
        raise ctypes.WinError()
    entries, entry = [], Entry()
    entry.size = ctypes.sizeof(entry)
    try:
        valid = kernel.Process32FirstW(snapshot, ctypes.byref(entry))
        while valid:
            entries.append((entry.pid, entry.parent))
            valid = kernel.Process32NextW(snapshot, ctypes.byref(entry))
    finally:
        kernel.CloseHandle(snapshot)
    children = {parent.pid}
    while True:
        expanded = children | {pid for pid, owner in entries if owner in children}
        if expanded == children:
            break
        children = expanded
    result = {}
    for pid in children:
        handle = kernel.OpenProcess(0x0410, False, pid)
        if handle:
            try:
                result[str(pid)] = process_stats(handle)
            except OSError:
                pass  # Child may have exited between enumeration and query.
            finally:
                kernel.CloseHandle(handle)
    return result


def about():
    try:
        with urlopen("http://localhost:8080/api/server/about", timeout=2) as response:
            return dict(status=response.status, version=json.load(response)["version"])
    except Exception as exc:
        return dict(error=type(exc).__name__)


def stop_child(child):
    """Stop only this wrapper's inference subtree, including the Windows venv redirector."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    for pid in process_tree_stats(child):
        if int(pid) == child.pid:
            continue
        handle = kernel.OpenProcess(1, False, int(pid))
        if handle:
            try:
                kernel.TerminateProcess(handle, 2)
            finally:
                kernel.CloseHandle(handle)
    if child.poll() is None:
        child.terminate()
    child.wait(timeout=15)


def monitor(command, cwd, directory):
    if h.free_memory() < 2 * 1024**3:
        raise ValueError("RAM khả dụng <2 GiB; chưa khởi chạy, giữ nguyên các ứng dụng")
    directory.mkdir(parents=True, exist_ok=False)
    samples, api, reason = [], [], None
    start = time.monotonic()
    before = h.free_memory()
    low_since = None
    process_maxima = {}
    with h.heavy_lock(), (directory / "output.txt").open("x", encoding="utf-8") as log:
        child = subprocess.Popen(command, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                                 env=dict(os.environ, PYTHONUTF8="1", PYTHONUNBUFFERED="1", OMP_NUM_THREADS="2",
                                          MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", CUDA_VISIBLE_DEVICES=""))
        try:
            while child.poll() is None:
                elapsed = time.monotonic() - start
                free = h.free_memory()
                tree = process_tree_stats(child)
                for pid, stats in tree.items():
                    process_maxima[pid] = {key: max(value, process_maxima.get(pid, {}).get(key, 0)) for key, value in stats.items()}
                samples.append(dict(elapsed_s=round(elapsed, 3), free_bytes=free, processes=tree))
                if not api or elapsed - api[-1]["elapsed_s"] >= 10:
                    api.append(dict(elapsed_s=round(elapsed, 3), **about()))
                low_since = (low_since or time.monotonic()) if free < .75 * 1024**3 else None
                if low_since and time.monotonic() - low_since >= 3:
                    reason = "Free RAM below 0.75 GiB for 3 seconds; stopped this inference child only"
                    stop_child(child)
                    break
                time.sleep(.5)
        except BaseException:
            if child.poll() is None:
                stop_child(child)
            raise
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), command=command, cwd=str(cwd),
                   exit_code=child.returncode, stop_reason=reason, elapsed_s=round(time.monotonic()-start, 3),
                   free_before_bytes=before, free_after_bytes=h.free_memory(),
                   minimum_free_bytes=min([before] + [s["free_bytes"] for s in samples]),
                   process_maxima=process_maxima, process_measurement="sampled launcher and descendant interpreters; CPU is observed lower bound",
                   samples=samples, cvat_api=api + [dict(elapsed_s=round(time.monotonic()-start, 3), **about())],
                   cpu_threads=2, official_default_config=True)
    (directory / "resources.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print((directory / "output.txt").read_text(encoding="utf-8"))
    print(json.dumps({k: v for k, v in receipt.items() if k not in {"samples", "command", "cwd"}}, indent=2))
    return child.returncode or (2 if reason else 0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("selftest", "prelabel"))
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--part", choices=("L1", "L2", "L3", "L4"))
    a = p.parse_args()
    day14 = ROOT / "local/day14-tools"
    if os.name != "nt":
        p.error("Resource monitor này dành cho Windows")
    try:
        if a.mode == "selftest":
            h.validated_data(a.data, ["s05f40"])
            command = [sys.executable, "-X", "utf8", "scripts/pp_selftest.py", "--data", str(a.data.resolve())]
            directory = h.LOCAL / "evidence/phase2/selftest_vf"
        else:
            if not a.part:
                p.error("prelabel cần --part")
            prior = json.loads((h.LOCAL / "evidence/phase2/selftest_vf/resources.json").read_text())
            if prior["exit_code"] != 0 or prior["stop_reason"]:
                raise ValueError("Selftest VF chưa PASS; chưa chạy sáu frame")
            frames = h.part(a.part)["frames"].split()
            h.validated_data(a.data, frames)
            frame_file = h.LOCAL / f"frames_{a.part}.txt"
            if frame_file.read_text(encoding="utf-8-sig").split() != frames:
                raise ValueError("Sai danh sách sáu frame")
            out = h.LOCAL / f"pp_{a.part}.json"
            if out.exists() or (h.OUT / "snapshots" / f"r0_{a.part}.csv").exists():
                raise ValueError("Đã có prediction/r0; không inference lại")
            command = [sys.executable, "-X", "utf8", "scripts/pp_prelabel.py", "--data", str(a.data.resolve()),
                       "--frames", str(frame_file), "--out", str(out)]
            directory = h.LOCAL / f"evidence/phase2/prelabel_{a.part}"
        raise SystemExit(monitor(command, day14, directory))
    except (OSError, ValueError, KeyError) as exc:
        p.exit(2, f"STOP: {exc}\n")


if __name__ == "__main__":
    main()
