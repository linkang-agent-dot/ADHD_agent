"""Fresh verification and handover summary; performs no cleanup."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import os
import shutil
import subprocess

OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")


def read(name):
    return json.loads((OUT / name).read_text(encoding="utf-8-sig"))


def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while b := f.read(4*1024*1024):
            h.update(b)
    return h.hexdigest()


first = read("ffmpeg_hardlinks_20261120_155612.json")
retry = read("ffmpeg_hardlinks_20261120_161542.json")
keeper = Path(next(x["path"] for x in first["items"] if x["status"] == "keeper"))
expected = next(x["sha256"] for x in first["items"] if x["status"] == "keeper")
assert digest(keeper) == expected
historical_ff_missing = [x["path"] for x in first["items"] if not Path(x["path"]).is_file()]
current_ff_same_inode = [x["path"] for x in first["items"] if Path(x["path"]).is_file() and os.path.samefile(keeper, x["path"])]
current_ff_other_inode = [x["path"] for x in first["items"] if Path(x["path"]).is_file() and not os.path.samefile(keeper, x["path"])]
assert all(digest(Path(p)) == expected for p in current_ff_other_inode)
executions = []
for p in [keeper, Path(retry["items"][-1]["path"])]:
    if not p.is_file():
        executions.append({"path": str(p), "status": "currently_absent_not_executed"})
        continue
    result = subprocess.run([str(p), "-version"], capture_output=True, encoding="utf-8", errors="replace",
                            timeout=20, creationflags=subprocess.CREATE_NO_WINDOW)
    assert result.returncode == 0
    executions.append({"path": str(p), "exit": result.returncode, "first_line": result.stdout.splitlines()[0]})
raw = read("specialist_gallery_raw_deleted_20261120_160249.json")
native = read("specialist_native_frames_deleted_20261120_161110.json")
assert all(x["result"] == "deleted" for x in raw["items"])
assert all(x["result"] == "deleted" for x in native["groups"])
historical_deleted_paths_now_present = []
for x in raw["items"]:
    if Path(x["resolved"]).exists():
        historical_deleted_paths_now_present.append(x["resolved"])
    for m in x["retained_media"]:
        assert digest(Path(m["path"])) == m["sha256"]
scan = read("specialist_initial_auto_scan_1556.json")
auto = [x for x in scan["candidates"] if x["tier"] == "auto"]
log = (OUT / "auto_log.txt").read_text(encoding="utf-8-sig")
assert "2026-11-20T15:56:00 execute items=63 bytes=5.17G done=63" in log
assert len(auto) == 63
released = sum(x["bytes"] for x in auto) + first["released_bytes"] + retry["released_bytes"] + raw["released_bytes"] + native["released_bytes"]
approved_records = {}
for name in ("approved_idle_group_1620_partial_1628.json", "approved_idle_group_1620_run.json"):
    p = OUT / name
    if p.is_file():
        for row in read(name)["items"]:
            if row["status"] in ("deleted", "deleted_except_backup"):
                approved_records[row["path"]] = row
current_protected_anomalies = []
resolved_known_changes = []
for row in approved_records.values():
    p = Path(row["path"])
    if row["status"] == "deleted":
        assert not p.exists(), str(p)
    else:
        current = [__import__("disk_specialist_approved_cleanup").sentinel(b) for b in row["unapproved_backup_dirs"]]
        if not p.is_dir() or row["backups_before"] != current:
            if str(p).lower() == r"D:\X3Runtime".lower() and not p.exists():
                resolved_known_changes.append({"path": str(p), "status": "closed",
                    "authority": "Leader dispatch 2026-11-20 17:59: Runtime is in approved group, remaining backup removal is known and closed; no attribution investigation.",
                    "additional_released_bytes_counted": 0})
                continue
            current_protected_anomalies.append({"path": str(p), "current_exists": p.is_dir(),
                "historical_backups": row["backups_before"], "current_backups": current,
                "note": "Historical execution retained these backups; current missing/changed state has unknown attribution. No extra released bytes counted."})
approved_bytes = sum(r["deleted_bytes"] for r in approved_records.values())
released += approved_bytes
cache_records, cache_evidence = {}, []
for p in sorted(OUT.glob("DCityFX_两个缓存_用户已批_*.json")):
    receipt = read(p.name)
    if receipt.get("protected_check") != "PASS":
        continue
    cache_evidence.append(p.name)
    for row in receipt["items"]:
        if row["status"] == "deleted":
            if Path(row["path"]).exists():
                historical_deleted_paths_now_present.append(row["path"])
            cache_records[row["path"]] = row
cache_bytes = sum(r["reclaimable_data_bytes"] for r in cache_records.values())
released += cache_bytes
tar_records, tar_evidence = {}, []
for p in sorted(OUT.glob("已批上传TAR62_*.json")):
    receipt = read(p.name)
    if receipt.get("protected_check") != "PASS":
        continue
    tar_evidence.append(p.name)
    for row in receipt["items"]:
        if row["status"] == "deleted":
            assert not Path(row["path"]).exists()
            tar_records[row["path"]] = row
    for path, expected_sha in receipt["other8_sha256"].items():
        assert digest(Path(path)) == expected_sha
tar_bytes = sum(r["released_data_bytes"] for r in tar_records.values())
released += tar_bytes
build_cache_records, build_cache_evidence = [], []
build_cache_folder = Path(r"D:\CodexEvidence\DiskCleanup_01a1f7eb")
for p in sorted(build_cache_folder.glob("渲染已结束Unity缓存_*.json")):
    record = json.loads(p.read_text(encoding="utf-8-sig"))
    if not record.get("execute") or not record.get("finished"):
        continue
    build_cache_evidence.append(str(p))
    for row in record["items"]:
        if row["status"] == "deleted" and row.get("source_preserved") == "PASS":
            build_cache_records.append({"path": row["path"], "bytes": row["reclaimable_data_bytes"],
                "source_preserved": row["source_preserved"], "evidence": str(p),
                "currently_absent": not Path(row["path"]).exists()})
build_cache_bytes = sum(row["bytes"] for row in build_cache_records)
released += build_cache_bytes
render_moves, render_move_evidence = [], []
for p in sorted(build_cache_folder.glob("D闲置目录迁E_*.json")):
    record = json.loads(p.read_text(encoding="utf-8-sig"))
    if not record.get("execute") or not record.get("finished"):
        continue
    render_move_evidence.append(str(p))
    for row in record["items"]:
        if row["status"] == "migrated":
            render_moves.append({"source": row["source"], "destination": row["destination"],
                "D_freed_estimate": row["reclaimable_D_bytes"], "E_used_estimate": row["unique_bytes"],
                "manifest": row["manifest"], "SHA256": row["all_unique_file_SHA256"],
                "current_D_alias_target": str(Path(row["source"]).resolve())})
archive_records, archive_evidence, archive_latest_status = {}, [], {}
for p in sorted(OUT.glob("已批恢复与会话归档_*.json")):
    record = read(p.name)
    if not record.get("execute") or record.get("protected_check") != "PASS":
        continue
    archive_evidence.append(p.name)
    for row in record["items"]:
        archive_latest_status[row["path"]] = row["status"]
        if row["status"] == "deleted":
            archive_records[row["path"]] = row
archive_bytes = sum(row["reclaimable_data_bytes"] for row in archive_records.values())
released += archive_bytes
emergency_raw, emergency_ff = [], []
raw_prefixes = ("紧急原帧_LWLight_", "紧急原帧_SSBack_", "紧急原帧_SSCity_", "紧急原帧_SS_", "紧急原帧_LWFront_", "紧急原帧_LWFrontTransfer_", "紧急原帧_LWNova_")
for p in sorted(p for p in OUT.glob("紧急原帧_*.json") if p.name.startswith(raw_prefixes)):
    record = read(p.name)
    if isinstance(record, dict) and record.get("execute") and record.get("protected_check") == "PASS":
        emergency_raw.append({"evidence": p.name, "root": record["root"],
                              "deleted": record["deleted_count"], "bytes": record["released_data_bytes"]})
for p in sorted(OUT.glob("ffmpeg_hardlinks_20261120_*.json")):
    if p.name < "ffmpeg_hardlinks_20261120_173018.json":
        continue
    record = read(p.name)
    if record.get("execute") and record.get("verified"):
        emergency_ff.append({"evidence": p.name, "bytes": record["released_bytes"]})
recovery = read("ffmpeg_retry_174515_补证.json")
assert recovery["samefile"] and recovery["recovery_is_not_a_new_mutation"]
emergency_ff.append({"evidence": "ffmpeg_retry_174515_补证.json", "bytes": recovery["released_bytes"],
                     "basis": recovery["released_bytes_basis"]})
emergency_bytes = sum(r["bytes"] for r in emergency_raw + emergency_ff)
released += emergency_bytes
current_raw, current_extras = [], []
for p in sorted(p for p in build_cache_folder.glob("紧急原帧_*20261121*.json") if p.name.startswith(raw_prefixes)):
    record = json.loads(p.read_text(encoding="utf-8-sig"))
    if record.get("execute") and record.get("protected_check") == "PASS" and record.get("authority") == "11-21 03:55已批E紧急清理":
        current_raw.append({"evidence": str(p), "root": record["root"],
                            "deleted": record["deleted_count"], "bytes": record["released_data_bytes"]})
alias_receipt = build_cache_folder / "E同SHA已上线原帧ZIP副本_20261121.json"
if alias_receipt.is_file():
    record = json.loads(alias_receipt.read_text(encoding="utf-8-sig"))
    assert all(row["status"] == "deleted" for row in record["items"])
    current_extras.append({"evidence": str(alias_receipt), "kind": "same-ID-and-full-SHA archive copies",
                           "deleted": len(record["items"]), "bytes": record["released_bytes"]})
for p in sorted(build_cache_folder.glob("LW已上线重复工具硬链_20261121*.json")):
    record = json.loads(p.read_text(encoding="utf-8-sig"))
    if record.get("verified") and record.get("outside_selected_tool_metadata") == "PASS":
        current_extras.append({"evidence": str(p), "kind": "duplicate ffmpeg hardlinks",
                               "linked": len(record["items"]), "bytes": record["released_bytes"]})
current_bytes = sum(row["bytes"] for row in current_raw + current_extras)
released += current_bytes
d_priority = []
for p in sorted(build_cache_folder.glob("紧急原帧_*_20261121_092920_239110_46432.json")):
    if p.name.startswith(("紧急原帧_保留_", "紧急原帧_上线索引_")):
        continue
    record = json.loads(p.read_text(encoding="utf-8-sig"))
    if record.get("execute") and record.get("protected_check") == "PASS":
        d_priority.append({"evidence": str(p), "kind": "exact published native frames", "deleted": record["deleted_count"], "bytes": record["released_data_bytes"]})
for pattern, check, kind in (("D收口渲染重复工具_*.json", "verified", "ended-render tool hardlinks"),
                              ("D已上线原帧_编码副本执行_*.json", "outside_selected", "exact NTFS frame copies")):
    for p in sorted(build_cache_folder.glob(pattern)):
        record = json.loads(p.read_text(encoding="utf-8-sig"))
        if record.get("execute") and record.get(check) in (True, "PASS"):
            d_priority.append({"evidence": str(p), "kind": kind, "paths": len(record["items"]), "bytes": record["released_bytes"]})
d_priority_bytes = sum(row["bytes"] for row in d_priority)
released += d_priority_bytes
repair_path = build_cache_folder / "空间修复最终核验_20261123.json"
repair = json.loads(repair_path.read_text(encoding="utf-8-sig")) if repair_path.is_file() else None
if repair:
    released += repair["obsolete_temp_deleted_data_bytes_estimate"] + sum(row["bytes"] for row in repair["online_raw"])
summary = {"at": dt.datetime.now().astimezone().isoformat(),
           "session": "01a1f7eb-1d55-7731-937f-cadfe60351f4",
           "released_bytes": released, "released_GiB": round(released/2**30, 4),
           "D_priority_20261121_0924": {"released_bytes": d_priority_bytes, "released_GiB": round(d_priority_bytes/2**30,4), "evidence": d_priority, "D_target_GiB": 7, "pending_candidates": str(build_cache_folder / "D优先清理_20261121_0924_最终回报.json")},
           "emergency_20261121_0355": {"released_bytes": current_bytes,
                "released_GiB": round(current_bytes/2**30, 4),
                "raw_files_deleted": sum(row["deleted"] for row in current_raw) + sum(row.get("deleted", 0) for row in current_extras),
                "raw": current_raw, "extra": current_extras,
                "E_target_GiB": 10, "unpublished_or_unbound_ZIP_retained_GiB": 1.877016,
                "reverse_move_plan": str(build_cache_folder / "E目标10GiB_旧录屏反向迁移_待批精确计划_20261121.json"),
                "reverse_move_status": "Not executed; superseded by09:24 D-priority instruction, current D headroom insufficient"},
           "historical_deleted_paths_now_present": historical_deleted_paths_now_present,
           "idle_render_moves_2243": {"evidence": render_move_evidence, "items": render_moves,
                "D_residency_freed_GiB_estimate": round(sum(r["D_freed_estimate"] for r in render_moves)/2**30,4),
                "E_used_GiB_estimate": round(sum(r["E_used_estimate"] for r in render_moves)/2**30,4),
                "included_in_global_deleted_bytes": False},
           "finished_Unity_build_caches_2008": {"deleted": len(build_cache_records),
                "released_GiB": round(build_cache_bytes/2**30, 4), "evidence": build_cache_evidence,
                "released_GiB_by_drive": {d: round(sum(r["bytes"] for r in build_cache_records if r["path"].startswith(d+":"))/2**30,4) for d in "DE"},
                "items": build_cache_records},
           "approved_archive_recovery": {"paths_deleted": list(archive_records),
                "released_GiB": round(archive_bytes/2**30, 4), "evidence": archive_evidence,
                "latest_status": archive_latest_status,
                "current_absent": {p: not Path(p).exists() for p in archive_latest_status},
                "attribution_note": "Leader18:57 confirmed both roots deleted directly by leader. This specialist deletion log empty, own reclaimed bytes0; separate absent/PASS receipt closes scope.",
                "old_dispatch_status": "22:40 dispatch void; execution canceled, no further deletion",
                "scope": "Only18:47 exact two roots; Nov5 rollback roots remain protected"},
           "current_protected_anomalies": current_protected_anomalies,
           "resolved_known_changes": resolved_known_changes,
           "C_incident_resolution": {"authority": "Leader dispatch 2026-11-20 18:46",
                "root_cause": "KB auto-sync added gallery GIF/MP4 into C:/ADHD_agent/.git",
                "leader_actions": "Sync scheduled task stopped; about7GiB orphan objects removed",
                "uv_cache_decision": "DO_NOT_CLEAN; previous approval request canceled",
                "released_by_this_specialist": 0},
           "emergency_1720": {"released_GiB": round(emergency_bytes/2**30, 4),
                               "raw_files_deleted": sum(r["deleted"] for r in emergency_raw),
                               "raw": emergency_raw, "ffmpeg": emergency_ff,
                               "ambiguous_retained": "17时20紧急清理_未处理原帧清单.json",
                               "note": "17:50 D10.052/E15.460 GiB reached targets; concurrent writes subsequently reduced free space"},
           "uploaded_tar_archives": {"deleted": len(tar_records), "released_GiB": round(tar_bytes/2**30, 4),
                                     "evidence": tar_evidence, "other8_sha256": "PASS"},
           "D_city_fx_caches": {"paths": len(cache_records), "released_GiB": round(cache_bytes/2**30, 4),
                                "evidence": cache_evidence, "raw_frames_deleted": 0},
           "approved_idle_group": {"paths": len(approved_records), "released_GiB": round(approved_bytes/2**30, 4),
                                   "released_GiB_by_drive": {d: round(sum(r["deleted_bytes"] for p,r in approved_records.items() if p.startswith(d+":"))/2**30,4) for d in "DE"},
                                   "evidence": ["approved_idle_group_1620_partial_1628.json", "approved_idle_group_1620_run.json"]},
           "auto_items": 63, "auto_evidence": ["auto_log.txt", "specialist_initial_auto_scan_1556.json"],
           "auto_latest_note": "auto_run_latest was refreshed by scheduled guard; initial run is evidenced by append-only log and original scan, not current latest",
           "ffmpeg_paths_verified_same_inode": len(current_ff_same_inode), "ffmpeg_shared_sha256": expected,
           "ffmpeg_historical_verified_paths": len(first["items"]),
           "ffmpeg_historical_paths_currently_missing": historical_ff_missing,
           "ffmpeg_current_other_inode_same_SHA": current_ff_other_inode,
           "ffmpeg_missing_attribution": "Later state only; no additional specialist reclaimed bytes inferred, no source restoration requested",
           "ffmpeg_execution_checks": executions, "deleted_raw_zips": len(raw["items"]),
           "deleted_native_pngs": native["deleted_files"], "retained_media_sha256": "PASS",
           "free_GiB": {d: round(shutil.disk_usage(d+":\\").free/2**30, 4) for d in "CDE"},
           "targets_GiB": {"C": 5, "D": 10, "E": 15},
           "guard": {"task": "CodexDiskCleanupSpecialist_01a1f7eb", "interval_minutes": 30,
                     "first_real_run": "2026-11-20T16:02:02+08:00", "first_exit": 0,
                     "note": "Preapproved auto-tier plus20:08 finished Unity cache-only helper, D thenE when low; project processes absent, idle>=30min, cache-external source checked. No raw/worktree/LFS/main repo deletion"},
           "pending": "Authorized groups processed; ambiguous raw versions/recent jobs and other unapproved worktrees/archives remain excluded. Runtime removal closed per leader 17:59, no further attribution work. D/E targets subject to concurrent writes; 30-minute guard continues."}
summary["below_target"] = [d for d, n in summary["targets_GiB"].items() if summary["free_GiB"][d] < n]
if repair:
    summary["space_repair_20261123"] = {"evidence": str(repair_path), "emergency_floor_GiB": 5,
        "all_three_above5_at_verification": repair["all_three_above5"], "relocated_files": repair["relocated_files"],
        "aliases": len(repair["relocations"]), "compression_post_SHA": "PASS",
        "moves_and_compression_included_in_deleted_bytes": False}
    summary["pending"] = "11-23 user space repair verified: all three above5GiB at final check; originals retained with8 junction aliases, cold text compressed with SHA verified. Longer-term D10/E15 soft targets remain; 30-minute guard continues. No uv/main repo/worktree/live DB touched."
(OUT / "specialist_summary_01a1f7eb.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: summary[k] for k in ("at", "session", "released_GiB", "free_GiB", "below_target")}, ensure_ascii=False))
