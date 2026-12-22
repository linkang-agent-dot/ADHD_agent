"""Deterministic three-drive cleanup. Default is preview; --execute is explicit.

Only old generated export trees and fixed download caches are deletable. Merged
worktrees go through the established backup-and-verify ordinary-removal helper.
No branch deletion, restore/reset, force removal, Git GC, LFS or service stopping.
"""
import argparse
import ctypes
import datetime as dt
import fnmatch
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
           GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20")
SIGNATURE = {"data", "Proto", "ProtoGen", "python_pb"}
PROTECTED = {".git", "original", "originals", "baseline", "branch-baseline", "backup", "backups",
             "server_bin_original", "client_protogen_original", "FINAL", "preserved-ignored"}


def norm(path):
    return os.path.normcase(os.path.abspath(path))


def inside(path, parent):
    p, r = norm(path), norm(parent)
    return p == r or p.startswith(r + os.sep)


def run(cmd, timeout=180):
    p = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", env=ENV, timeout=timeout,
                       creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    return {"rc": p.returncode, "out": p.stdout, "err": p.stderr}


def git(path, *args):
    return run(["git", "-c", "core.quotepath=false", "-C", str(path), *args])


def metadata(path):
    path = Path(path)
    result = {"path": str(path), "bytes": 0, "files": 0, "latest": 0, "unsafe": []}
    stack = [path]
    while stack:
        p = stack.pop()
        try:
            s = p.lstat()
            if p != path and p.is_dir() and p.name in PROTECTED:
                result["unsafe"].append("protected content: " + str(p))
                continue
            if getattr(s, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT or p.is_symlink():
                result["unsafe"].append(str(p))
                continue
            result["latest"] = max(result["latest"], s.st_mtime)
            if p.is_dir():
                with os.scandir(p) as entries:
                    stack.extend(Path(e.path) for e in entries)
            else:
                result["bytes"] += s.st_size
                result["files"] += 1
        except OSError as exc:
            result["unsafe"].append(str(exc))
    return result


def processes():
    r = run(["pwsh", "-NoProfile", "-NonInteractive", "-Command",
             "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine,ExecutablePath | ConvertTo-Json -Depth 3"])
    if r["rc"]:
        raise RuntimeError("Process query failed; keep all candidates")
    rows = json.loads(r["out"])
    return rows if isinstance(rows, list) else [rows]


def occupied(path, rows):
    needle = str(Path(path)).replace("\\", "/").lower().rstrip("/")
    return [{"pid": r["ProcessId"], "name": r["Name"]} for r in rows
            if needle in ((r.get("CommandLine") or "") + " " + (r.get("ExecutablePath") or "")).replace("\\", "/").lower()]


def registrations(repo):
    r = git(repo, "worktree", "list", "--porcelain")
    if r["rc"]:
        raise RuntimeError("Cannot read worktree registrations")
    return [dict(line.split(" ", 1) if " " in line else (line, True) for line in block.splitlines())
            for block in r["out"].strip().split("\n\n")]


def export_candidates(roots, registered):
    candidates = []
    for base in roots:
        if not base.is_dir() or base.is_symlink() or base.is_junction():
            continue
        for root, dirs, files in os.walk(base, followlinks=False):
            path = Path(root)
            if any(inside(path, w) for w in registered) or ".git" in dirs or ".git" in files:
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if d not in PROTECTED and not Path(root, d).is_junction()]
            if SIGNATURE <= set(dirs) and (path.name == "official_export" or "export" in path.name.lower()):
                candidates.append((path, base))
                dirs[:] = []
    return candidates


def validate_candidate(path, allowed_root, registered, rows, age_hours, expected=None, require_export=True):
    path, allowed_root = Path(path), Path(allowed_root)
    if not inside(path, allowed_root) or norm(path) == norm(path.anchor):
        return None, "outside allowlist"
    if norm(path.resolve(strict=True)) != norm(path.absolute()):
        return None, "redirected path"
    if any(inside(path, w) or inside(w, path) for w in registered):
        return None, "registered worktree overlap"
    if occupied(allowed_root, rows) or occupied(path, rows):
        return None, "running process references candidate"
    if require_export and not SIGNATURE <= {x.name for x in path.iterdir()}:
        return None, "generated output signature changed"
    m = metadata(path)
    if m["unsafe"] or m["latest"] > time.time() - age_hours * 3600:
        return None, "recent content / inaccessible / reparse point"
    if expected and any(m[k] != expected[k] for k in ("bytes", "files", "latest")):
        return None, "content changed since preview"
    return m, None


def cleanup_tree(path, allowed_root, registered, age_hours, execute=False, require_export=True):
    rows = processes()
    m, reason = validate_candidate(path, allowed_root, registered, rows, age_hours, require_export=require_export)
    if reason:
        return {"path": str(path), "status": "kept", "reason": reason}
    result = {**m, "status": "preview"}
    if not execute:
        return result
    # Repeat live guards immediately before the only recursive deletion.
    _, reason = validate_candidate(path, allowed_root, registered, processes(), age_hours, expected=m,
                                   require_export=require_export)
    if reason:
        return {**result, "status": "kept", "reason": reason}
    try:
        shutil.rmtree(path)
        result["status"] = "deleted" if not Path(path).exists() else "partial"
    except OSError as exc:
        result.update(status="partial", error=str(exc))
    return result


def usage(drives):
    return {d: {"free_gib": round(shutil.disk_usage(d + "/").free / 2**30, 3),
                "free_bytes": shutil.disk_usage(d + "/").free} for d in drives}


def worktree_cleanup(repo, records, selected_drives, policy, execute, stamp, force_selected=False):
    results = []
    if not selected_drives:
        return results
    remote = git(repo, "ls-remote", "--heads", "origin", *["refs/heads/" + b for b in ("dev", "dev_festival", "master", "qa")])
    if remote["rc"]:
        return [{"status": "kept", "reason": "Remote verification unavailable"}]
    heads = {ref.removeprefix("refs/heads/"): sha for sha, ref in (x.split() for x in remote["out"].splitlines())}
    current_processes = processes()
    for fields in records:
        p = Path(fields["worktree"])
        drive = p.drive.upper()
        if drive not in selected_drives or norm(p) == norm(repo) or fields.get("locked"):
            continue
        if not any(fnmatch.fnmatch(norm(p), norm(pat)) for pat in policy["worktree_patterns"]):
            continue
        if execute and not force_selected and shutil.disk_usage(drive + "/").free / 2**30 >= policy["drives"][drive]["target_gib"]:
            continue
        r = {"path": str(p), "status": "kept"}
        if not p.exists() or occupied(p, current_processes):
            r["reason"] = "missing or running process"; results.append(r); continue
        top = git(p, "rev-parse", "--show-toplevel")
        status = git(p, "status", "--porcelain=v1", "-uall")
        if top["rc"] or norm(top["out"].strip()) != norm(p) or status["rc"] or status["out"]:
            r["reason"] = "not fully clean (including local hooks)"; results.append(r); continue
        m = metadata(p)
        if m["unsafe"] or m["latest"] > time.time() - 86400:
            r["reason"] = "recent / inaccessible / reparse"; results.append(r); continue
        gd = git(p, "rev-parse", "--absolute-git-dir")
        if gd["rc"]:
            continue
        git_activity = [Path(gd["out"].strip()) / x for x in ("HEAD", "logs/HEAD")]
        if any(x.exists() and x.stat().st_mtime > time.time() - 86400 for x in git_activity):
            r["reason"] = "Git HEAD/reflog used within 24 hours"; results.append(r); continue
        if any((Path(gd["out"].strip()) / x).exists() for x in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "REBASE_HEAD", "rebase-merge", "rebase-apply", "sequencer", "index.lock")):
            r["reason"] = "Git operation in progress"; results.append(r); continue
        branch = next((b for b, sha in heads.items() if git(p, "merge-base", "--is-ancestor", fields["HEAD"], sha)["rc"] == 0), None)
        if not branch:
            r["reason"] = "not proven in current remote mainline"; results.append(r); continue
        r.update(status="preview", bytes=m["bytes"], remote_branch=branch)
        if execute:
            recovery = Path(policy["recovery_roots"][drive]) / stamp / p.name
            recovery.mkdir(parents=True, exist_ok=False)
            (recovery / "inventory.json").write_text(json.dumps({"roots": [str(repo)], "allowed_drives": [drive],
                "worktrees": [{"path": str(p), "head": fields["HEAD"], "branch": str(fields.get("branch", "")).removeprefix("refs/heads/"), "reasons": []}]}), encoding="utf-8")
            plan = {"path": str(p), "root": str(repo), "head": fields["HEAD"],
                    "branch": str(fields.get("branch", "")).removeprefix("refs/heads/"),
                    "remote_branch": branch, "remote_mode": "ancestor"}
            (recovery / "removal-plan.json").write_text(json.dumps(plan), encoding="utf-8")
            helper = run([sys.executable, "-X", "utf8", policy["removal_helper"], str(recovery), "--execute"], timeout=1200)
            r.update(status="removed" if helper["rc"] == 0 else "kept_or_partial", helper=helper, recovery=str(recovery))
        results.append(r)
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--policy", default=str(BASE / "disk_space_guard_policy.json"))
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--clean-approved", action="store_true", help="One-time approved export/cache cleanup even above thresholds")
    ap.add_argument("--skip-worktrees", action="store_true")
    args = ap.parse_args()
    policy = json.loads(Path(args.policy).read_text(encoding="utf-8"))
    # Kernel-owned mutex disappears when the process exits; no stale lock deletion.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    kernel.CreateMutexW.restype = ctypes.c_void_p
    mutex = kernel.CreateMutexW(None, False, "Local\\CodexThreeDriveSpaceGuard")
    if not mutex:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel.CloseHandle(mutex)
        print("SKIP: another three-drive cleanup is running"); return
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    output = Path(policy["report_root"])
    output.mkdir(parents=True, exist_ok=True)
    report = {"time": dt.datetime.now().astimezone().isoformat(), "execute": args.execute, "before": usage(policy["drives"]), "results": []}
    try:
        # Avoid racing legacy scheduled cleanup jobs during migration.
        records = registrations(Path(policy["repo"]))
        registered = [r["worktree"] for r in records]
        selected = [d for d, v in report["before"].items() if v["free_gib"] < policy["drives"][d]["trigger_gib"] or args.clean_approved]
        roots = []
        for parent, pattern in policy["export_parent_patterns"]:
            base = Path(parent)
            if base.is_dir():
                roots.extend(x for x in base.iterdir() if x.drive.upper() in selected and x.is_dir() and fnmatch.fnmatch(x.name, pattern))
        candidates = export_candidates(roots, registered)
        for p, allowed in candidates:
            d = p.drive.upper()
            if d not in selected:
                continue
            if args.execute and not args.clean_approved and shutil.disk_usage(d + "/").free / 2**30 >= policy["drives"][d]["target_gib"]:
                continue
            result = cleanup_tree(p, allowed, registered, policy["export_min_age_hours"], args.execute)
            report["results"].append(result)
            with (output / (stamp + "-journal.jsonl")).open("a", encoding="utf-8") as journal:
                journal.write(json.dumps(result, ensure_ascii=False) + "\n")
            print(json.dumps({k: result[k] for k in ("path", "status")}, ensure_ascii=False), flush=True)
        for item in policy["cache_roots"]:
            p = Path(item)
            if p.exists() and p.drive.upper() in selected:
                report["results"].append(cleanup_tree(p, p, registered, policy["cache_min_age_hours"], args.execute, require_export=False))
        if not args.skip_worktrees:
            report["worktrees"] = worktree_cleanup(Path(policy["repo"]), records, selected, policy, args.execute, stamp, args.clean_approved)
        # Completed evidence folders are archived on age, independently of free space.
        from completed_task_archive import cleanup as archive_completed
        report["completed_tasks"] = archive_completed(policy, registered, args.execute)
    except Exception as exc:
        report["error"] = str(exc)
        raise
    finally:
        report["after"] = usage(policy["drives"])
        report["remaining_below_trigger"] = [d for d, value in report["after"].items()
                                               if value["free_gib"] < policy["drives"][d]["trigger_gib"]]
        suffix = "run" if args.execute else "preview"
        (output / (stamp + "-" + suffix + ".json")).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (output / ("latest-" + suffix + ".json")).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        lines = ["# 三盘自动清理 " + report["time"], "", "|盘|清理前可用GiB|清理后可用GiB|", "|---|---:|---:|"]
        for drive in policy["drives"]:
            lines.append(f'|{drive}|{report["before"][drive]["free_gib"]:.2f}|{report["after"][drive]["free_gib"]:.2f}|')
        completed = [x for x in report["results"] if x["status"] == "deleted"]
        removed = [x for x in report.get("worktrees", []) if x["status"] == "removed"]
        archived = [x for x in report.get("completed_tasks", []) if x["status"] == "archived_removed"]
        lines += ["", f'已删缓存/导表目录 {len(completed)} 个，逻辑 {sum(x["bytes"] for x in completed) / 2**30:.3f} GiB；已移除工作树 {len(removed)} 个。',
                  f'已无损压缩归档并移除旧任务目录 {len(archived)} 个。',
                  "空闲变化含其它并发任务写盘；工作树ignored备份不自动删除。", "", "详细证据：latest-" + suffix + ".json"]
        if report.get("error"):
            lines += ["", "失败：" + report["error"]]
        if report["remaining_below_trigger"]:
            lines += ["", "安全候选不足，仍低于启动线：" + ", ".join(report["remaining_below_trigger"]) + "；保护项保留，需专项处理。"]
        (output / ("latest-" + suffix + ".md")).write_text("\n".join(lines) + "\n", encoding="utf-8")
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel.CloseHandle(mutex)
        print(json.dumps({"after": report["after"], "report": str(output / ("latest-" + suffix + ".json"))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
