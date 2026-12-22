"""Deduplicate only the explicitly approved SS export ffmpeg binaries.

Default is dry-run. Keeps every original pathname and byte; skips recently
written jobs, junctions, and files that cannot be opened without other readers.
Receipts record SHA256, NTFS identities, and physical-byte estimates.
"""
import argparse
import ctypes
from ctypes import wintypes
import datetime as dt
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import stat
import sys
import time

ROOTS = [Path(r"E:\CompetitorRender\SSCity_01a1f316_20261120"),
         Path(r"E:\CompetitorRender\SSBack_01a1f32a_20261120")]
OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
REPARSE = stat.FILE_ATTRIBUTE_REPARSE_POINT
K = ctypes.WinDLL("kernel32", use_last_error=True)
K.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                         ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                         wintypes.HANDLE]
K.CreateFileW.restype = wintypes.HANDLE


def now():
    return dt.datetime.now().astimezone().isoformat()


def free():
    return {d: shutil.disk_usage(d + ":\\").free for d in "CDE"}


def no_links(p):
    for q in [p, *p.parents]:
        if q.lstat().st_file_attributes & REPARSE:
            raise RuntimeError("reparse point: " + str(q))
    if p.resolve() != p.absolute():
        raise RuntimeError("resolved path mismatch: " + str(p))


def newest(job):
    latest = 0
    stack = [job]
    while stack:
        with os.scandir(stack.pop()) as entries:
            for e in entries:
                s = e.stat(follow_symlinks=False)
                if s.st_file_attributes & REPARSE:
                    raise RuntimeError("job contains reparse point: " + e.path)
                if e.is_dir(follow_symlinks=False):
                    stack.append(e.path)
                else:
                    latest = max(latest, s.st_mtime)
    return latest


def locked(p, exclusive):
    # Deny writers. On targets also deny existing readers/active executables;
    # allow DELETE so the verified replacement can be installed atomically.
    h = K.CreateFileW(str(p), 0x80000000, 4 if exclusive else 5,
                      None, 3, 0x08000000, None)
    if h == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        K.CloseHandle(wintypes.HANDLE(h))
        raise
    return os.fdopen(fd, "rb")


def digest(f):
    h = hashlib.sha256()
    while b := f.read(4 * 1024 * 1024):
        h.update(b)
    return h.hexdigest()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--retry-receipt", type=Path, help="Only retry skipped paths with their original keeper")
    args = ap.parse_args()
    receipt = {"started": now(), "execute": args.execute, "before": free(),
               "roots": list(map(str, ROOTS)), "items": [], "released_bytes": 0}
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f") + "_" + str(os.getpid())
    output = OUT / ("ffmpeg_hardlinks_" + stamp + ".json")
    keepers = {}
    handles = []

    def save():
        receipt["observed"] = now()
        receipt["after"] = free()
        output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")

    try:
        paths = []
        for root in ROOTS:
            no_links(root)
            inputs = root / "导出输入"
            no_links(inputs)
            for job in sorted(inputs.iterdir()):
                p = job / "tools" / "ffmpeg.exe"
                if p.is_file():
                    paths.append(p)
        if args.retry_receipt:
            previous = json.loads(args.retry_receipt.read_text(encoding="utf-8"))
            selected = {r["path"] for r in previous["items"]
                        if r["status"] == "keeper" or r["status"].startswith("skip")}
            paths = [p for p in paths if str(p) in selected]
            receipt["retry_receipt"] = str(args.retry_receipt)
        receipt["discovered"] = len(paths)
        for p in paths:
            row = {"path": str(p)}
            receipt["items"].append(row)
            temporary = p.with_name("ffmpeg.exe.dedupe-" + stamp)
            try:
                no_links(p)
                row["job_newest"] = newest(p.parent.parent)
                # Always hash each discovered binary, including skipped jobs.
                with p.open("rb") as f:
                    row["sha256"] = digest(f)
                s = p.stat()
                row.update(bytes=s.st_size, old_inode=s.st_ino, old_nlink=s.st_nlink)
                if time.time() - row["job_newest"] < 1800:
                    row["status"] = "skip_recent_job"
                    continue
                key = (s.st_dev, s.st_size, row["sha256"])
                if key not in keepers:
                    f = locked(p, False)
                    if digest(f) != row["sha256"]:
                        f.close()
                        raise RuntimeError("keeper changed during scan")
                    keepers[key] = p
                    handles.append(f)
                    row["status"] = "keeper"
                    continue
                keeper = keepers[key]
                row["keeper"] = str(keeper)
                if os.path.samefile(p, keeper):
                    row["status"] = "already_linked"
                    continue
                if not args.execute:
                    row["status"] = "would_link"
                    continue
                # Recheck job activity immediately before changing its binary.
                if time.time() - newest(p.parent.parent) < 1800:
                    row["status"] = "skip_recent_job"
                    continue
                with locked(p, True) as f:
                    if digest(f) != row["sha256"]:
                        raise RuntimeError("target changed during scan")
                    s = p.stat()
                # Windows MoveFileEx refuses a destination with our read handle
                # still open, even with FILE_SHARE_DELETE. Close the probe first.
                # Active mapped executables still cause os.replace to fail safely.
                current = p.stat()
                if (current.st_ino, current.st_size, current.st_mtime_ns) != (s.st_ino, s.st_size, s.st_mtime_ns):
                    raise RuntimeError("target changed after occupancy probe")
                os.link(keeper, temporary)
                os.replace(temporary, p)
                if not os.path.samefile(p, keeper):
                    raise RuntimeError("hardlink identity mismatch")
                row.update(status="linked", new_inode=p.stat().st_ino)
                row["released_bytes"] = s.st_size if s.st_nlink == 1 else 0
                receipt["released_bytes"] += row["released_bytes"]
            except OSError as e:
                row.update(status="skip_locked_or_io", error=str(e))
            except Exception as e:
                row.update(status="skip_guard", error=str(e))
            finally:
                if temporary.exists():
                    temporary.unlink()  # only this invocation's uninstalled link
                save()
            print(p.parent.parent.name, row.get("status"), flush=True)
        for key, p in keepers.items():
            with p.open("rb") as f:
                if digest(f) != key[2]:
                    raise RuntimeError("final keeper SHA mismatch")
        receipt["verified"] = True
    finally:
        for f in handles:
            f.close()
        receipt["finished"] = now()
        save()
    counts = {}
    for row in receipt["items"]:
        k = row["status"]
        counts[k] = counts.get(k, 0) + 1
    print(json.dumps({"receipt": str(output), "counts": counts,
                      "released_GiB": round(receipt["released_bytes"] / 2**30, 3),
                      "free_GiB": {k: round(v / 2**30, 3) for k, v in free().items()}},
                     ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
