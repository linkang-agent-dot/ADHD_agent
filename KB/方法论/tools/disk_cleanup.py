# -*- coding: utf-8 -*-
"""三盘清理统一入口（规则在 disk_cleanup_rules.py，改规则不改这里）。

子命令：
  scan                    全量扫描，出三档清单（可直接删 / 需确认 / 保留）→ KB\\_自动流水\\磁盘清理\\统一入口\\scan_latest.{md,json}
  auto [--execute]        只处理「可直接删」那一档；默认 dry-run 只列计划，带 --execute 才真删/真搬
  report [--dry-run]      看三盘可用空间，低于阈值（或 C 盘录屏过程稿超量）就用钉钉机器人报警，附前 10 大候选
                          --dry-run 只打印要发的内容；--force 不管阈值都发

删除一律走 safe_delete：先找出所有 ReparsePoint（junction/symlink）单独拆掉链接本身（os.rmdir ≙
[System.IO.Directory]::Delete(path,false)，不跟随），复查无残留后才递归删；禁止 rm -rf / cmd rmdir 拼路径。
worktree 一律 `git worktree remove`（不删分支 ref），目录残留再走 safe_delete。

全局保护（命中即保留）：never_touch 路径 / 名字或分支带今天日期 / 近 2 天有写入 / 共享 Unity 归属文件里登记的路径 /
活跃会话（Claude+Codex，6h 内写过的 jsonl）末尾提到的路径 / 正在运行的进程命令行引用的路径。
"""
import argparse, datetime, hashlib, importlib.util, io, json, os, re, shutil, stat, subprocess, sys, time
import urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
GB = 1024 ** 3
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
           GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20")
NOWIN = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
TIER_NAME = {"auto": "可直接删", "confirm": "需确认", "keep": "保留"}
TIER_ORDER = {"auto": 0, "confirm": 1, "keep": 2}


def load_rules(path=None):
    path = path or os.path.join(HERE, "disk_cleanup_rules.py")
    spec = importlib.util.spec_from_file_location("disk_cleanup_rules", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ============================================================ 基础工具
def norm(p):
    return os.path.normcase(os.path.abspath(p)).rstrip("\\/")


def inside(p, parent):
    a, b = norm(p), norm(parent)
    return a == b or a.startswith(b + os.sep)


def ts(t):
    return datetime.datetime.fromtimestamp(t).strftime("%m-%d %H:%M") if t else "-"


def is_reparse(st):
    return bool(getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def walk_meta(path, deadline=None):
    """不跟随 reparse point 的全量遍历：字节、文件数、最新文件 mtime、reparse 列表、.git 位置。"""
    m = {"bytes": 0, "files": 0, "newest": 0.0, "reparse": [], "gits": [], "errors": 0, "truncated": False}
    stack = [path]
    while stack:
        if deadline and time.time() > deadline:
            m["truncated"] = True
            break
        d = stack.pop()
        try:
            it = os.scandir(d)
        except OSError:
            m["errors"] += 1
            continue
        with it:
            for e in it:
                try:
                    st = e.stat(follow_symlinks=False)
                    if is_reparse(st) or e.is_symlink():
                        m["reparse"].append(e.path)
                        continue
                    if e.name == ".git" and d != path:
                        m["gits"].append(d)
                    if e.is_dir(follow_symlinks=False):
                        stack.append(e.path)
                    else:
                        m["bytes"] += st.st_size
                        m["files"] += 1
                        if st.st_mtime > m["newest"]:
                            m["newest"] = st.st_mtime
                except OSError:
                    m["errors"] += 1
    return m


def run(cmd, timeout=300, cwd=None):
    try:
        p = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", env=ENV,
                           timeout=timeout, cwd=cwd, creationflags=NOWIN)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except OSError as e:
        return 127, "", str(e)


def git(path, *a, timeout=300):
    return run(["git", "-c", "core.quotepath=false", "-C", str(path), *a], timeout=timeout)


def free_gb(drive):
    try:
        return shutil.disk_usage(drive + "\\").free / GB
    except OSError:
        return None


# ============================================================ 保护上下文
PATH_RE = re.compile(r"[A-Za-z]:[\\/][^\s\"'<>|*?\r\n`]+")


def _extract_paths(text):
    out = set()
    for m in PATH_RE.findall(text.replace("\\\\", "\\")):
        p = m.rstrip(".,;:)]}>，。；：）】")
        if len(p) > 3:
            out.add(norm(p))
    return out


class Ctx:
    def __init__(self, R, now=None, live=True):
        self.R = R
        self.now = now or time.time()
        self.today = datetime.datetime.fromtimestamp(self.now).strftime(R.TODAY_FMT)
        P = R.PROTECT
        self.recent_s = P["recent_days"] * 86400
        self.never = [norm(x) for x in P["never_touch"]]
        self.confirm_name = re.compile(P["confirm_name_regex"])
        self.mentions = {}        # norm path -> 来源说明
        self.active_sessions = set()
        self.procs = []
        self.notes = []
        if live:
            self._load_owner_files()
            self._load_active_sessions()
            self._load_processes()

    # ---- 共享 Unity 归属文件
    def _load_owner_files(self):
        P = self.R.PROTECT
        cutoff = datetime.datetime.fromtimestamp(self.now - self.recent_s).strftime("%Y-%m-%d")
        always = re.compile(P["owner_always_keys_regex"])
        date_re = re.compile(r"20\d\d-\d\d-\d\d")

        def recent(obj):
            s = json.dumps(obj, ensure_ascii=False)
            return any(d >= cutoff for d in date_re.findall(s))

        for f in P["owner_files"]:
            try:
                d = json.load(io.open(f, encoding="utf-8"))
            except Exception as e:
                self.notes.append("归属文件读不了，按保守处理（不影响其它保护）：%s %s" % (f, e))
                continue
            picked = []
            for k, v in d.items():
                if k == "history" and isinstance(v, list):
                    picked += [x for x in v if recent(x)]
                elif always.search(k) or recent(v):
                    picked.append(v)
            for p in _extract_paths(json.dumps(picked, ensure_ascii=False)):
                self.mentions.setdefault(p, "共享Unity归属文件")

    # ---- 活跃会话（Claude + Codex）
    # 只取 agent「做了什么」里的路径（tool_use 输入 / 对话文字），不取工具输出（git worktree list、ls、读盘点清单
    # 会一次带出几百个路径）；仍然一次碰太多候选单位的会话（盘点/清理脚本）整体忽略，并记进 notes。
    _SKIP_TYPES = {"tool_result", "function_call_output", "custom_tool_call_output", "local_shell_call_output"}
    _SKIP_KEYS = {"toolUseResult", "output"}

    def _intent_text(self, obj, acc):
        if isinstance(obj, dict):
            t = obj.get("type")
            if isinstance(t, str) and t in self._SKIP_TYPES:
                return
            for k, v in obj.items():
                if k not in self._SKIP_KEYS:
                    self._intent_text(v, acc)
        elif isinstance(obj, list):
            for v in obj:
                self._intent_text(v, acc)
        elif isinstance(obj, str) and (":\\" in obj or ":/" in obj):
            acc.append(obj)

    def mention_unit(self, p):
        """把提到的路径归到「候选单位」：D:/E: 顶层目录（容器目录再下一层）、C:/x3p-wt-*。"""
        parts = p.split(os.sep)
        if p[:2] in ("d:", "e:") and len(parts) >= 2:
            if len(parts) >= 3 and os.sep.join(parts[:2]) in self.containers:
                return os.sep.join(parts[:3])
            return os.sep.join(parts[:2])
        if p.startswith("c:" + os.sep + "x3p-wt-"):
            return os.sep.join(parts[:2])
        return None

    def _load_active_sessions(self):
        P = self.R.PROTECT
        cut = self.now - P["active_session_hours"] * 3600
        self.containers = {norm(x) for r in self.R.RULES if r["kind"] == "process_dirs" for x in r["containers"]}
        for root in P["session_roots"]:
            if not os.path.isdir(root):
                continue
            for dp, dn, fn in os.walk(root):
                if os.path.basename(dp) == "memory":
                    dn[:] = []
                    continue
                for f in fn:
                    if not f.endswith(".jsonl"):
                        continue
                    fp = os.path.join(dp, f)
                    try:
                        st = os.stat(fp)
                    except OSError:
                        continue
                    if st.st_mtime < cut:
                        continue
                    sid = f[:-6]
                    self.active_sessions.add(sid.lower())
                    try:
                        with open(fp, "rb") as fh:
                            fh.seek(max(0, st.st_size - P["session_tail_bytes"]))
                            lines = fh.read().decode("utf-8", "replace").splitlines()[1:]
                    except OSError:
                        continue
                    acc = []
                    for line in lines:
                        try:
                            self._intent_text(json.loads(line), acc)
                        except ValueError:
                            continue
                    paths = _extract_paths(chr(10).join(acc))
                    units = {self.mention_unit(x) for x in paths} - {None}
                    if len(units) > P["broad_session_max_units"]:
                        self.notes.append("会话 %s 一次提到 %d 个候选单位（盘点/清理类），它的路径不计入保护" % (sid[:16], len(units)))
                        continue
                    for x in paths:
                        self.mentions.setdefault(x, "活跃会话 %s" % sid[:8])

    def _load_processes(self):
        rc, out, _ = run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                          "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress"],
                         timeout=120)
        if rc != 0:
            raise RuntimeError("进程列表读取失败，为安全起见本轮不执行任何删除")
        rows = json.loads(out) if out.strip() else []
        rows = rows if isinstance(rows, list) else [rows]
        self.procs = [(r.get("ProcessId"), r.get("Name"), (r.get("CommandLine") or "").replace("/", "\\").lower())
                      for r in rows if r.get("CommandLine")]

    # ---- 判定
    def protect_reason(self, path, extra_names=()):
        n = norm(path)
        for nv in self.never:
            if n == nv or n.startswith(nv + os.sep) or nv.startswith(n + os.sep):
                return "永不触碰清单（%s）" % nv
        names = [os.path.basename(n)] + [x for x in extra_names if x]
        if any(self.today in x for x in names):
            return "名字/分支带今天日期 %s" % self.today
        for m, src in self.mentions.items():
            if m == n or m.startswith(n + os.sep):
                return "%s 提到 %s" % (src, m if len(m) < 90 else "…" + m[-80:])
        needle = n.lower()
        for pid, name, cl in self.procs:
            if needle in cl:
                return "进程 %s(%s) 正在引用" % (name, pid)
        return None

    def idle_days(self, t):
        return (self.now - t) / 86400 if t else 9999


# ============================================================ 候选
def cand(rule, path, tier, action, reason, bytes_=0, newest=0, **kw):
    d = {"rule": rule, "path": path, "tier": tier, "action": action, "reason": reason,
         "bytes": bytes_, "newest": newest, "newest_s": ts(newest)}
    d.update(kw)
    return d


def apply_protect(c, ctx, extra_names=()):
    if c["tier"] == "keep":
        return c
    why = ctx.protect_reason(c["path"], extra_names)
    if why:
        c["tier"], c["reason"] = "keep", why + "；" + c["reason"]
    elif c["tier"] == "auto" and ctx.confirm_name.search(os.path.basename(c["path"])):
        c["tier"], c["reason"] = "confirm", "名字像备份/回滚现场，不自动删；" + c["reason"]
    return c


# ---------------------------------------------------- ① 旧会话 jsonl
SID_RE = re.compile(r"^(agent-)?[0-9a-f]{8}-[0-9a-f]{4}-", re.I)


def scan_claude_jsonl(rule, ctx):
    out = []
    root = rule["root"]
    cut = rule["idle_days"] * 86400
    for proj in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        pd = os.path.join(root, proj)
        if not os.path.isdir(pd):
            continue
        groups = {}
        for e in os.scandir(pd):
            if e.name == "memory":
                continue
            sid = e.name[:-6] if e.name.endswith(".jsonl") else (e.name if e.is_dir() else None)
            if not sid or not SID_RE.match(sid):
                continue
            m = walk_meta(e.path) if e.is_dir() else {"bytes": e.stat().st_size, "newest": e.stat().st_mtime}
            g = groups.setdefault(sid, {"items": [], "bytes": 0, "newest": 0})
            g["items"].append(e.path)
            g["bytes"] += m["bytes"]
            g["newest"] = max(g["newest"], m["newest"])
        old = {s: g for s, g in groups.items() if ctx.now - g["newest"] > cut and s.lower() not in ctx.active_sessions}
        if not old:
            continue
        items = [p for g in old.values() for p in g["items"]]
        b = sum(g["bytes"] for g in old.values())
        nw = max(g["newest"] for g in old.values())
        out.append(cand(rule["id"], pd, rule["tier"], "move_items",
                        "%d 个会话 >%d 天没写入，搬到 %s（可回查，不删）" % (len(old), rule["idle_days"], rule["archive_to"]),
                        b, nw, items=items, dest=os.path.join(rule["archive_to"], proj), src_root=pd))
    return out


# ---------------------------------------------------- ② %TEMP%\claude 会话目录
def session_jsonl_mtime(sid, R):
    best = 0
    for root in R.PROTECT["session_roots"][:1]:
        if not os.path.isdir(root):
            continue
        for proj in os.listdir(root):
            fp = os.path.join(root, proj, sid + ".jsonl")
            if os.path.exists(fp):
                best = max(best, os.path.getmtime(fp))
    return best


def scan_claude_temp(rule, ctx):
    out = []
    root = rule["root"]
    skip = re.compile(rule["skip_regex"])
    if not os.path.isdir(root):
        return out
    for h in os.scandir(root):
        if not h.is_dir() or skip.match(h.name):
            continue
        for s in os.scandir(h.path):
            if not s.is_dir(follow_symlinks=False):
                continue
            m = walk_meta(s.path)
            newest = max(m["newest"], session_jsonl_mtime(s.name, ctx.R))
            idle_h = (ctx.now - newest) / 3600 if newest else 9999
            if s.name.lower() in ctx.active_sessions or idle_h < rule["idle_hours"]:
                out += scan_session_frames(rule, ctx, s.path, s.name)
                out.append(cand(rule["id"], s.path, "keep", "-", "会话活跃/闲置 %.0fh < %dh" % (idle_h, rule["idle_hours"]),
                                m["bytes"], newest))
                continue
            c = cand(rule["id"], s.path, rule["tier"], "delete_tree",
                     "会话闲置 %.0fh ≥ %dh（含 scratchpad/后台任务输出）" % (idle_h, rule["idle_hours"]), m["bytes"], newest,
                     reparse=m["reparse"])
            out.append(apply_protect(c, ctx))
    return out


def scan_session_frames(rule, ctx, sdir, sid):
    """活会话：图片 ≥N 张的目录里 >3 天的帧。"""
    out = []
    cut = ctx.now - rule["frame_days"] * 86400
    for dp, dn, fn in os.walk(sdir):
        imgs = [f for f in fn if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        if len(imgs) < rule["frame_dir_min_images"] or dp == sdir:
            continue
        old = []
        for f in imgs:
            fp = os.path.join(dp, f)
            try:
                st = os.stat(fp)
            except OSError:
                continue
            if st.st_mtime < cut:
                old.append((fp, st.st_size, st.st_mtime))
        if old:
            out.append(cand(rule["id"] + ":frames", dp, rule["tier"], "delete_files",
                            "活会话 %s 拆帧目录里 %d 张 >%d 天的帧" % (sid[:8], len(old), rule["frame_days"]),
                            sum(x[1] for x in old), max(x[2] for x in old), files=[x[0] for x in old]))
    return out


# ---------------------------------------------------- ③ agent 过程目录 / ④ worktree
class WorktreeIndex:
    def __init__(self, repo):
        self.repo = repo
        self.records = []
        rc, out, err = git(repo, "worktree", "list", "--porcelain")
        if rc != 0:
            raise RuntimeError("git worktree list 失败：" + err[-200:])
        for block in out.strip().split("\n\n"):
            f = {}
            for line in block.splitlines():
                k, _, v = line.partition(" ")
                f[k] = v or True
            if f.get("worktree") and norm(f["worktree"]) != norm(repo):
                self.records.append(f)
        self.paths = [norm(r["worktree"]) for r in self.records]

    def within(self, path):
        n = norm(path)
        return [r for r in self.records if inside(r["worktree"], n)]

    def is_wt(self, path):
        return norm(path) in self.paths


_MR_CACHE = {}


def mr_states(branch, R):
    if not branch:
        return None
    if branch in _MR_CACHE:
        return _MR_CACHE[branch]
    tok = os.environ.get(R.GITLAB["token_env"])
    res = None
    if tok:
        url = "%s/projects/%d/merge_requests?state=all&per_page=20&source_branch=%s" % (
            R.GITLAB["api"], R.GITLAB["project"], urllib.parse.quote(branch, safe=""))
        try:
            req = urllib.request.Request(url, headers={"PRIVATE-TOKEN": tok})
            with urllib.request.urlopen(req, timeout=20) as r:
                res = [{"iid": m["iid"], "state": m["state"], "target": m["target_branch"]} for m in json.load(r)]
        except Exception as e:
            res = "ERR " + str(e)[:80]
    _MR_CACHE[branch] = res
    return res


def worktree_record(f, R, hook_re):
    """收集一个登记 worktree 的事实（不判档）。"""
    p = f["worktree"].replace("/", "\\")
    br = f.get("branch", "").replace("refs/heads/", "") if isinstance(f.get("branch"), str) else ""
    rec = {"path": p, "branch": br, "head": f.get("HEAD", "")[:11], "locked": bool(f.get("locked")),
           "exists": os.path.isdir(p)}
    if not rec["exists"]:
        return rec
    rc, gd, _ = git(p, "rev-parse", "--absolute-git-dir", timeout=60)
    gd = gd.strip()
    rec["gitdir_ok"] = rc == 0
    rec["midstate"] = [x for x in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "REBASE_HEAD", "rebase-merge",
                                   "rebase-apply", "index.lock") if rc == 0 and os.path.exists(os.path.join(gd, x))]
    rec["git_activity"] = max([os.path.getmtime(os.path.join(gd, x)) for x in ("HEAD", "logs/HEAD")
                               if rc == 0 and os.path.exists(os.path.join(gd, x))] or [0])
    rc2, st, _ = git(p, "status", "--porcelain=v1", "-unormal", timeout=400)
    if rc2 != 0:
        rec["status_error"] = True
        lines = []
    else:
        lines = [l for l in st.splitlines() if l and not hook_re.search(l[3:].strip('"'))]
    rec["dirty"] = [l for l in lines if not l.startswith("??")]
    rec["untracked"] = [l for l in lines if l.startswith("??")]
    rec["staged_deletes"] = sum(1 for l in lines if l.startswith("D "))
    rc3, cnt, _ = git(R.X3_REPO, "rev-list", "--count", "--no-merges", f.get("HEAD", "HEAD"), "--not", "--remotes=origin",
                      timeout=180)
    rec["unpushed"] = int(cnt.strip()) if rc3 == 0 and cnt.strip().isdigit() else None
    rec["mrs"] = mr_states(br, R) if br else None
    m = walk_meta(p)
    rec.update(bytes=m["bytes"], newest=m["newest"], reparse=m["reparse"])
    return rec


def classify_worktree(rec, rule, ctx):
    """纯函数：事实 → 三档。replay 也走这里。"""
    p = rec["path"]
    if not rec.get("exists", True):
        return cand(rule["id"], p, "confirm", "worktree_prune", "登记在册但目录不存在（git worktree prune 即可）")
    act = max(rec.get("git_activity", 0), rec.get("newest", 0))
    idle = ctx.idle_days(act)
    mrs = rec.get("mrs")
    mr_txt = ", ".join("!%s %s→%s" % (m["iid"], m["state"], m["target"]) for m in mrs) if isinstance(mrs, list) and mrs else (
        "无MR" if isinstance(mrs, list) or mrs is None else mrs)
    facts = "%s｜%s｜闲置 %.1f 天" % (rec.get("branch") or "detached " + rec.get("head", ""), mr_txt, idle)
    kw = dict(branch=rec.get("branch"), head=rec.get("head"), reparse=rec.get("reparse", []))
    c = cand(rule["id"], p, "auto", "worktree_remove", facts, rec.get("bytes", 0), act, **kw)
    issues = []
    if rec.get("locked"):
        c["tier"], c["reason"] = "keep", "worktree 被 lock；" + facts
        return apply_protect(c, ctx, [rec.get("branch")])
    if rec.get("midstate"):
        issues.append("☠卡在 " + "/".join(rec["midstate"]))
    if rec.get("status_error") or rec.get("gitdir_ok") is False:
        issues.append("git status 失败（判不了干不干净）")
    if rec.get("staged_deletes", 0) > 1000:
        issues.append("满屏 %d 个 staged 删除＝index 坏的残骸，别在里面 commit" % rec["staged_deletes"])
    if rec.get("dirty"):
        issues.append("未提交改动 %d 个（已排除 .githooks）如 %s" % (len(rec["dirty"]), rec["dirty"][0][:60]))
    if rec.get("untracked"):
        issues.append("未跟踪 %d 项 如 %s" % (len(rec["untracked"]), rec["untracked"][0][3:60]))
    if rec.get("unpushed") is None:
        issues.append("判不了有没有未推提交")
    elif rec["unpushed"] > 0:
        issues.append("%d 个提交不在任何远端分支" % rec["unpushed"])
    states = {m["state"] for m in mrs} if isinstance(mrs, list) else set()
    if "opened" in states:
        c["tier"], c["reason"] = "keep", "MR 还开着；" + facts
        return apply_protect(c, ctx, [rec.get("branch")])
    if idle < ctx.R.PROTECT["recent_days"]:
        c["tier"], c["reason"] = "keep", "近 %d 天有写入/提交；%s" % (ctx.R.PROTECT["recent_days"], "；".join(issues + [facts]))
    elif issues:
        c["tier"], c["reason"] = "confirm", "；".join(issues) + "；" + facts
    elif idle < rule["idle_days_auto"]:
        c["tier"], c["reason"] = "confirm", "闲置不满 %d 天；%s" % (rule["idle_days_auto"], facts)
    else:
        why = "MR 已合/已关" if states else "无 MR 但提交全在远端"
        c["reason"] = "干净+无中间态+无未推提交+%s；%s" % (why, facts)
    return apply_protect(c, ctx, [rec.get("branch")])


def classify_process_dir(rec, rule, ctx, wt_cands):
    """纯函数：过程目录事实 + 里面 worktree 的判定 → 三档。"""
    p = rec["path"]
    idle = ctx.idle_days(rec["newest"])
    c = cand(rule["id"], p, "auto", "delete_tree", "最新文件 %s（闲置 %.1f 天）" % (ts(rec["newest"]), idle),
             rec["bytes"], rec["newest"], reparse=rec.get("reparse", []), worktrees=[w["path"] for w in wt_cands])
    if rec.get("reparse"):
        c["reason"] += "；☠含 %d 个 junction/链接（先拆链接再删）如 %s" % (len(rec["reparse"]), rec["reparse"][0])
    if idle < ctx.R.PROTECT["recent_days"]:
        c["tier"] = "keep"
        c["reason"] = "近 %d 天有写入；" % ctx.R.PROTECT["recent_days"] + c["reason"]
    elif idle < rule["idle_days_auto"]:
        c["tier"] = "confirm"
        c["reason"] = "闲置不满 %d 天；" % rule["idle_days_auto"] + c["reason"]
    if rec.get("gits"):
        if c["tier"] == "auto":
            c["tier"] = rule["nested_git_tier"]
        c["reason"] += "；内含非登记 git 仓 %s" % rec["gits"][0]
    for w in wt_cands:
        if TIER_ORDER[w["tier"]] > TIER_ORDER[c["tier"]]:
            c["tier"] = w["tier"]
        c["reason"] += "；内含 worktree %s【%s】" % (os.path.basename(w["path"]), TIER_NAME[w["tier"]])
    if rec.get("truncated"):
        c["tier"] = "confirm" if c["tier"] == "auto" else c["tier"]
        c["reason"] += "；遍历超时，体积/最新时间不全"
    return apply_protect(c, ctx)


def list_process_dirs(rule, wti):
    rx = re.compile(rule["top_name_regex"])
    containers = {norm(x) for x in rule["containers"]}
    dirs = []
    for root in rule["top_roots"]:
        if not os.path.isdir(root):
            continue
        for e in os.scandir(root):
            if not e.is_dir(follow_symlinks=False) or e.is_junction() or e.is_symlink() or not rx.search(e.name):
                continue
            n = norm(e.path)
            if n in containers:
                for s in os.scandir(e.path):
                    if s.is_dir(follow_symlinks=False) and not (s.is_junction() or s.is_symlink()) and not wti.is_wt(s.path):
                        dirs.append(s.path)
            elif not wti.is_wt(e.path):
                dirs.append(e.path)
    for cdir in rule["containers"]:
        if os.path.isdir(cdir) and not rx.search(os.path.basename(cdir)):
            for s in os.scandir(cdir):
                if s.is_dir(follow_symlinks=False) and not (s.is_junction() or s.is_symlink()) and not wti.is_wt(s.path):
                    dirs.append(s.path)
    # 顶层本身就是 junction 的不列（拆链接要人看指向哪）；目录里面的 junction 由 safe_delete 先拆
    return sorted(set(dirs))


def scan_worktrees_and_dirs(rules_by_kind, ctx):
    R = ctx.R
    wrule = rules_by_kind["worktrees"]
    prule = rules_by_kind["process_dirs"]
    wti = WorktreeIndex(wrule["repo"])
    drives = getattr(R, "SCAN_DRIVES", None)
    records = [f for f in wti.records if not drives or drive_of(f["worktree"]) in drives]
    if drives:
        prule = dict(prule, top_roots=[p for p in prule["top_roots"] if drive_of(p) in drives],
                     containers=[p for p in prule["containers"] if drive_of(p) in drives])
    hook_re = re.compile(R.HOOK_NOISE_REGEX)
    with ThreadPoolExecutor(max_workers=6) as ex:
        wrecs = list(ex.map(lambda f: worktree_record(f, R, hook_re), records))
    wcands = {norm(r["path"]): classify_worktree(r, wrule, ctx) for r in wrecs}
    out = []
    pdirs = list_process_dirs(prule, wti)

    def pmeta(p):
        m = walk_meta(p, deadline=time.time() + 300)
        m["path"] = p
        return m

    with ThreadPoolExecutor(max_workers=6) as ex:
        precs = list(ex.map(pmeta, pdirs))
    used = set()
    for rec in precs:
        rec["gits"] = [g for g in rec["gits"] if not wti.is_wt(g)]
        inner = [wcands[norm(w["worktree"])] for w in wti.within(rec["path"]) if norm(w["worktree"]) in wcands]
        used |= {norm(w["path"]) for w in inner}
        out.append(classify_process_dir(rec, prule, ctx, inner))
    out += [c for k, c in wcands.items() if k not in used]
    # superpowers 孤儿 worktree：只报
    for root in wrule.get("orphan_roots", []):
        if drives and drive_of(root) not in drives:
            continue
        if not os.path.isdir(root):
            continue
        for repo_dir in os.scandir(root):
            for d in os.scandir(repo_dir.path) if repo_dir.is_dir() else []:
                if d.is_dir() and not wti.is_wt(d.path) and git(d.path, "rev-parse", "--absolute-git-dir", timeout=30)[0] != 0:
                    m = walk_meta(d.path, deadline=time.time() + 120)
                    out.append(apply_protect(cand(wrule["id"] + ":orphan", d.path, "confirm", "delete_tree",
                                                  ".git 丢了的孤儿 worktree，删前要按 memory 方法验独有内容",
                                                  m["bytes"], m["newest"], reparse=m["reparse"]), ctx))
    return out


# ---------------------------------------------------- ⑤⑥ 录屏过程稿
def scan_rec_dirs(rule, ctx):
    out = []
    root = rule["root"]
    rx, crx, skip = re.compile(rule["dir_regex"]), re.compile(rule["confirm_dir_regex"]), re.compile(rule["skip_regex"])
    for dp, dn, fn in os.walk(root):
        keep = []
        for d in dn:
            p = os.path.join(dp, d)
            if skip.match(d):
                continue
            if rx.search(d) or crx.search(d):
                m = walk_meta(p)
                idle = ctx.idle_days(m["newest"])
                if crx.search(d):
                    tier = "keep" if idle < ctx.R.PROTECT["recent_days"] else "confirm"
                else:
                    tier = "auto" if idle >= rule["idle_days"] else "keep"
                why = ("灌本地服前的 ProtoGen/dll 备份，不在录屏规则内" if crx.search(d) else
                       "录屏 raw/tmp 片段目录，最新文件 %s（闲置 %.1f 天）" % (ts(m["newest"]), idle))
                out.append(apply_protect(cand(rule["id"], p, tier, "delete_tree", why, m["bytes"], m["newest"],
                                              reparse=m["reparse"]), ctx))
            else:
                keep.append(d)
        dn[:] = keep
    return out


def scan_rec_frames(rule, ctx):
    cut = ctx.now - rule["days"] * 86400
    by_dir = {}
    for dp, dn, fn in os.walk(rule["root"]):
        for f in fn:
            if f.lower().endswith(tuple(rule["ext"])):
                fp = os.path.join(dp, f)
                try:
                    st = os.stat(fp)
                except OSError:
                    continue
                if st.st_mtime < cut:
                    g = by_dir.setdefault(dp, [[], 0, 0])
                    g[0].append(fp)
                    g[1] += st.st_size
                    g[2] = max(g[2], st.st_mtime)
    out = []
    skip = re.compile(rule["skip_seg_regex"]) if rule.get("skip_seg_regex") else None
    framey = re.compile(rule["frame_dir_regex"]) if rule.get("frame_dir_regex") else None
    for d, (files, b, nw) in by_dir.items():
        segs = os.path.relpath(d, rule["root"]).split(os.sep)
        if skip and any(skip.match(x) for x in segs):
            continue
        tier = rule["tier"]
        if framey and len(files) < rule.get("min_images", 0) and not framey.search(os.path.basename(d)):
            tier = "confirm"
        out.append(apply_protect(cand(rule["id"], d, tier, "delete_files",
                                      "%d 张 >%d 天的 jpg/png（成片不动）" % (len(files), rule["days"]), b, nw, files=files), ctx))
    return out


# ---------------------------------------------------- ⑦ C 盘录屏/拆帧
def scan_c_media(rule, ctx):
    out = []
    vid_ext = (".mp4", ".mov", ".webm", ".avi", ".mkv")
    img_ext = (".jpg", ".jpeg", ".png")
    recdir = re.compile(rule["rec_dir_regex"])
    frame_name = re.compile(rule["frame_name_regex"])
    roots = dict(rule["roots"])
    if rule.get("scan_active_scratchpads"):
        troot = os.path.join(ctx.R.TEMP, "claude")
        if os.path.isdir(troot):
            for h in os.scandir(troot):
                if h.is_dir():
                    for s in os.scandir(h.path):
                        if s.is_dir() and s.name.lower() in ctx.active_sessions:
                            roots[s.path] = os.path.join(r"D:\KB_录屏过程稿\_C盘搬来\scratchpad", s.name[:8])
    for root, dest_root in roots.items():
        if not os.path.isdir(root):
            continue
        any_video = any(inside(root, r) for r in rule.get("any_video_roots", []))
        deadline = time.time() + rule["time_budget_s"]
        for dp, dn, fn in os.walk(root):
            if time.time() > deadline:
                out.append(cand(rule["id"], root, "confirm", "report_only", "扫描超时，只扫了一部分"))
                break
            dn[:] = [d for d in dn if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
            imgs, frames, vids, vbytes, b, nw = 0, 0, 0, 0, 0, 0
            looks_rec = bool(recdir.search(os.path.basename(dp)))
            for f in fn:
                fl = f.lower()
                if not fl.endswith(img_ext + vid_ext):
                    continue
                try:
                    st = os.stat(os.path.join(dp, f))
                except OSError:
                    continue
                if fl.endswith(img_ext):
                    imgs += 1
                    frames += bool(frame_name.search(f))
                    b += st.st_size
                elif looks_rec or any_video:
                    vids += 1
                    vbytes += st.st_size
                    b += st.st_size
                nw = max(nw, st.st_mtime)
            frame_like = looks_rec or (imgs > 0 and frames / imgs >= rule["frame_name_min_ratio"])
            if (imgs >= rule["min_images"] and frame_like) or vbytes >= rule["min_video_mb"] * 1024 ** 2:
                rel = os.path.relpath(dp, root)
                dest = os.path.normpath(os.path.join(dest_root, rel))
                out.append(cand(rule["id"], dp, rule["tier"], "move_dir",
                                "C 盘上的录屏/拆帧：图 %d 张、视频 %d 个 → 建议搬 %s" % (imgs, vids, dest), b, nw, dest=dest))
    return out


# ---------------------------------------------------- ⑧⑨ 备份/归档
def scan_keep_newest(rule, ctx):
    root = rule["root"]
    if not os.path.isdir(root):
        return []
    ents = sorted((e for e in os.scandir(root)), key=lambda e: e.stat().st_mtime, reverse=True)
    out = []
    for i, e in enumerate(ents):
        m = walk_meta(e.path) if e.is_dir() else {"bytes": e.stat().st_size, "newest": e.stat().st_mtime, "reparse": []}
        tier = "keep" if i < rule["keep"] else rule["tier"]
        out.append(apply_protect(cand(rule["id"], e.path, tier, "delete_tree" if e.is_dir() else "delete_file",
                                      "按时间第 %d 份（留最新 %d 份）" % (i + 1, rule["keep"]), m["bytes"], m["newest"],
                                      reparse=m.get("reparse", [])), ctx))
    return out


def scan_glob_age(rule, ctx):
    root, rx = rule["root"], re.compile(rule["name_regex"])
    out = []
    if not os.path.isdir(root):
        return out
    for e in os.scandir(root):
        if not rx.search(e.name):
            continue
        m = walk_meta(e.path) if e.is_dir() else {"bytes": e.stat().st_size, "newest": e.stat().st_mtime, "reparse": []}
        idle = ctx.idle_days(m["newest"])
        tier = rule["tier"] if idle >= rule["idle_days"] else "keep"
        out.append(apply_protect(cand(rule["id"], e.path, tier, "delete_tree" if e.is_dir() else "delete_file",
                                      "%s；闲置 %.1f 天" % (rule["desc"], idle), m["bytes"], m["newest"],
                                      reparse=m.get("reparse", [])), ctx))
    return out


SCANNERS = {"claude_jsonl": scan_claude_jsonl, "claude_temp_sessions": scan_claude_temp, "rec_dirs": scan_rec_dirs,
            "rec_frames": scan_rec_frames, "c_media": scan_c_media, "keep_newest": scan_keep_newest,
            "glob_age": scan_glob_age}


def do_scan(R, only=None, ctx=None):
    t0 = time.time()
    ctx = ctx or Ctx(R)
    by_kind = {r["kind"]: r for r in R.RULES}
    cands, errors = [], []
    for r in R.RULES:
        if only and r["id"] not in only:
            continue
        if r["kind"] in ("worktrees", "process_dirs"):
            continue
        drives = getattr(R, "SCAN_DRIVES", None)
        if drives:
            if "root" in r and drive_of(r["root"]) not in drives:
                continue
            if "roots" in r:
                roots = {p:v for p,v in r["roots"].items() if drive_of(p) in drives}
                if not roots:
                    continue
                r = dict(r, roots=roots)
        try:
            cands += SCANNERS[r["kind"]](r, ctx)
        except Exception as e:
            errors.append("%s: %s" % (r["id"], e))
    if {"worktrees", "process_dirs"} <= by_kind.keys() and (not only or {"agent_process_dir", "x3_worktree"} & set(only)):
        try:
            cands += scan_worktrees_and_dirs(by_kind, ctx)
        except Exception as e:
            errors.append("worktrees/process_dirs: %s" % e)
    res = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "secs": round(time.time() - t0),
           "scan_drives": sorted(getattr(R, "SCAN_DRIVES", [])),
           "free_gb": {d: round(free_gb(d) or 0, 2) for d in R.THRESHOLDS_GB},
           "active_sessions": sorted(ctx.active_sessions), "protect_mentions": len(ctx.mentions),
           "notes": ctx.notes, "errors": errors, "candidates": cands}
    return res, ctx


# ============================================================ 输出
def drive_of(p):
    return p[:2].upper()


def summary(cands):
    s = {}
    for c in cands:
        k = (drive_of(c["path"]), c["tier"])
        s[k] = s.get(k, 0) + c["bytes"]
    return s


def render_md(res, R, title="三盘清理扫描"):
    cands = res["candidates"]
    L = ["# %s %s" % (title, res["time"]), "",
         "可用空间：" + "　".join("%s %.1fG（线 %dG）" % (d, res["free_gb"][d], R.THRESHOLDS_GB[d]) for d in R.THRESHOLDS_GB),
         "扫描耗时 %ss；活跃会话 %d 个；保护路径 %d 条。" % (res["secs"], len(res["active_sessions"]), res["protect_mentions"]), ""]
    s = summary(cands)
    L += ["| 盘 | 可直接删 | 需确认 | 保留 |", "|---|---:|---:|---:|"]
    for d in sorted({drive_of(c["path"]) for c in cands}):
        L.append("| %s | %.2fG | %.2fG | %.2fG |" % (d, s.get((d, "auto"), 0) / GB, s.get((d, "confirm"), 0) / GB,
                                                  s.get((d, "keep"), 0) / GB))
    for e in res["errors"]:
        L.append("\n❌ 规则出错：" + e)
    for n in res.get("notes", []):
        L.append("\n⚠ " + n)
    for tier in ("auto", "confirm", "keep"):
        rows = sorted([c for c in cands if c["tier"] == tier], key=lambda c: -c["bytes"])
        if tier == "keep":
            rows = [c for c in rows if c["bytes"] >= 0.05 * GB]
        L += ["", "## %s（%d 项，%.2fG）" % (TIER_NAME[tier], len(rows), sum(c["bytes"] for c in rows) / GB), "",
              "| 路径 | GB | 规则 | 最后写入 | 动作 | 理由 |", "|---|---:|---|---|---|---|"]
        for c in rows:
            L.append("| `%s` | %.2f | %s | %s | %s | %s |" % (c["path"], c["bytes"] / GB, c["rule"], c["newest_s"],
                                                           c["action"], c["reason"].replace("|", "/")))
    L += ["", "## 只给建议的大项（用户定）", ""] + ["- `%s`：%s" % h for h in R.MANUAL_HINTS]
    return "\n".join(L) + "\n"


def write_out(name, res, md, R):
    os.makedirs(R.REPORT_DIR, exist_ok=True)
    json.dump(res, io.open(os.path.join(R.REPORT_DIR, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    io.open(os.path.join(R.REPORT_DIR, name + ".md"), "w", encoding="utf-8").write(md)
    return os.path.join(R.REPORT_DIR, name + ".md")


# ============================================================ 执行（只有 --execute 才会走到真删）
class Refuse(Exception):
    pass


def check_deletable(path, R):
    n = norm(path)
    parts = n.split(os.sep)
    if len(parts) < 2 or len(n) <= 3:
        raise Refuse("拒绝删盘符根")
    if not any(n.startswith(norm(r)) for r in R.DELETE_ALLOWED_ROOTS):
        raise Refuse("不在允许删除的根下")
    for nv in (norm(x) for x in R.PROTECT["never_touch"]):
        if n == nv or n.startswith(nv + os.sep) or nv.startswith(n + os.sep):
            raise Refuse("命中永不触碰清单 " + nv)


def unlink_reparse_points(path, log):
    """找出 path 下所有 junction/symlink，只拆链接本身（不跟随）。返回拆掉的数量。"""
    m = walk_meta(path)
    for rp in sorted(m["reparse"], key=len, reverse=True):
        try:
            try:                            # 目录 junction / 目录 symlink（含目标已不存在的断链）：RemoveDirectoryW 只删链接
                os.rmdir(rp)
            except OSError:
                os.unlink(rp)               # 文件 symlink
            log.append("unlink " + rp)
        except OSError as e:
            raise Refuse("拆链接失败 %s：%s" % (rp, e))
    if walk_meta(path)["reparse"]:
        raise Refuse("拆完仍有 reparse point，停止")
    return len(m["reparse"])


def _onexc(func, p, exc):
    try:
        os.chmod(p, stat.S_IWRITE)
        func(p)
    except OSError:
        raise exc


def safe_delete(path, R, log):
    check_deletable(path, R)
    st = os.lstat(path)
    if is_reparse(st):                       # 候选本身就是 junction：只拆链接
        try:
            os.rmdir(path)
        except OSError:
            os.unlink(path)
        log.append("unlink(self) " + path)
        return
    if stat.S_ISREG(st.st_mode):
        os.remove(path)
        log.append("delete(file) " + path)
        return
    unlink_reparse_points(path, log)
    shutil.rmtree(path, onexc=_onexc)
    if os.path.exists(path):
        raise Refuse("rmtree 后仍有残留")


def execute(c, R, ctx, log):
    # 执行前复核：保护条件重新判一遍（进程 / 活跃会话 / 归属文件已在 ctx 里刷新过）
    a = c["action"]
    targets = c["items"] if a == "move_items" else [c["path"]]
    for t in targets:   # move_items 的候选单位是项目目录（含 memory），按单个会话文件复核
        why = ctx.protect_reason(t, [c.get("branch")])
        if why:
            raise Refuse("执行前复核命中保护：" + why)
    if a == "delete_tree":
        if os.path.isdir(c["path"]) and c.get("newest") and walk_meta(c["path"])["newest"] > c["newest"] + 1:
            raise Refuse("扫描后又有新写入")
        wts = c.get("worktrees") or []
        for w in wts:
            remove_worktree(w, R, log)
        safe_delete(c["path"], R, log)
    elif a == "worktree_remove":
        remove_worktree(c["path"], R, log)
    elif a in ("delete_files",):
        for f in c["files"]:
            check_deletable(f, R)
            if os.path.isfile(f) and not is_reparse(os.lstat(f)):
                os.remove(f)
    elif a == "delete_file":
        check_deletable(c["path"], R)
        os.remove(c["path"])
    elif a == "move_items":
        for it in c["items"]:
            dst = os.path.join(c["dest"], os.path.relpath(it, c["src_root"]))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            verified_archive(it, dst, R, log)
    else:
        raise Refuse("动作 %s 不支持自动执行" % a)


def verified_archive(src, dst, R, log):
    """Copy first, verify all bytes and unchanged source, then remove only source."""
    def fingerprint(path):
        if is_reparse(os.lstat(path)):
            raise Refuse("归档源/目标是链接 " + path)
        files = []
        if os.path.isdir(path):
            meta = walk_meta(path)
            if meta["errors"] or meta["reparse"] or meta["gits"]:
                raise Refuse("归档树不完整或包含链接/仓库 " + path)
            for dp, _, fn in os.walk(path, followlinks=False):
                files.extend(os.path.join(dp, f) for f in fn)
        else:
            files = [path]
        result = {}
        for fp in files:
            before = os.stat(fp)
            h = hashlib.sha256()
            with open(fp, "rb") as fh:
                for block in iter(lambda: fh.read(1024 * 1024), b""):
                    h.update(block)
            after = os.stat(fp)
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise Refuse("归档读取中源文件变化 " + fp)
            result[os.path.relpath(fp, path)] = (after.st_size, h.hexdigest(), after.st_mtime_ns)
        return result

    for path in (src, dst):
        parent = os.path.dirname(os.path.abspath(path))
        while os.path.dirname(parent) != parent:
            if is_reparse(os.lstat(parent)):
                raise Refuse("归档祖先是链接 " + parent)
            parent = os.path.dirname(parent)
    before = fingerprint(src)
    required = sum(row[0] for row in before.values())
    if not os.path.lexists(dst):
        if shutil.disk_usage(os.path.dirname(dst)).free < required + 512 * 1024**2:
            raise Refuse("归档目标盘余量不足，保留源 " + src)
        if os.path.isdir(src):
            shutil.copytree(src, dst, copy_function=shutil.copy2)
        else:
            shutil.copy2(src, dst)
    target = fingerprint(dst)
    if {k: v[:2] for k, v in before.items()} != {k: v[:2] for k, v in target.items()}:
        raise Refuse("归档SHA校验失败，保留源与目标 " + src)
    if fingerprint(src) != before:
        raise Refuse("归档校验后源发生变化，保留源 " + src)
    # Only this exact verified session item receives a local allowed-root entry.
    from types import SimpleNamespace
    local = SimpleNamespace(**vars(R))
    local.DELETE_ALLOWED_ROOTS = list(R.DELETE_ALLOWED_ROOTS) + [src]
    check_deletable(src, local)
    if os.path.isdir(src):
        safe_delete(src, local, log)
    else:
        os.remove(src)
    log.append("archive SHA256 PASS files=%d bytes=%d %s -> %s" % (len(before), required, src, dst))


def remove_worktree(path, R, log):
    if not os.path.isdir(path):
        return
    unlink_reparse_points(path, log)       # 服务端 make-links 的 junction 先拆，免得 remove 顺链删穿主仓
    rc, _, err = git(R.X3_REPO, "worktree", "remove", "--force", path, timeout=900)
    log.append("git worktree remove %s rc=%d %s" % (path, rc, err.strip()[-120:]))
    _, lst, _ = git(R.X3_REPO, "worktree", "list", "--porcelain")
    if norm(path) in {norm(l[9:]) for l in lst.splitlines() if l.startswith("worktree ")}:
        raise Refuse("worktree 仍登记在册")
    if os.path.exists(path):
        safe_delete(path, R, log)
    git(R.X3_REPO, "worktree", "prune")


# ============================================================ 子命令
def cmd_scan(a, R):
    if a.drive:
        R.SCAN_DRIVES = {a.drive}
    res, _ = do_scan(R, a.only)
    md = render_md(res, R)
    f = write_out("scan_latest", res, md, R)
    print_summary(res)
    print("清单：", f)


def print_summary(res):
    s = summary(res["candidates"])
    for d in sorted({k[0] for k in s}):
        print("%s 可直接删 %.2fG ｜需确认 %.2fG ｜保留 %.2fG" % (d, s.get((d, "auto"), 0) / GB, s.get((d, "confirm"), 0) / GB,
                                                       s.get((d, "keep"), 0) / GB))
    for e in res["errors"]:
        print("ERR", e)


def cmd_auto(a, R):
    approval_path = getattr(a, "approved_plan", None)
    approved = None
    if approval_path:
        with open(approval_path, encoding="utf-8-sig") as fh:
            approval = json.load(fh)
        if approval.get("schema") == "competitor_deep_exact_approval_v1":
            from disk_cleanup_deep_exact import run as run_deep_exact
            return run_deep_exact(a, approval, R)
        if approval.get("schema") == "competitor_render_exact_approval_v1":
            from disk_cleanup_exact_media import run as run_exact_media
            return run_exact_media(a, approval, R)
        if not approval.get("authority") or not approval.get("approved_paths"):
            raise Refuse("批准清单缺少authority/approved_paths")
        with open(approval["frozen_plan"], "rb") as fh:
            raw = fh.read()
        if hashlib.sha256(raw).hexdigest() != approval["frozen_sha256"]:
            raise Refuse("冻结计划SHA变化")
        frozen = json.loads(raw)
        rows = frozen.get("auto_proposal", frozen.get("candidates", []))
        index = {norm(c["path"]): c for c in rows if c["tier"] == "auto"}
        approved = {}
        for path in approval["approved_paths"]:
            key = norm(path)
            if key not in index:
                raise Refuse("批准路径不在冻结auto清单 " + path)
            approved[key] = index[key]
        ctx = Ctx(R)
        # Explicit exact-path approval supersedes mentions produced by its review.
        # Unity owner records, live processes, dates and fresh file checks remain.
        ctx.mentions = {p: why for p, why in ctx.mentions.items()
                        if not (why.startswith("活跃会话") and any(inside(p, root) for root in approved))}
        res, ctx = do_scan(R, a.only, ctx)
        res["approval"] = approval
        selected = []
        for c in res["candidates"]:
            old = approved.get(norm(c["path"]))
            if not old:
                continue
            if c["action"] != old["action"] or c["rule"] != old["rule"]:
                raise Refuse("批准项目动作或规则变化 " + c["path"])
            if c["action"] == "move_items":
                allowed = {norm(p) for p in old["items"]}
                c["items"] = [p for p in c["items"] if norm(p) in allowed]
                if norm(c["dest"]) != norm(old["dest"]) or not c["items"]:
                    raise Refuse("冻结归档目标变化或无旧项目 " + c["path"])
            elif c["bytes"] != old["bytes"] or c["newest"] > old["newest"] + 1:
                c["tier"], c["reason"] = "keep", "冻结后内容/最新写入变化，保留；" + c["reason"]
            selected.append(c)
        res["approved_not_found"] = [c["path"] for key, c in approved.items()
                                     if key not in {norm(c["path"]) for c in selected}]
        res["candidates"] = selected
    else:
        res, ctx = do_scan(R, a.only)
    todo = sorted([c for c in res["candidates"] if c["tier"] == "auto"], key=lambda c: -c["bytes"])
    mode = "execute" if a.execute else "dry-run"
    log, done = [], []
    for c in todo:
        if not a.execute:
            c["result"] = "dry-run（未执行）"
            continue
        try:
            execute(c, R, ctx, log)
            c["result"] = "done"
            done.append(c)
        except Exception as e:
            c["result"] = "跳过：%s" % e
    res["mode"] = mode
    res["after_free_gb"] = {d: round(free_gb(d) or 0, 2) for d in R.THRESHOLDS_GB}
    L = ["# 三盘自动清理（%s）%s" % (mode, res["time"]), "",
         "可用：" + "　".join("%s %.1f→%.1fG" % (d, res["free_gb"][d], res["after_free_gb"][d]) for d in R.THRESHOLDS_GB), "",
         "「可直接删」%d 项，合计 %.2fG（%s）" % (len(todo), sum(c["bytes"] for c in todo) / GB,
                                         "已执行 %d 项" % len(done) if a.execute else "dry-run 未删任何东西"), "",
         "| 路径 | GB | 规则 | 动作 | 结果 | 理由 |", "|---|---:|---|---|---|---|"]
    for c in todo:
        L.append("| `%s` | %.2f | %s | %s | %s | %s |" % (c["path"], c["bytes"] / GB, c["rule"], c["action"], c["result"],
                                                       c["reason"].replace("|", "/")))
    if log:
        L += ["", "## 执行日志", ""] + ["- " + x for x in log]
    name = "auto_%s_latest" % ("run" if a.execute else "dryrun")
    f = write_out(name, res, "\n".join(L) + "\n", R)
    with io.open(os.path.join(R.REPORT_DIR, "auto_log.txt"), "a", encoding="utf-8") as fh:
        fh.write("%s %s items=%d bytes=%.2fG done=%d\n" % (res["time"], mode, len(todo), sum(c["bytes"] for c in todo) / GB,
                                                         len(done)))
    print("可直接删 %d 项 %.2fG（%s）" % (len(todo), sum(c["bytes"] for c in todo) / GB, mode))
    print("清单：", f)


def cmd_report(a, R):
    free = {d: free_gb(d) for d in R.THRESHOLDS_GB}
    low = [d for d, g in free.items() if g is not None and g < R.THRESHOLDS_GB[d]]
    jf = os.path.join(R.REPORT_DIR, "scan_latest.json")
    res = None
    if os.path.exists(jf) and time.time() - os.path.getmtime(jf) < R.SCAN_REUSE_HOURS * 3600:
        res = json.load(io.open(jf, encoding="utf-8"))
    elif low or a.force or a.dry_run:
        res, _ = do_scan(R)
        write_out("scan_latest", res, render_md(res, R), R)
    cands = res["candidates"] if res else []
    cmedia = [c for c in cands if c["rule"] == "c_media"]
    cmedia_gb = sum(c["bytes"] for c in cmedia) / GB
    if not (low or a.force or cmedia_gb >= R.C_MEDIA_ALERT_GB):
        print("三盘都在线以上：" + " ".join("%s %.1fG" % (d, g or 0) for d, g in free.items()))
        return
    top = sorted([c for c in cands if c["tier"] in ("auto", "confirm") and c["rule"] != "c_media"],
                 key=lambda c: -c["bytes"])[:R.ALERT_TOP_N]
    L = ["# 磁盘空间预警 %s" % datetime.datetime.now().strftime("%m-%d %H:%M"), ""]
    L += ["- %s 可用 **%.1fG**（线 %dG）%s" % (d, g or 0, R.THRESHOLDS_GB[d], " ⚠" if d in low else "") for d, g in free.items()]
    s = summary(cands)
    L += ["", "按规则可直接删：" + "，".join("%s %.1fG" % (d, s.get((d, "auto"), 0) / GB) for d in R.THRESHOLDS_GB) +
          "（`disk_cleanup.py auto --execute`）", "", "## 前 %d 大候选" % len(top), ""]
    for i, c in enumerate(top, 1):
        L.append("%d. 【%s】%.1fG `%s` — %s" % (i, TIER_NAME[c["tier"]], c["bytes"] / GB, c["path"], c["reason"][:80]))
    if cmedia:
        L += ["", "## C 盘上的录屏/拆帧 %.1fG（应放 D:\\KB_录屏过程稿）" % cmedia_gb, ""]
        L += ["- %.2fG `%s`" % (c["bytes"] / GB, c["path"]) for c in sorted(cmedia, key=lambda c: -c["bytes"])[:5]]
    L += ["", "完整清单：`%s`" % os.path.join(R.REPORT_DIR, "scan_latest.md")]
    md = "\n".join(L) + "\n"
    f = os.path.join(R.REPORT_DIR, "report_latest.md")
    os.makedirs(R.REPORT_DIR, exist_ok=True)
    io.open(f, "w", encoding="utf-8").write(md)
    if a.dry_run:
        print(md)
        print("(dry-run：未发送钉钉)")
        return
    rc, out, err = run([sys.executable, R.DINGTALK_SCRIPT, f, "--title", "磁盘空间预警"], timeout=120)
    print("钉钉发送", "成功" if rc == 0 else "失败 rc=%d %s" % (rc, (out + err)[-300:]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rules", default=None, help="规则文件，默认同目录 disk_cleanup_rules.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--only", nargs="*", help="只跑这些规则 id")
    s.add_argument("--drive", choices=["C:", "D:", "E:"], help="只扫描指定盘的候选；保护上下文和共享Git元数据仍读取")
    s = sub.add_parser("auto")
    s.add_argument("--execute", action="store_true", help="真执行；不带就是 dry-run")
    s.add_argument("--only", nargs="*")
    s.add_argument("--approved-plan", help="含冻结计划SHA、authority、approved_paths的精确批准清单")
    s = sub.add_parser("owned-stage-cleanup", help="仅回退精确清理适配器中断时自建的复制临时文件")
    s.add_argument("--approved-plan", required=True)
    s.add_argument("--failed-receipt", required=True)
    s.add_argument("--execute", action="store_true")
    s = sub.add_parser("approved-repo", help="明确批准的仓内精确清单；默认只复核并冻结SHA，不走默认auto规则")
    s.add_argument("--plan", required=True)
    s.add_argument("--metadata", required=True)
    s.add_argument("--baseline", required=True)
    s.add_argument("--owner-file", required=True)
    s.add_argument("--authority", required=True)
    s.add_argument("--session", required=True)
    s.add_argument("--output", required=True)
    s.add_argument("--manifest-sha256", help="execute必须绑定上一步落盘manifest SHA")
    s.add_argument("--execute", action="store_true")
    s = sub.add_parser("render-deep-plan", help="竞品深度清理只读盘点/精确计划，不执行删除")
    s.add_argument("--phase", choices=["inventory", "analyze"], required=True)
    s.add_argument("--output", required=True)
    s = sub.add_parser("report")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--force", action="store_true", help="不管阈值都发")
    a = ap.parse_args()
    R = load_rules(a.rules)
    if a.cmd == "owned-stage-cleanup":
        import disk_cleanup_deep_exact
        with open(a.approved_plan, encoding="utf-8-sig") as f:
            approval = json.load(f)
        disk_cleanup_deep_exact.cleanup_owned_partial(approval, a.failed_receipt, R, a.execute)
        return
    if a.cmd == "render-deep-plan":
        import disk_render_deep_audit
        if a.phase == "inventory":
            disk_render_deep_audit.inventory(a.output)
        else:
            disk_render_deep_audit.analyze(a.output)
        return
    if a.cmd == "approved-repo":
        import disk_cleanup_repo_plan
        disk_cleanup_repo_plan.run_command(a, R, sys.modules[__name__])
        return
    {"scan": cmd_scan, "auto": cmd_auto, "report": cmd_report}[a.cmd](a, R)


if __name__ == "__main__":
    main()
