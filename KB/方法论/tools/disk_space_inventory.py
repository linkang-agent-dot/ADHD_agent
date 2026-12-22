r"""Read-only per-drive inventory; skip reparse points, report logical bytes.

Usage: python disk_space_inventory.py --output report.json C:\ D:\ E:\
Never deletes files. Directory figures may overlap due to hard links.
"""
import argparse
import concurrent.futures
import datetime
import heapq
import json
import os
from pathlib import Path
import shutil
import stat
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def scan_drive(root):
    summaries, large, errors, skipped = [], [], [], []

    def walk(path, depth):
        total = count = 0
        latest = 0
        try:
            with os.scandir(path) as entries:
                for entry in entries:
                    try:
                        info = entry.stat(follow_symlinks=False)
                        if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            skipped.append(entry.path)
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            b, n, t = walk(entry.path, depth + 1)
                            total += b
                            count += n
                            latest = max(latest, t)
                        else:
                            total += info.st_size
                            count += 1
                            latest = max(latest, info.st_mtime)
                            item = (info.st_size, entry.path)
                            if len(large) < 25:
                                heapq.heappush(large, item)
                            elif item > large[0]:
                                heapq.heapreplace(large, item)
                    except OSError as exc:
                        errors.append([entry.path, str(exc)])
        except OSError as exc:
            errors.append([path, str(exc)])
        if depth <= 3:
            summaries.append({"path": path, "depth": depth, "bytes": total,
                              "files": count, "latest_mtime": latest})
        if depth == 1:
            print(json.dumps({"path": path, "GiB": round(total / 2**30, 2)}, ensure_ascii=False), flush=True)
        return total, count, latest

    before = shutil.disk_usage(root)._asdict()
    walk(root, 0)
    return {"root": root, "disk_before": before, "disk_after": shutil.disk_usage(root)._asdict(),
            "directories": sorted(summaries, key=lambda x: -x["bytes"]),
            "largest_files": [{"bytes": b, "path": p} for b, p in sorted(large, reverse=True)],
            "error_count": len(errors), "error_examples": errors[:30],
            "skipped_reparse_points": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("roots", nargs="+")
    args = parser.parse_args()
    report = {"started": datetime.datetime.now().astimezone().isoformat(), "drives": []}
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(scan_drive, root) for root in args.roots]
        for future in concurrent.futures.as_completed(futures):
            report["drives"].append(future.result())
            Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("REPORT=" + args.output)


if __name__ == "__main__":
    main()
