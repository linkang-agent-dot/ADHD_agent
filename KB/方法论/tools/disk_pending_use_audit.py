"""Read-only audit: distinguish real use, unfinished work, and stale task folders.

Reuses a same-day size inventory. No deletion, Git fetch, reset, commit or push.
Reports only sanitized process references, not complete process command lines.
"""
import concurrent.futures
import datetime as dt
import json
import os
from pathlib import Path
import re
import stat
import time
import urllib.parse
import urllib.request
import winreg
import disk_space_guard as g

BASE = Path("C:/ADHD_agent/KB/_自动流水/磁盘清理")
OUT = BASE / "仍在用专项_20261116"
OUT.mkdir(exist_ok=True)
INV = json.loads((BASE / "inventory_20261116.json").read_text(encoding="utf-8"))
SIZES = {g.norm(r["path"]): r for d in INV["drives"] for r in d["directories"]}
NOW = time.time()
PROCS = g.processes()
REPO = Path("C:/x3-project")
REG = g.registrations(REPO)
REMOTE = g.git(REPO, "ls-remote", "--heads", "origin")
HEADS = {ref.removeprefix("refs/heads/"): sha for sha, ref in (x.split() for x in REMOTE["out"].splitlines())} if REMOTE["rc"] == 0 else {}


def date(t):
    return dt.datetime.fromtimestamp(t).astimezone().isoformat() if t else None


def scan(path):
    info = {"bytes": 0, "files": 0, "latest_file_time": 0, "latest_file": None,
            "recent_file_count": 0, "reparse": [], "errors": []}
    stack = [Path(path)]
    while stack:
        p = stack.pop()
        try:
            s = p.lstat()
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                info["reparse"].append(str(p)); continue
            if p.is_dir():
                with os.scandir(p) as entries:
                    stack.extend(Path(e.path) for e in entries)
            else:
                info["bytes"] += s.st_size
                info["files"] += 1
                if s.st_mtime > info["latest_file_time"]:
                    info.update(latest_file_time=s.st_mtime, latest_file=str(p))
                info["recent_file_count"] += s.st_mtime > NOW - 86400
        except OSError as exc:
            info["errors"].append(str(exc))
    return info


def token():
    value = os.environ.get("GITLAB_TAP4FUN_TOKEN")
    if value:
        return value
    for hive, key in [(winreg.HKEY_CURRENT_USER, "Environment"),
                      (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")]:
        try:
            with winreg.OpenKey(hive, key) as handle:
                return winreg.QueryValueEx(handle, "GITLAB_TAP4FUN_TOKEN")[0]
        except OSError:
            continue


TOKEN = token()
API_STATE = "token unavailable"
if TOKEN:
    try:
        with urllib.request.urlopen(urllib.request.Request("https://git.tap4fun.com/api/v4/user", headers={"PRIVATE-TOKEN": TOKEN}), timeout=20) as response:
            API_STATE = "validated HTTP " + str(response.status)
    except Exception as exc:
        API_STATE = str(exc)


def mrs(branch):
    if not branch or not API_STATE.startswith("validated"):
        return None
    query = urllib.parse.urlencode({"source_branch": branch, "scope": "all", "per_page": 100})
    url = "https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/merge_requests?" + query
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"PRIVATE-TOKEN": TOKEN}), timeout=25) as response:
            rows = json.load(response)
        return [{k: x.get(k) for k in ("iid", "title", "state", "target_branch", "sha", "merge_commit_sha", "merged_at", "updated_at", "web_url")} for x in rows]
    except Exception as exc:
        return {"error": str(exc)}


def audit_wt(fields):
    p = Path(fields["worktree"])
    if g.norm(p) == g.norm(REPO):
        return None
    rec = {"path": str(p), "head": fields["HEAD"], "branch": str(fields.get("branch", "")).removeprefix("refs/heads/"),
           "processes": g.occupied(p, PROCS), "size_snapshot": SIZES.get(g.norm(p)), "midstate": []}
    if not p.exists():
        rec["classification"] = "路径不存在"; return rec
    top = g.git(p, "rev-parse", "--show-toplevel")
    if top["rc"] or g.norm(top["out"].strip()) != g.norm(p):
        rec["classification"] = "Git身份未确认"; return rec
    gd = g.git(p, "rev-parse", "--absolute-git-dir")
    if gd["rc"] == 0:
        gitdir = Path(gd["out"].strip())
        markers = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "REBASE_HEAD", "rebase-merge", "rebase-apply", "sequencer", "index.lock")
        rec["midstate"] = [x for x in markers if (gitdir / x).exists()]
        rec["git_latest_activity"] = max(((gitdir / x).stat().st_mtime for x in ("HEAD", "logs/HEAD") if (gitdir / x).exists()), default=0)
    status = g.git(p, "status", "--porcelain=v1", "-uall")
    rec["status_rc"] = status["rc"]
    rec["status"] = status["out"].splitlines()
    rec["hook_changes"] = [s for s in rec["status"] if s[3:].startswith((".githooks/", "git-hooks/"))]
    rec["business_changes"] = [s for s in rec["status"] if s not in rec["hook_changes"]]
    rec["business_samples"] = rec["business_changes"][:12]
    rec["mainline_contains"] = []
    for branch in ("dev_festival", "dev", "master", "qa"):
        if branch in HEADS and g.git(p, "merge-base", "--is-ancestor", fields["HEAD"], HEADS[branch])["rc"] == 0:
            rec["mainline_contains"].append(branch)
    rec["remote_exact_branch"] = HEADS.get(rec["branch"]) == fields["HEAD"]
    rec["mrs"] = mrs(rec["branch"])
    rec["files"] = scan(p)
    if rec["processes"]:
        rec["classification"] = "有进程直接使用"
    elif rec["files"]["latest_file_time"] > NOW - 86400 or rec.get("git_latest_activity", 0) > NOW - 86400:
        rec["classification"] = "24小时内有写入，未证明正在使用"
    elif rec["midstate"] or rec["business_changes"]:
        rec["classification"] = "无在用进程证据，但有未收尾内容"
    elif rec["mainline_contains"]:
        rec["classification"] = "已闲置且已合入，待保全环境差异后清理"
    else:
        rec["classification"] = "无在用证据，提交或业务结案待核"
    if p.name in ("x3p-wt-d1-5509-df", "x3p-wt-d1-elina-master", "wt", "webactv-route-a"):
        rec["automatic_guard_details"] = g.metadata(p)["unsafe"][:12]
    print(json.dumps({"path": str(p), "classification": rec["classification"],
                      "business_changes": len(rec["business_changes"]), "hooks": len(rec["hook_changes"])}, ensure_ascii=False), flush=True)
    return rec


with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    worktrees = [x for x in pool.map(audit_wt, REG) if x]

# Reuse top-level task sizes sampled this morning; do not rescan all drives.
tasks = []
for drive in INV["drives"]:
    if not drive["root"].lower().startswith(("d:", "e:")):
        continue
    for row in drive["directories"]:
        p = Path(row["path"])
        if row["depth"] != 1 or row["bytes"] < 300 * 2**20 or not p.name.lower().startswith(("x3", "codex")) or not p.exists():
            continue
        if any(g.inside(w["path"], p) for w in worktrees):
            continue
        record = {"path": str(p), "size_snapshot": row, "processes": g.occupied(p, PROCS), "top_entries": [x.name for x in p.iterdir()][:45]}
        if re.search("backup|baseline|inflight|rollback|patch", p.name, re.I):
            record["kind"] = "恢复/在途备份，需负责人确认过期"
        else:
            record["kind"] = "临时验收/构建目录，需结案后归档"
        if record["processes"] or row["latest_mtime"] > NOW - 86400:
            record["fresh_files"] = scan(p)
        tasks.append(record)

special = []
paths = [
    ("C:/x3-project/client/Library", "Unity导入/编译缓存", "共享Unity关闭或明确释放后，才能安排重建或清理"),
    ("C:/Users/linkang/AppData/Local/uv/cache", "Python工具运行环境缓存", "uv/uvx服务退出后，用uv原生命令清无用缓存"),
    ("C:/Users/linkang/AppData/Local/Unity/cache", "Unity下载缓存", "Hub/Editor下载任务结束后检查可清部分"),
    ("C:/Users/linkang/AppData/Local/Temp", "混合临时目录", "只按会话/子目录闲置规则清，不清整个Temp"),
]
for value, kind, release in paths:
    p = Path(value)
    if not p.exists():
        continue
    record = {"path": value, "kind": kind, "release_condition": release, "size_snapshot": SIZES.get(g.norm(p)), "processes": g.occupied(p, PROCS)}
    if p.name == "Library":
        record["related_processes"] = [x for x in g.occupied("C:/x3-project/client", PROCS) if x["name"].lower() == "unity.exe"]
    elif p.name == "cache" and "uv" in p.parts:
        record["related_processes"] = [{"pid": x["ProcessId"], "name": x["Name"]} for x in PROCS if x["Name"].lower() in ("uv.exe", "uvx.exe")]
    record["files"] = scan(p)
    special.append(record)

# Recent conversation references are supporting evidence, not open-file proof.
needles = {g.norm(x["path"]).replace("\\", "/"): x["path"] for x in worktrees + tasks + special}
mentions = {x: [] for x in needles.values()}
session_files = []
claude = Path("C:/Users/linkang/.claude/projects/C--Users-linkang")
session_files.extend(p for p in claude.glob("*.jsonl") if p.stat().st_mtime > NOW - 1800)
codex = Path("C:/Users/linkang/.codex/sessions/2026/11/16")
if codex.exists():
    session_files.extend(p for p in codex.glob("*.jsonl") if p.stat().st_mtime > NOW - 1800)
own = os.environ.get("CODEX_THREAD_ID", "")
for p in session_files:
    if own and own in p.name:
        continue
    try:
        with p.open("rb") as stream:
            stream.seek(max(0, p.stat().st_size - 384 * 1024))
            tail = stream.read().decode("utf-8", "replace").lower()
        tail = re.sub(r"\\+", "/", tail)
        for needle, original in needles.items():
            if needle in tail:
                mentions[original].append({"session_file": p.name, "last_write": date(p.stat().st_mtime)})
    except OSError:
        pass
for record in worktrees + tasks + special:
    record["recent_other_session_mentions"] = mentions[record["path"]]

report = {"time": date(NOW), "size_inventory_time": INV["started"], "gitlab_api": API_STATE,
          "worktrees": worktrees, "task_folders": tasks, "special_caches": special,
          "performed_deletions": 0, "note": "Process references prove direct use; recent writes/session mentions alone do not. Sizes marked snapshot may include already cleared exports."}
(OUT / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"report": str(OUT / "audit.json"), "worktrees": len(worktrees), "task_folders": len(tasks), "special_caches": len(special), "gitlab_api": API_STATE}, ensure_ascii=False))
