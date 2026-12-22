"""Read-only audit of the D-city-FX E-drive cleanup handoff; never deletes."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
from collections import Counter
import disk_cleanup as engine

OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
HANDOFF = Path(r"D:\CompetitorRender\DCityFX_01a1f788_20261120\交磁盘清理窗_20261120_163557\handoff.json")
BASE = Path(r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产")
NIGHT = Path(r"C:\ADHD_agent\CodexDispatch\reports\01a1ef08-691e-78f2-a20e-5c4421016f27.md")


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def census(root):
    rows, reparse, errors = [], [], []
    stack = [root]
    while stack:
        base = stack.pop()
        try:
            with os.scandir(base) as entries:
                for e in entries:
                    s = e.stat(follow_symlinks=False)
                    if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        reparse.append(e.path)
                    elif e.is_dir(follow_symlinks=False):
                        stack.append(Path(e.path))
                    else:
                        # On Windows DirEntry's cached stat can report inode,
                        # device and nlink as zero. Query the file itself for
                        # NTFS identity before deduplicating storage estimates.
                        s = Path(e.path).lstat()
                        if not s.st_ino or not s.st_nlink:
                            raise RuntimeError("NTFS identity unavailable: " + e.path)
                        rows.append({"path": e.path, "device": s.st_dev, "inode": s.st_ino,
                                     "nlink": s.st_nlink, "bytes": s.st_size, "mtime": s.st_mtime})
        except OSError as e:
            errors.append(str(e))
    return rows, reparse, errors


def measure(rows):
    ids = {(r["device"], r["inode"]): r for r in rows}
    refs = Counter((r["device"], r["inode"]) for r in rows)
    return {"files": len(rows), "logical_bytes": sum(r["bytes"] for r in rows),
            "unique_data_bytes": sum(r["bytes"] for r in ids.values()),
            "reclaimable_data_bytes": sum(r["bytes"] for k, r in ids.items() if refs[k] == r["nlink"]),
            "shared_outside_candidate_inodes": sum(refs[k] < r["nlink"] for k, r in ids.items()),
            "newest_local": dt.datetime.fromtimestamp(max((r["mtime"] for r in rows), default=0)).isoformat()}


h = read(HANDOFF)
root = Path(h["root"])
assert root == Path(r"E:\CompetitorRender\DCityFX_01a1f788_20261120")
assert not root.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
rows, links, errors = census(root)
rc, text, err = engine.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
    "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress"], timeout=45)
assert rc == 0, err
procs = json.loads(text)
if isinstance(procs, dict):
    procs = [procs]
occupied = [{"pid": p["ProcessId"], "name": p["Name"]} for p in procs
            if p["ProcessId"] != os.getpid() and engine.norm(root) in (p.get("CommandLine") or "").lower().replace("/", "\\")
            and (p.get("Name") or "").lower() not in ("powershell.exe", "pwsh.exe")]
approval_records, approval_proofs = {}, []
for name in h["approved_manifests"]:
    p = Path(name)
    m = read(p)
    assert m["leader_verdict"] == "APPROVED" and m["ready_for_gallery"] is True
    approval_records.update({str(r["id"]): r for r in m["records"]})
    approval_proofs.append({"path": name, "sha256": sha(p), "ids": m["ids"],
                            "gallery_live_verified": m.get("gallery_live_verified")})
assert set(approval_records) == set(h["approved_ids"])

cache_paths = [Path(c["path"]) for c in h["cache_candidates"]]
cache_rows = [r for r in rows if any(Path(r["path"]).is_relative_to(p) for p in cache_paths)]
caches = []
for c in h["cache_candidates"]:
    p = Path(c["path"])
    item = {"path": str(p), **measure([r for r in rows if Path(r["path"]).is_relative_to(p)]),
            "classification": "confirmation_required_outside_existing_approved_list"}
    item["reparse_points"] = [x for x in links if engine.inside(x, p)]
    caches.append(item)

# Look for a formal online delivery referencing these Last War IDs. Approval
# or an unrelated gallery-entry redesign is never treated as media publication.
potential_online = []
for p in BASE.glob("*线上交付_20261120.json"):
    try:
        data = read(p)
        if data.get("result") != "PASS":
            continue
        for key in data.get("keys", []):
            if key.lower().startswith("last_war-") and key.rsplit("-", 1)[-1] in h["approved_ids"]:
                potential_online.append({"receipt": str(p), "key": key})
    except (ValueError, OSError, AttributeError):
        continue
raw = []
for c in h["conditional_raw_frame_candidates"]:
    p = Path(c["path"])
    record = approval_records[c["id"]]
    assert p.parents[3].name == record["job"]
    raw.append({"id": c["id"], "path": str(p), **measure([r for r in rows if Path(r["path"]).is_relative_to(p)]),
                "exact_approved_native_job": record["job"], "approved": True, "live_version_verified": False,
                "classification": "preserve_until_exact_online_media_SHA_verification"})
result = {"at": dt.datetime.now().astimezone().isoformat(), "readonly": True, "deleted_bytes": 0,
          "handoff": str(HANDOFF), "handoff_sha256": sha(HANDOFF), "root": str(root),
          "root_measure": measure(rows), "reparse_points": links, "inventory_errors": errors,
          "occupied_processes": occupied, "approved_ids": h["approved_ids"], "approval_proofs": approval_proofs,
          "cache_candidates": caches, "cache_combined": measure(cache_rows), "raw_frame_candidates": raw,
          "potential_online_receipts": potential_online, "night_report": str(NIGHT),
          "live_evidence_note": "No exact online media SHA verification completed; keep all four raw sequences. Most recent D-entry delivery records zero city_fx assets.",
          "preserve": h["preserve"], "already_deleted_receipt": h["already_deleted_receipt"],
          "free_GiB": {d: round(shutil.disk_usage(d+":\\").free/2**30, 4) for d in "CDE"}}
json_path = OUT / "DCityFX_1636_只读复核.json"
json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
lines = ["# D主城特效E盘候选复核（只读）", "",
         "需要leader拍板的是两个明确缓存目录是否新增批准；四组原帧继续等精确版本上线。", "",
         "本次删除0字节。对照现有自动缓存白名单及16:20批准目录组，两处工程缓存均不在范围；交接也明确不扩大授权。", "",
         "| 缓存路径 | 表观GiB | 唯一数据GiB | 删除全部候选后预计可回收数据GiB | 外部共享inode数 |", "|---|---:|---:|---:|---:|"]
for c in caches:
    lines.append(f'| `{c["path"]}` | {c["logical_bytes"]/2**30:.4f} | {c["unique_data_bytes"]/2**30:.4f} | {c["reclaimable_data_bytes"]/2**30:.4f} | {c["shared_outside_candidate_inodes"]} |')
lines += ["", f'两个缓存合并预计可回收数据{result["cache_combined"]["reclaimable_data_bytes"]/2**30:.4f}GiB；不含元数据，不按硬链接路径重复加总。实际回收仍须执行后测余量。', "",
          "LW12正式批准回执全部已核；40004/40006/40007/40009均与交接中的原生job匹配。未找到可独立确认该精确媒体版本已上线的证据，因此保留346张原帧及旁边JSON。", "",
          "既往120帧11.30MiB已删除，不列作待释放。所有GIF/MP4/封面PNG/原帧ZIP、JSON/接触表、原bundle/源闭包、native_immutable_objects及native_inputs、宿主源码/构建/APK/日志均保持。", "",
          "完整机器证据：DCityFX_1636_只读复核.json；批准后仍须重查占用、近期写入及junction。"]
(OUT / "DCityFX_1636_待批清单.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
print(json.dumps({"receipt": str(json_path), "approved_ids": len(approval_records), "cache_combined": result["cache_combined"],
                  "raw_frames": sum(c["files"] for c in raw), "potential_online_receipts": potential_online,
                  "occupied": occupied, "errors": errors, "free_GiB": result["free_GiB"]}, ensure_ascii=False))
