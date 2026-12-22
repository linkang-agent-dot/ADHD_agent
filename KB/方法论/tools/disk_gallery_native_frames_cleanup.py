"""Remove only native cycle/frame_NNNNNN.png files bound to approved SS ZIP receipts.

Dry-run by default. Retains native JSON, diagnostic images, final media and
source inputs. No directory recursion for deletion, no junctions followed.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import stat
import time
from disk_gallery_raw_cleanup import OUT, ALLOWED, sha, read, free, inactive

PLAN = OUT / "specialist_native_frames_plan.json"
ROOTS = ALLOWED[:2]


def rootsafe(path):
    for p in [path, *path.parents]:
        if p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("reparse point: " + str(p))
    if not any(path.resolve().is_relative_to(r) for r in ROOTS):
        raise ValueError("outside exact SS roots")


def make_plan(receipt_path):
    receipt = read(receipt_path)
    rows, skipped = [], []
    for row in receipt["items"]:
        if row["result"] != "deleted":
            continue
        snapshot = Path(row["snapshot"])
        if sha(snapshot) != row["snapshot_sha256"]:
            raise ValueError("snapshot changed")
        record = next(r for r in read(snapshot)["records"] if str(r["id"]) == row["id"])
        native_job = record.get("source_native_job", "")
        if not re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{6}", native_job):
            skipped.append({"id": row["id"], "reason": "no exact native job"})
            continue
        for root in ROOTS:
            frames = root / "原生作业" / native_job / "out" / row["id"] / "cycle" / "frames"
            if not frames.is_dir():
                continue
            rootsafe(frames)
            inactive(frames / "unused")
            files = []
            for p in sorted(frames.iterdir()):
                if not p.is_file() or not re.fullmatch(r"frame_\d{6}\.png", p.name):
                    continue
                s = p.lstat()
                if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    raise ValueError("frame is a reparse point")
                files.append({"path": str(p), "bytes": s.st_size, "inode": s.st_ino,
                              "mtime_ns": s.st_mtime_ns, "sha256": sha(p)})
            if files:
                rows.append({"id": row["id"], "native_job": native_job, "frames_dir": str(frames),
                             "snapshot": row["snapshot"], "snapshot_sha256": row["snapshot_sha256"],
                             "retained_media": row["retained_media"], "files": files})
    plan = {"at": dt.datetime.now().astimezone().isoformat(), "authorization_receipt": str(receipt_path),
            "authorization_receipt_sha256": sha(receipt_path), "items": rows, "skipped": skipped}
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"plan": str(PLAN), "groups": len(rows),
                      "files": sum(len(r["files"]) for r in rows),
                      "GiB": round(sum(f["bytes"] for r in rows for f in r["files"])/2**30, 4),
                      "skipped": skipped}, ensure_ascii=False))


def execute():
    data = read(PLAN)
    if sha(Path(data["authorization_receipt"])) != data["authorization_receipt_sha256"]:
        raise ValueError("authorization receipt changed")
    result = {"at": dt.datetime.now().astimezone().isoformat(), "before": free(),
              "plan_sha256": sha(PLAN), "groups": [], "deleted_files": 0, "released_bytes": 0}
    for row in data["items"]:
        item = {"id": row["id"], "native_job": row["native_job"], "deleted": 0}
        result["groups"].append(item)
        try:
            frames = Path(row["frames_dir"])
            rootsafe(frames)
            inactive(frames / "unused")
            if sha(Path(row["snapshot"])) != row["snapshot_sha256"]:
                raise ValueError("source snapshot changed")
            for m in row["retained_media"]:
                if sha(Path(m["path"])) != m["sha256"]:
                    raise ValueError("retained media changed")
            for f in row["files"]:
                p = Path(f["path"])
                if p.parent != frames or not re.fullmatch(r"frame_\d{6}\.png", p.name):
                    raise ValueError("unexpected frame path")
                s = p.lstat()
                if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    raise ValueError("frame is a reparse point")
                if (s.st_ino, s.st_size, s.st_mtime_ns) != (f["inode"], f["bytes"], f["mtime_ns"]) or sha(p) != f["sha256"]:
                    raise ValueError("frame changed")
                p.unlink()
                item["deleted"] += 1
                result["deleted_files"] += 1
                result["released_bytes"] += s.st_size if s.st_nlink == 1 else 0
            for m in row["retained_media"]:
                if sha(Path(m["path"])) != m["sha256"]:
                    raise ValueError("retained media post-check failed")
            item["result"] = "deleted"
        except Exception as e:
            item.update(result="skipped", error=str(e))
    result["after"] = free()
    output = OUT / ("specialist_native_frames_deleted_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S") + ".json")
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"receipt": str(output), "deleted_files": result["deleted_files"],
                      "released_GiB": round(result["released_bytes"]/2**30, 4), "free_GiB": result["after"]}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-zip-receipt", type=Path)
    ap.add_argument("--execute-plan", action="store_true")
    args = ap.parse_args()
    if args.execute_plan:
        execute()
    elif args.from_zip_receipt:
        make_plan(args.from_zip_receipt)
    else:
        ap.error("provide --from-zip-receipt or --execute-plan")
