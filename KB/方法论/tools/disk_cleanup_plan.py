"""Build a reviewable cleanup manifest from the read-only D/E audit.

Only identifies old reproducible exports, download caches and merged worktrees.
Does not delete anything. Run: python disk_cleanup_plan.py AUDIT_DIR INVENTORY
"""
import datetime as dt
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
out = Path(sys.argv[1])
audit = json.loads((out / "audit.json").read_text(encoding="utf-8"))
inventory = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
cutoff = time.time() - 72 * 3600
deletes, keeps = [], []


def meta(path):
    info = {"path": str(path), "bytes": 0, "files": 0, "latest_mtime": path.stat().st_mtime,
            "errors": [], "reparse": []}
    for root, dirs, files in os.walk(path, followlinks=False):
        for name in list(dirs) + files:
            p = Path(root, name)
            try:
                s = p.lstat()
                if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    info["reparse"].append(str(p))
                    if name in dirs:
                        dirs.remove(name)
                    continue
                info["latest_mtime"] = max(info["latest_mtime"], s.st_mtime)
                if p.is_file():
                    info["bytes"] += s.st_size
                    info["files"] += 1
            except OSError as e:
                info["errors"].append(str(e))
    return info


def add(path, category):
    path = Path(path)
    if not path.exists():
        return
    rec = meta(path)
    rec["category"] = category
    if rec["latest_mtime"] >= cutoff or rec["errors"] or rec["reparse"]:
        rec["reason"] = "recent write / inaccessible / reparse point"
        keeps.append(rec)
    else:
        deletes.append(rec)


for row in audit["official_export_candidates"]:
    add(row["path"], "reproducible_export")

# Find the same official output shape in E task folders, excluding all worktrees.
registered = [os.path.normcase(os.path.abspath(w["path"])) for w in audit["worktrees"]]
for task in audit["task_folders"]:
    p = Path(task["path"])
    if p.drive.lower() != "e:" or not p.name.lower().startswith(("x3", "fishing")):
        continue
    for root, dirs, files in os.walk(p, followlinks=False):
        current = Path(root)
        n = os.path.normcase(os.path.abspath(current))
        if n in registered or ".git" in dirs or ".git" in files:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if not Path(root, d).is_junction()]
        if {"data", "Proto", "ProtoGen", "python_pb"} <= set(dirs):
            # Exact generated-folder shape; no original source/backup directory.
            if current.name == "official_export" or "export" in current.name.lower():
                add(current, "reproducible_export")
                dirs[:] = []

local = Path(os.environ["LOCALAPPDATA"])
for rel in ("obsidian-updater", "tuanjiehub-updater", "unityhub-updater", "pip/Cache"):
    add(local / rel, "old_download_cache")
add(Path(os.environ["APPDATA"]) / "Code/CachedExtensionVSIXs", "old_download_cache")
log = Path("E:/C盘搬迁/AppData/LocalLow/Supreme/Goblin's Shop/log")
add(log, "old_game_logs")

worktrees = [w for w in audit["worktrees"] if w.get("candidate_pending_confirmation")]
plan = {"time": dt.datetime.now().astimezone().isoformat(), "delete_candidates": deletes,
        "worktree_candidates": worktrees, "kept_due_guards": keeps,
        "protected": ["all uncommitted worktrees", "original/baseline/restore backups", "screenshots/videos/reports/scripts",
                      "main repositories and their .git", "active Unity Library and uv cache", "simulator data and Docker disk"],
        "performed_deletions": 0}
(out / "cleanup-plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
lines = ["# 三盘清理清单 · 2026-11-16", "", "目标：释放可恢复的临时占用，保住代码、素材、还原备份与验收证据。", "",
         "D盘按既有授权已清过期拆帧6831份，逻辑1.07GiB；以下为待执行清单。", "",
         "## 拟删除（至少72小时无写入、无重解析点）", "", "|路径|GiB|类别|", "|---|---:|---|"]
for row in deletes:
    lines.append(f'|`{row["path"]}`|{row["bytes"] / 2**30:.3f}|{row["category"]}|')
lines += ["", "## 可移除工作树（保留分支及忽略文件备份）", "", "|路径|GiB|已进入远端主线|", "|---|---:|---|"]
for w in worktrees:
    lines.append(f'|`{w["path"]}`|{w["size"]["bytes"] / 2**30:.3f}|{", ".join(w["integrated_into"])}|')
lines += ["", "工作树执行前重复查占用、HEAD、状态、中间态、远端承接，并逐文件保全ignored内容；不删分支。", "",
          "## 保留", "", *["- " + x for x in plan["protected"]], "",
          "## 全部D/E分支目录核对", "", "|工作树|真实未提交文件|远端主线|处理|", "|---|---:|---|---|"]
for w in audit["worktrees"]:
    lines.append(f'|`{w["path"]}`|{len(w.get("real_status", []))}|{", ".join(w.get("integrated_into", [])) or "未证实"}|{"移除候选" if w.get("candidate_pending_confirmation") else "保留"}|')
lines += ["", "目录大小为逻辑值；忽略文件备份和硬链接可能减少实际释放量，以末盘空闲为准。", "",
          "Git LFS全引用预览耗时过长，已取消；本轮不执行LFS/Git历史回收。"]
(out / "清理清单.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
totals = {}
for row in deletes:
    key = (Path(row["path"]).drive, row["category"])
    totals[key] = totals.get(key, 0) + row["bytes"]
print(json.dumps({"totals": {"/".join(k): round(v / 2**30, 3) for k, v in totals.items()},
                  "worktrees_GiB": round(sum(w["size"]["bytes"] for w in worktrees) / 2**30, 3),
                  "report": str(out / "清理清单.md")}, ensure_ascii=False))
