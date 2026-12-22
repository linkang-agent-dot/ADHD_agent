"""Read-only D/E task-folder audit using a fresh disk_space_inventory report.

Enumerates registered worktrees, checks real status and current remote ancestry,
and inventories reproducible export directories. Never modifies or removes work.
"""
import concurrent.futures
import datetime as dt
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = Path("C:/x3-project")
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
INV = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
           GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20")


def git(path, *args):
    try:
        p = subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(path), *args],
                           capture_output=True, encoding="utf-8", errors="replace", env=ENV, timeout=180)
        return {"rc": p.returncode, "out": p.stdout, "err": p.stderr}
    except subprocess.TimeoutExpired:
        return {"rc": 124, "out": "", "err": "timeout"}


def norm(path):
    return os.path.normcase(os.path.abspath(path))


sizes = {norm(x["path"]): x for d in INV["drives"] for x in d["directories"]}
remote = git(REPO, "ls-remote", "--heads", "origin")
(OUT / "remote-heads.json").write_text(json.dumps(remote, indent=2), encoding="utf-8")
heads = dict((ref.removeprefix("refs/heads/"), sha) for sha, ref in
             (line.split() for line in remote["out"].splitlines())) if remote["rc"] == 0 else {}
listing = git(REPO, "worktree", "list", "--porcelain")
wts = []
for block in listing["out"].strip().split("\n\n"):
    fields = dict(line.split(" ", 1) if " " in line else (line, True) for line in block.splitlines())
    if fields.get("worktree", "").lower().startswith(("d:", "e:")):
        wts.append(fields)


def audit_worktree(fields):
    path = Path(fields["worktree"])
    rec = {"path": str(path), "registration": fields, "reasons": [],
           "size": sizes.get(norm(path)), "branch": str(fields.get("branch", "")).removeprefix("refs/heads/")}
    top = git(path, "rev-parse", "--show-toplevel")
    if top["rc"] or norm(top["out"].strip()) != norm(path):
        rec["reasons"].append("Git identity invalid")
        return rec
    gd = git(path, "rev-parse", "--absolute-git-dir")
    markers = ["MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "REBASE_HEAD", "rebase-merge",
               "rebase-apply", "sequencer", "BISECT_LOG", "index.lock"]
    rec["midstate"] = [m for m in markers if (Path(gd["out"].strip()) / m).exists()] if gd["rc"] == 0 else ["unknown gitdir"]
    status = git(path, "status", "--porcelain=v1", "-uall")
    rec["status_rc"] = status["rc"]
    rec["status"] = status["out"].splitlines()
    rec["real_status"] = [s for s in rec["status"] if not s[3:].startswith((".githooks/", "git-hooks/"))]
    rec["integrated_into"] = []
    for branch in ("dev_festival", "dev", "master"):
        if branch in heads:
            test = git(path, "merge-base", "--is-ancestor", "HEAD", heads[branch])
            if test["rc"] == 0:
                rec["integrated_into"].append(branch)
            elif test["rc"] != 1:
                rec.setdefault("ancestry_errors", []).append({"branch": branch, "result": test})
    rec["remote_exact_branch"] = heads.get(rec["branch"]) == fields.get("HEAD")
    if rec["midstate"]:
        rec["reasons"].append("Git operation in progress")
    if status["rc"] or rec["real_status"]:
        rec["reasons"].append("Uncommitted changes or status error")
    if not rec["integrated_into"]:
        rec["reasons"].append("Not proven merged into current remote main lines")
    if rec["size"] and rec["size"]["latest_mtime"] > dt.datetime.now().timestamp() - 86400:
        rec["reasons"].append("Content written within 24 hours")
    rec["candidate_pending_confirmation"] = not rec["reasons"]
    print(json.dumps({"path": str(path), "dirty": len(rec["real_status"]),
                      "merged": rec["integrated_into"], "candidate": rec["candidate_pending_confirmation"]}), flush=True)
    return rec


def metadata(path):
    result = {"path": str(path), "bytes": 0, "files": 0, "latest_mtime": 0, "errors": [], "reparse": []}
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as entries:
                for e in entries:
                    s = e.stat(follow_symlinks=False)
                    if getattr(s, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        result["reparse"].append(e.path)
                        continue
                    if e.is_dir(follow_symlinks=False):
                        stack.append(e.path)
                    else:
                        result["bytes"] += s.st_size
                        result["files"] += 1
                        result["latest_mtime"] = max(result["latest_mtime"], s.st_mtime)
        except OSError as exc:
            result["errors"].append(str(exc))
    return result


with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    worktrees = list(pool.map(audit_worktree, wts))

exports = []
for root, dirs, files in os.walk("D:/X3Export", followlinks=False):
    dirs[:] = [d for d in dirs if not Path(root, d).is_junction()]
    if "official_export" in dirs:
        p = Path(root, "official_export")
        rec = metadata(p)
        rec["top_entries"] = [e.name for e in p.iterdir()]
        exports.append(rec)
        dirs.remove("official_export")

registered = {norm(w["path"]) for w in worktrees}
task_folders = []
for d in INV["drives"]:
    if d["root"].lower().startswith(("d:", "e:")):
        for row in d["directories"]:
            if row["depth"] == 1 and re.search("x3|blackgold|fishing|gui[_-]|codex", Path(row["path"]).name, re.I):
                rec = dict(row)
                rec["worktrees_inside"] = [w["path"] for w in worktrees if norm(w["path"]).startswith(norm(row["path"]) + os.sep) or norm(w["path"]) == norm(row["path"])]
                rec["top_entries"] = [x.name for x in Path(row["path"]).iterdir()][:35]
                task_folders.append(rec)
report = {"time": dt.datetime.now().astimezone().isoformat(), "worktrees": worktrees,
          "task_folders": task_folders, "official_export_candidates": exports,
          "remote_ok": remote["rc"] == 0, "performed_deletions": 0}
(OUT / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"report": str(OUT / "audit.json"), "worktrees": len(worktrees),
                  "merged_clean_candidates": sum(w.get("candidate_pending_confirmation", False) for w in worktrees),
                  "export_count": len(exports), "export_GiB": round(sum(x["bytes"] for x in exports) / 2**30, 2)}))
