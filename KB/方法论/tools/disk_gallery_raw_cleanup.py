"""Plan/execute only original_frames ZIPs from exact approved online SS manifests.

Authorization: 20261120_1600_新Codex_磁盘清理专员.md, second priority.
Never infer approval from an ID on a different version. Verify the frozen
manifest, approval key, and online receipt together, then retain every final
GIF/MP4/JSON/host/source file. Dry-run is the default; execute consumes its plan.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import os
import re
import shutil
import stat
import time

BASE = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产")
OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
NIGHT = Path(r"C:\ADHD_agent\CodexDispatch\reports\01a1ef08-691e-78f2-a20e-5c4421016f27.md")
ALLOWED = [Path(r"E:\CompetitorRender\SSCity_01a1f316_20261120"),
           Path(r"E:\CompetitorRender\SSBack_01a1f32a_20261120"),
           Path(r"E:\CompetitorRender\SS_01a1f6a7_20261120"),
           Path(r"D:\gamelab_cache\SSBack_01a1f32a_outputs_20261120")]
PLAN = OUT / "specialist_gallery_raw_plan.json"


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while b := f.read(4 * 1024 * 1024):
            h.update(b)
    return h.hexdigest()


def free():
    return {d: round(shutil.disk_usage(d + ":\\").free / 2**30, 4) for d in "CDE"}


def validate_path(p, asset_id):
    if p.name != "native_frames.zip" or p.parent.name != asset_id:
        raise ValueError("unexpected raw filename/id")
    resolved = p.resolve(strict=True)
    if not any(resolved.is_relative_to(r) for r in ALLOWED):
        raise ValueError("outside exact allowed SS output roots")
    if p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("ZIP itself is a reparse point")
    return resolved


def inactive(p):
    # Refuse an item directory touched in the last 30 minutes, or any links
    # inside it. No recursive delete is ever used.
    for base, dirs, files in os.walk(p.parent, followlinks=False):
        for n in dirs + files:
            q = Path(base) / n
            s = q.lstat()
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError("linked item child")
            if q.is_file() and time.time() - s.st_mtime < 1800:
                raise ValueError("recent item write")


def plan():
    night = NIGHT.read_text(encoding="utf-8-sig")
    approved_lines = [l for l in night.splitlines() if "[完成]" in l and "已接库上线" in l]
    rows, skipped, seen = [], [], set()
    for receipt_path in BASE.glob("SS*线上交付*20261120.json"):
        if not any(receipt_path.name in l for l in approved_lines):
            continue
        try:
            receipt = read(receipt_path)
            if receipt.get("result") != "PASS":
                continue
            scope_path = Path(receipt["approved_scope"])
            scope = read(scope_path)
            snapshot = Path(scope["source_manifest_snapshot"])
            snapshot_sha = scope["source_manifest_snapshot_SHA"].lower()
            if sha(snapshot) != snapshot_sha:
                raise ValueError("snapshot SHA mismatch")
            keys = set(receipt["keys"]) & set(scope["approved_keys"])
            manifest = read(snapshot)
            for record in manifest["records"]:
                asset_id = str(record["id"])
                key = record.get("key", "State_of_Survival-skin-" + asset_id)
                if key not in keys:
                    continue
                raw = record["original_frames"]
                p = Path(raw["path"])
                if not p.is_file():
                    continue
                try:
                    resolved = validate_path(p, asset_id)
                    if str(resolved).lower() in seen:
                        continue
                    inactive(resolved)
                    if p.stat().st_size != raw["bytes"] or sha(p) != raw["sha256"]:
                        raise ValueError("raw ZIP size/SHA mismatch")
                    final_files = []
                    for kind in ("cover", "detail", "mp4"):
                        media = record[kind]
                        q = Path(media["path"])
                        if not q.is_file() or sha(q) != media["sha256"]:
                            raise ValueError("retained " + kind + " mismatch")
                        final_files.append({"path": str(q), "sha256": media["sha256"]})
                    s = resolved.stat()
                    rows.append({"id": asset_id, "key": key, "path": str(p),
                                 "resolved": str(resolved), "bytes": s.st_size,
                                 "inode": s.st_ino, "mtime_ns": s.st_mtime_ns,
                                 "sha256": raw["sha256"], "receipt": str(receipt_path),
                                 "receipt_sha256": sha(receipt_path),
                                 "scope": str(scope_path), "scope_sha256": sha(scope_path),
                                 "snapshot": str(snapshot), "snapshot_sha256": snapshot_sha,
                                 "retained_media": final_files})
                    seen.add(str(resolved).lower())
                except Exception as e:
                    skipped.append({"path": str(p), "reason": str(e)})
        except Exception as e:
            skipped.append({"receipt": str(receipt_path), "reason": str(e)})
    result = {"at": dt.datetime.now().astimezone().isoformat(), "before": free(),
              "night_report": str(NIGHT), "items": rows, "skipped": skipped}
    PLAN.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"plan": str(PLAN), "items": len(rows), "GiB": round(sum(x["bytes"] for x in rows)/2**30, 4),
                      "by_drive": {d: round(sum(x["bytes"] for x in rows if x["resolved"].startswith(d + ":"))/2**30, 4) for d in "DE"},
                      "skipped": skipped[:10]}, ensure_ascii=False))


def execute():
    data = read(PLAN)
    result = {"at": dt.datetime.now().astimezone().isoformat(), "plan_sha256": sha(PLAN),
              "before": free(), "items": [], "released_bytes": 0}
    for row in data["items"]:
        item = dict(row)
        result["items"].append(item)
        try:
            p = Path(row["path"])
            if not p.exists():
                item["result"] = "already_absent"
                continue
            resolved = validate_path(p, row["id"])
            if str(resolved) != row["resolved"]:
                raise ValueError("resolved path changed")
            inactive(resolved)
            s = resolved.stat()
            if (s.st_ino, s.st_size, s.st_mtime_ns) != (row["inode"], row["bytes"], row["mtime_ns"]):
                raise ValueError("file changed since plan")
            for field in ("receipt", "scope", "snapshot"):
                if sha(Path(row[field])) != row[field + "_sha256"]:
                    raise ValueError(field + " changed")
            for media in row["retained_media"]:
                if sha(Path(media["path"])) != media["sha256"]:
                    raise ValueError("retained final media changed")
            if sha(resolved) != row["sha256"]:
                raise ValueError("raw changed")
            resolved.unlink()  # one exact approved raw ZIP, never a directory
            item["result"] = "deleted"
            item["released_bytes"] = s.st_size if s.st_nlink == 1 else 0
            result["released_bytes"] += item["released_bytes"]
            for media in row["retained_media"]:
                if sha(Path(media["path"])) != media["sha256"]:
                    raise RuntimeError("post-delete retained final media mismatch")
        except Exception as e:
            item.update(result="skipped", reason=str(e))
    result["after"] = free()
    output = OUT / ("specialist_gallery_raw_deleted_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S") + ".json")
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"receipt": str(output), "deleted": sum(x["result"] == "deleted" for x in result["items"]),
                      "released_GiB": round(result["released_bytes"]/2**30, 4), "free_GiB": result["after"]}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute-plan", action="store_true")
    a = ap.parse_args()
    execute() if a.execute_plan else plan()
