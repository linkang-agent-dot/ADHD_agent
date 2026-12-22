"""Execute only the fourteen explicitly approved 2026-11-20 idle folders.

Default is a fresh read-only plan; --execute repeats every guard before using
the established unlink-reparse-then-safe_delete implementation. This approval
does not include other backups, active folders, or genuine worktrees.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import stat
import time
import re
import psutil
import disk_cleanup as engine

OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
TARGETS = [
    r"D:\X3Media", r"D:\X3MergeAndRuntime_20261104",
    r"D:\X3Export\coupon-v2-20261117", r"D:\X3Export\coupon-list-20261117",
    r"D:\X3Export\slot-anchor-df-20261117", r"D:\X3Export\slot-r6-df-20261117",
    r"D:\X3AWM", r"D:\X3_v5_round5", r"D:\X3Runtime", r"D:\x3slot_r6", r"D:\x3coupon_icons",
    r"E:\X3FishingHitFeedback_20261117", r"E:\X3LocalRestart_20261116", r"E:\X3FishingHookFloat_20261117",
]
PROTECTED = [r"E:\x3-lfs-store", r"C:\x3-project", r"D:\CompetitorRender_fromE",
             r"D:\_claude_archive", r"D:\CodexEvidence\AutoCleanupRecovery", r"D:\x3wt_parked"]
PLAN = OUT / "approved_idle_group_1620_plan.json"


def free():
    return {d: round(shutil.disk_usage(d + ":\\").free / 2**30, 4) for d in "CDE"}


def processes():
    rc, out, err = engine.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
        "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,ExecutablePath,CommandLine | ConvertTo-Json -Compress"], timeout=45)
    if rc:
        raise RuntimeError("Process occupancy snapshot failed: " + err)
    raw = json.loads(out)
    if isinstance(raw, dict):
        raw = [raw]
    return [(r["ProcessId"], r.get("Name", ""), ((r.get("CommandLine") or "") + " " +
            (r.get("ExecutablePath") or "")).lower().replace("/", "\\"))
            for r in raw if r["ProcessId"] != os.getpid()]


def sentinel(p):
    q = Path(p)
    if not q.exists():
        return {"path": p, "exists": False}
    s = q.lstat()
    return {"path": p, "exists": True, "inode": s.st_ino, "reparse": bool(s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT),
            "link_target": os.readlink(q) if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT else None}


def inspect(p, procs):
    path = Path(p)
    # Check the lexical and resolved absolute target against the exact allowlist.
    if str(path.absolute()) not in TARGETS or path.anchor not in ("D:\\", "E:\\"):
        raise ValueError("not an exact approved absolute path")
    for ancestor in path.parents:
        if ancestor.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("ancestor junction: " + str(ancestor))
    row = {"path": p, "exists": path.exists(), "status": "absent"}
    if not path.exists():
        return row
    if path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return dict(row, status="skip_root_junction")
    if path.resolve() != path.absolute():
        raise ValueError("resolved absolute target differs")
    m = engine.walk_meta(p)
    if p == r"D:\X3MergeAndRuntime_20261104":
        # Only the six index files refreshed by our documented 16:23:56--
        # 16:24:01 git-status probe are ignored as activity. Every real file,
        # HEAD/reflog and index outside that exact observed interval still counts.
        lo = dt.datetime(2026, 11, 20, 16, 23, 50).timestamp()
        hi = dt.datetime(2026, 11, 20, 16, 24, 10).timestamp()
        probe_indexes = {path / n / "repo" / ".git" / "index" for n in
                         ("fixture", "fixture_v2", "fixture_v3", "fixture_v4", "fixture_v5", "fixture_v6")}
        latest, ignored = 0, []
        for base, dirs, files in os.walk(path, followlinks=False):
            dirs[:] = [d for d in dirs if not (Path(base) / d).lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT]
            for name in files:
                f = Path(base) / name
                s = f.lstat()
                if f in probe_indexes and lo <= s.st_mtime <= hi:
                    ignored.append(str(f))
                else:
                    latest = max(latest, s.st_mtime)
        m["newest"] = latest
        row["self_probe_index_only"] = ignored
    row.update(bytes=m["bytes"], files=m["files"], newest=m["newest"],
               newest_local=dt.datetime.fromtimestamp(m["newest"]).isoformat() if m["newest"] else None,
               reparse=m["reparse"], gits=m["gits"], errors=m["errors"], status="approved_ready")
    if m["errors"] or m["truncated"]:
        row["status"] = "skip_incomplete_inventory"
    if time.time() - m["newest"] < 1800:
        row["status"] = "skip_recent_write"
    occupied = [{"pid": pid, "name": name} for pid, name, text in procs if engine.norm(p) in text]
    row["occupied"] = occupied
    if occupied:
        row["status"] = "skip_occupied"
    # A stand-alone local fixture repo was explicitly listed for approval;
    # every other .git / worktree is still protected.
    gits = list(m["gits"])
    if (path / ".git").exists():
        gits.append(p)
    # Preflight verified all six local repos: no remotes, .git common-dir is
    # local, HEAD subject 'fixture base', four synthetic tracked sample files.
    # These are synthetic cleanup test fixtures inside the explicitly approved
    # process folder, not registered project worktrees or unpublished features.
    fixture_repos = {path / n / "repo" for n in ("fixture", "fixture_v2", "fixture_v3", "fixture_v4", "fixture_v5", "fixture_v6")}
    genuine = [g for g in gits if not (p == r"D:\X3MergeAndRuntime_20261104" and Path(g) in fixture_repos)]
    row["protected_git_roots"] = genuine
    if genuine:
        row["status"] = "skip_git_worktree"
    backups = []
    if p != r"D:\X3_v5_round5":
        stack = [path]
        while stack:
            with os.scandir(stack.pop()) as entries:
                for e in entries:
                    s = e.stat(follow_symlinks=False)
                    if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        continue
                    if e.is_dir(follow_symlinks=False):
                        if "backup" in e.name.lower() or "备份" in e.name:
                            backups.append(e.path)
                        else:
                            stack.append(Path(e.path))
    row["unapproved_backup_dirs"] = backups
    if backups and row["status"] == "approved_ready":
        row["status"] = "approved_partial_keep_backup"
    return row


def delete_except_backups(path, protected, R, log):
    for child in list(Path(path).iterdir()):
        if child in protected:
            log.append("preserve backup " + str(child))
        elif any(b.is_relative_to(child) for b in protected):
            delete_except_backups(child, protected, R, log)
        elif child.is_dir() or child.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            engine.safe_delete(str(child), R, log)
        else:
            engine.check_deletable(str(child), R)
            child.unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true")
    args = ap.parse_args()
    R = engine.load_rules(str(Path(__file__).with_name("disk_cleanup_specialist_rules.py")))
    procs = processes()
    result = {"at": dt.datetime.now().astimezone().isoformat(), "execute": args.execute,
              "authority": "LEADER_DISPATCH 2026-11-20 16:20 user-approved idle-directory group; X3_v5_round5 backup/orig explicitly included",
              "before": free(), "protected_before": [sentinel(p) for p in PROTECTED], "items": [], "log": []}
    worktrees_rc, worktrees_text, worktrees_err = engine.git(R.X3_REPO, "worktree", "list", "--porcelain")
    if worktrees_rc:
        raise RuntimeError("Cannot inspect registered worktrees: " + worktrees_err)
    registered = [engine.norm(l[9:]) for l in worktrees_text.splitlines() if l.startswith("worktree ")]
    for p in TARGETS:
        try:
            row = inspect(p, procs)
            if any(engine.inside(w, p) for w in registered):
                row["status"] = "skip_registered_worktree"
            result["items"].append(row)
            if args.execute and row["status"] in ("approved_ready", "approved_partial_keep_backup"):
                current = inspect(p, processes())
                if current["status"] != row["status"] or current["newest"] != row["newest"]:
                    row.update(status="skip_changed_after_preflight", recheck=current)
                    continue
                row["before_free"] = free()
                row["junction_targets_before"] = [sentinel(os.path.realpath(q)) for q in row["reparse"]]
                if row["unapproved_backup_dirs"]:
                    row["backups_before"] = [sentinel(b) for b in row["unapproved_backup_dirs"]]
                    delete_except_backups(Path(p), list(map(Path, row["unapproved_backup_dirs"])), R, result["log"])
                    assert row["backups_before"] == [sentinel(b) for b in row["unapproved_backup_dirs"]]
                    row["retained_bytes"] = engine.walk_meta(p)["bytes"]
                    row.update(status="deleted_except_backup", deleted_bytes=row["bytes"] - row["retained_bytes"])
                else:
                    engine.safe_delete(p, R, result["log"])
                    if Path(p).exists():
                        raise RuntimeError("target remains after deletion")
                    row.update(status="deleted", deleted_bytes=row["bytes"])
                row["after_free"] = free()
                for old in row["junction_targets_before"]:
                    if old["exists"] and sentinel(old["path"]) != old:
                        raise RuntimeError("junction target identity changed")
            print(json.dumps({k: row.get(k) for k in ("path", "status", "bytes", "newest_local", "reparse", "gits", "unapproved_backup_dirs", "occupied")}, ensure_ascii=False), flush=True)
        except Exception as e:
            result["items"].append({"path": p, "status": "error", "error": str(e)})
            print(p, str(e), flush=True)
        finally:
            result["after"] = free()
            target = OUT / ("approved_idle_group_1620_run.json" if args.execute else PLAN.name)
            target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    result["protected_after"] = [sentinel(p) for p in PROTECTED]
    assert result["protected_before"] == result["protected_after"]
    result["deleted_logical_GiB"] = round(sum(r.get("deleted_bytes", 0) for r in result["items"])/2**30, 4)
    result["after"] = free()
    result["net_free_change_GiB"] = {d: round(result["after"][d] - result["before"][d], 4) for d in "CDE"}
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"receipt": str(target), "deleted_logical_GiB": result["deleted_logical_GiB"], "free_GiB": result["after"],
                      "statuses": {s: sum(r["status"] == s for r in result["items"]) for s in {r["status"] for r in result["items"]}}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
