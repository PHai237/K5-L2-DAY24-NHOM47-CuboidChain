"""Local VF structure/integrity check; no frame selection, labels or remote upload."""
import argparse
from datetime import datetime, timezone
import getpass
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import zipfile
import zlib
import uuid

ROOT = Path(__file__).resolve().parents[1]
DAY14 = ROOT / "local/day14-tools"
SEQUENCES = {f"sequence_{i:02d}" for i in range(1, 6)}
CAMERAS = {"cam01", "cam03", "cam05", "cam06", "cam07", "cam08", "cam09"}


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def validate(data):
    import numpy as np
    from PIL import Image
    sys.path.insert(0, str(DAY14))
    from scripts import vf_common, vf_qa
    actual = {p.name for p in data.glob("sequence_*") if p.is_dir()}
    if actual != SEQUENCES:
        raise ValueError("Cần trực tiếp sequence_01 đến sequence_05, không lồng thêm Data-VF")
    result, hashes = {}, {}
    official = vf_common.list_sequences(data)
    for seq in sorted(SEQUENCES):
        folder = data / seq
        bins = sorted((folder / "lidar").glob("*.bin"))
        if len(bins) != 60 or len(official[int(seq[-2:])]) != 60:
            raise ValueError(f"{seq}: cần đúng 60 BIN")
        stamps = {p.stem for p in bins}
        for path in bins:
            if not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{seq}: BIN rỗng hoặc không chia hết 16")
            with path.open("rb") as handle:
                while True:
                    block = np.fromfile(handle, dtype="<f4", count=262144)
                    if not len(block):
                        break
                    if not np.isfinite(block).all():
                        raise ValueError(f"{seq}: BIN chứa NaN/Inf")
        counts = {}
        if {p.name for p in (folder / "cameras").iterdir() if p.is_dir()} != CAMERAS:
            raise ValueError(f"{seq}: cần đúng 7 camera chính thức")
        for camera in sorted(CAMERAS):
            images = sorted((folder / "cameras" / camera).glob("*.jpg"))
            if len(images) != 60 or {p.stem for p in images} != stamps:
                raise ValueError(f"{seq}/{camera}: ảnh không khớp đủ 60 timestamp BIN")
            for path in images:
                with Image.open(path) as image:
                    image.verify()
            counts[camera] = len(images)
        calibration = vf_qa.load_calib(folder)
        if set(calibration) != CAMERAS:
            raise ValueError(f"{seq}: calibration thiếu camera")
        for camera in calibration.values():
            if not np.isfinite(np.asarray(camera["T"], dtype=float)).all() or not np.isfinite(np.asarray(camera["K"], dtype=float)).all():
                raise ValueError(f"{seq}: calibration NaN/Inf")
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                hashes[path.relative_to(data).as_posix()] = sha256(path)
        result[seq] = {"bin": len(bins), "camera_images": counts, "calibration_entries": len(calibration)}
        print(f"OK {seq}: 60 BIN, 420 ảnh, 7 calibration", flush=True)
    return result, hashes


def matching_entry(path, info):
    if not path.is_file() or path.stat().st_size != info.file_size:
        return False
    crc = 0
    with path.open("rb") as handle:
        while block := handle.read(65536):
            crc = zlib.crc32(block, crc)
    return crc == info.CRC


def extract(archive, dest, resume=False):
    if dest.exists() and not resume:
        raise ValueError("Đích đã có; dùng validate, không ghi đè dữ liệu")
    with zipfile.ZipFile(archive) as zip_file:
        infos = zip_file.infolist()
        names = [i.filename for i in infos]
        if len(set(names)) != len(names):
            raise ValueError("ZIP có đường dẫn trùng")
        for info in infos:
            path = PurePosixPath(info.filename)
            parts = path.parts
            if (not parts or parts[0] != "Data-VF" or path.is_absolute() or ".." in parts
                    or "\\" in info.filename or (len(parts) > 1 and parts[1] not in SEQUENCES)
                    or (info.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError("ZIP có đường dẫn ngoài cấu trúc VF hoặc symlink")
            if not info.is_dir() and not (
                (len(parts) == 3 and parts[2] == "calib.json")
                or (len(parts) == 4 and parts[2] == "lidar" and path.suffix == ".bin")
                or (len(parts) == 5 and parts[2] == "cameras" and parts[3] in CAMERAS and path.suffix == ".jpg")):
                raise ValueError("ZIP có file ngoài whitelist VF; không tự giải nén file khác")
        size = sum(i.file_size for i in infos)
        if shutil.disk_usage(dest.parent).free < size + 2 * 1024**3:
            raise ValueError("Thiếu dung lượng: cần dữ liệu cộng ít nhất 2 GiB dự phòng")
        password = getpass.getpass("Mật khẩu ZIP Coach cấp (không lưu): ").encode() if any(i.flag_bits & 1 for i in infos) else None
        # Verify password/CRC on a small calibration BEFORE creating an output directory.
        zip_file.read("Data-VF/sequence_01/calib.json", pwd=password)
        dest.mkdir(exist_ok=resume)
        restored, reused = 0, 0
        work = ROOT / "local/extraction_work"
        work.mkdir(parents=True, exist_ok=True)
        print("Đang giải nén; giữ cửa sổ mở đến khi có VALID. Password không lưu.", flush=True)
        for info in infos:
            if info.is_dir():
                continue
            output = dest.joinpath(*PurePosixPath(info.filename).parts[1:])
            output.parent.mkdir(parents=True, exist_ok=True)
            if resume and matching_entry(output, info):
                reused += 1
                continue
            temp = work / uuid.uuid4().hex
            with zip_file.open(info, pwd=password) as source, temp.open("xb") as target:
                shutil.copyfileobj(source, target, length=65536)
            if not matching_entry(temp, info):
                raise ValueError("CRC/size không khớp; giữ file đang làm trong local/extraction_work")
            if output.exists():
                saved = ROOT / "local/extraction_incomplete" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f") / output.relative_to(dest)
                saved.parent.mkdir(parents=True, exist_ok=True)
                # Preserve only this exact incomplete generated file; no recursive move/delete.
                if not saved.resolve().is_relative_to((ROOT / "local").resolve()):
                    raise ValueError("Đường dẫn bảo toàn nằm ngoài local")
                output.rename(saved)
            temp.rename(output)
            restored += 1
            if restored % 200 == 0:
                print(f"Đã khôi phục {restored} file, tái dùng {reused} file khớp CRC.", flush=True)
        del password
        print(f"Giải nén xong: {restored} file khôi phục, {reused} file tái dùng đúng CRC.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--archive", type=Path, help="Giải nén mới, hỏi mật khẩu kín; không ghi đè")
    parser.add_argument("--resume", action="store_true", help="Tái dùng file khớp CRC, bảo toàn file dở trong local trước khôi phục")
    parser.add_argument("--receipt", type=Path, default=ROOT / "local/evidence/phase1/data_vf.json")
    args = parser.parse_args()
    try:
        data = args.data.resolve()
        if args.archive:
            data.parent.mkdir(parents=True, exist_ok=True)
            extract(args.archive.resolve(), data, args.resume)
        result, hashes = validate(data)
        receipt = dict(utc=datetime.now(timezone.utc).isoformat(), data=str(data), structure_valid=True,
                       day24_revision_confirmed=False, sequences=result,
                       files_sha256=hashes, archive_sha256=sha256(args.archive) if args.archive else None)
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        print("VALID: 300 BIN, 2100 ảnh, 35 calibration. Chưa xác nhận revision đề Day24.")
        print("Receipt local:", args.receipt)
    except Exception as exc:
        error = dict(utc=datetime.now(timezone.utc).isoformat(), error_type=type(exc).__name__, detail=str(exc), structure_valid=False)
        error_path = ROOT / "local/evidence/phase1/data_vf_error.json"
        error_path.parent.mkdir(parents=True, exist_ok=True)
        error_path.write_text(json.dumps(error, ensure_ascii=False, indent=2), encoding="utf-8")
        parser.exit(2, f"STOP: {type(exc).__name__}: {exc}\nKhông xóa hoặc ghi đè dữ liệu đã giải nén.\n")


if __name__ == "__main__":
    main()
