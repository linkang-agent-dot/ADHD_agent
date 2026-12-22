# -*- coding: utf-8 -*-
"""disk_watch_helper：给 Sonnet 磁盘监控（disk_watch_sonnet.ps1）用的「事实采集 + 带闸门的执行」。

为什么单独一个脚本：删除/搬迁的规则必须写死在代码里，Sonnet 只负责调用、判断和写报告；
它就算判断错，执行子命令也会在动手前把全部条件重新核一遍，不满足就拒绝（exit 3）。

子命令（都输出 JSON，中文不转义）:
  facts                 三盘余量 + D/E:\\X3Worktrees 的 worktree 五条件 + 过程稿搬迁候选 + 非登记目录
  wt-remove <path>      五条件全满足才 `git -C C:/x3-project worktree remove`（拆内部链接，分支保留）
  wt-backup <path>      有未提交改动且 HEAD=已合并 MR 的 sha：diff + 未跟踪文件 tar 备份到 E:\\wt_backup_<日期>\\，不删
  wt-archive-remove <path>  有改动但闲置够久（MR 已合/关 ≥2 天；从没 MR ≥7 天）、无开着 MR、有分支、无保护：
                        先备份（E 不够落 D）并回读校验，通过后删 worktree，分支保留（2026-12-08 扩范围）
  stage-move <path>     过程稿目录 >3 天无写入 → 搬到 E:\\KB_录屏过程稿_fromD\\<同路径>，原位置留目录链接；E 搬完须 ≥15G
环境变量 DISK_WATCH_DRY=1 时，三个执行子命令一律拒绝（exit 4）。
退出码: 0=成功 3=条件不满足被拒 4=DRY 模式拒绝 2=参数错误 1=执行出错
"""
import datetime, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import disk_cleanup as DC  # noqa: E402

R = DC.load_rules()
GB = 1024 ** 3
YELLOW_GIB, RED_GIB = 15.0, 5.0
WT_ROOTS = [r"D:\X3Worktrees", r"E:\X3Worktrees"]
WT_IDLE_H = 6
STAGE_ROOTS = [(r"D:\KB_录屏过程稿", r"E:\KB_录屏过程稿_fromD"),
               (r"D:\KB_广告过程稿", r"E:\KB_录屏过程稿_fromD\_KB_广告过程稿")]
STAGE_IDLE_D = 3
STAGE_MAX_DEPTH = 3
E_KEEP_GIB = 15.0
BACKUP_MARGIN_GIB = 1.0
HOOK_RE = re.compile(R.HOOK_NOISE_REGEX)
DATE_RE = re.compile(r"(20\d\d)[-./]?(\d\d)[-./]?(\d\d)")
NOW = time.time()
TODAY = datetime.date.today()


def make_ctx():
    """disk_cleanup 的保护上下文；去掉本工具自己的调用链（bash -c / python 命令行里带着目标路径，会被误判成占用）。"""
    ctx = DC.Ctx(R)
    ctx.procs = [x for x in ctx.procs if "disk_watch_helper.py" not in x[2]]
    return ctx


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(code)


def free_gib(d):
    v = DC.free_gb(d)
    return None if v is None else round(v, 1)


def drives():
    res = {}
    for d in ("C:", "D:", "E:"):
        f = free_gib(d)
        lvl = "?" if f is None else ("红" if f < RED_GIB else ("黄" if f < YELLOW_GIB else "绿"))
        res[d] = {"free_gib": f, "level": lvl}
    return res


# ------------------------------------------------------------------ worktree
def registered_worktrees():
    rc, txt, err = DC.git(R.X3_REPO, "worktree", "list", "--porcelain", timeout=120)
    if rc != 0:
        raise RuntimeError("git worktree list 失败：" + err[-200:])
    res, cur = [], {}
    for line in txt.splitlines() + [""]:
        if not line:
            if cur:
                res.append(cur)
            cur = {}
            continue
        k, _, v = line.partition(" ")
        cur[k] = v if v else True
    out_ = []
    for f in res:
        p = os.path.normpath(f.get("worktree", ""))
        if any(DC.inside(p, r) for r in WT_ROOTS):
            out_.append({"path": p, "head": f.get("HEAD", ""),
                         "branch": f["branch"].replace("refs/heads/", "") if isinstance(f.get("branch"), str) else "",
                         "locked": bool(f.get("locked"))})
    return out_


def gitlab_get(path):
    tok = os.environ.get(R.GITLAB["token_env"])
    if not tok:
        raise RuntimeError("没有环境变量 " + R.GITLAB["token_env"])
    url = "%s/projects/%d/%s" % (R.GITLAB["api"], R.GITLAB["project"], path)
    req = urllib.request.Request(url, headers={"PRIVATE-TOKEN": tok})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def mrs_for_head(head, branch):
    """返回 sha==HEAD 的 MR 列表；查询失败返回字符串错误。"""
    found, errs = {}, []
    try:
        for m in gitlab_get("repository/commits/%s/merge_requests" % head) or []:
            found[m["iid"]] = m
    except Exception as e:
        errs.append("commit查MR失败 %s" % str(e)[:80])
    if branch:
        try:
            for m in gitlab_get("merge_requests?state=all&per_page=20&source_branch=" +
                                urllib.parse.quote(branch, safe="")) or []:
                found.setdefault(m["iid"], m)
        except Exception as e:
            errs.append("分支查MR失败 %s" % str(e)[:80])
    if not found and len(errs) == (2 if branch else 1):
        return "ERR " + "；".join(errs)
    return [{"iid": m["iid"], "state": m["state"], "target": m.get("target_branch"), "source": m.get("source_branch")}
            for m in found.values() if (m.get("sha") or "") == head]


def read_keep(p):
    f = os.path.join(p, ".keep")
    if not os.path.isfile(f):
        return None
    try:
        txt = io.open(f, encoding="utf-8", errors="replace").read()
    except OSError:
        txt = ""
    m = DATE_RE.search(txt)
    if not m:
        return {"active": True, "until": None, "text": txt.strip()[:120], "note": ".keep 没写日期，按一直保留"}
    try:
        until = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return {"active": True, "until": m.group(0), "text": txt.strip()[:120], "note": ".keep 日期写错，按保留"}
    return {"active": until >= TODAY, "until": until.isoformat(), "text": txt.strip()[:120]}


def wt_facts(w, ctx, with_mr=True):
    p = w["path"]
    r = {"path": p, "name": os.path.basename(p), "branch": w.get("branch") or "(detached)", "head": w["head"][:11],
         "exists": os.path.isdir(p)}
    if not r["exists"]:
        r.update(eligible=False, fails=["目录不存在（登记残留，可 git worktree prune）"])
        return r
    rc, gd, _ = DC.git(p, "rev-parse", "--absolute-git-dir", timeout=60)
    gd = gd.strip()
    mid = [x for x in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "REBASE_HEAD", "rebase-merge", "rebase-apply",
                       "index.lock") if rc == 0 and os.path.exists(os.path.join(gd, x))]
    git_act = max([os.path.getmtime(os.path.join(gd, x)) for x in ("HEAD", "logs/HEAD")
                   if rc == 0 and os.path.exists(os.path.join(gd, x))] or [0])
    rc2, st, _ = DC.git(p, "status", "--porcelain=v1", "-unormal", timeout=400)
    lines = [l for l in st.splitlines() if l and not HOOK_RE.search(l[3:].strip('"')) and l[3:].strip('"') != ".keep"]
    dirty = [l for l in lines if not l.startswith("??")]
    untracked = [l for l in lines if l.startswith("??")]
    meta = DC.walk_meta(p, deadline=time.time() + 150)
    newest = max(meta["newest"], git_act)
    idle_h = round((NOW - newest) / 3600, 1) if newest else None
    mrs = mrs_for_head(w["head"], w.get("branch")) if with_mr else None
    protect = ctx.protect_reason(p, [w.get("branch")])
    keep = read_keep(p)
    states = {m["state"] for m in mrs} if isinstance(mrs, list) else set()
    mr_ok = isinstance(mrs, list) and bool(states) and states <= {"merged", "closed"}
    stat_only = False
    if dirty and not untracked and rc2 == 0:
        # 2026-12-21：status 标脏但内容和 HEAD 完全一致（只是文件时间/属性变了，如爱莉希雅 591 个 M）按干净算
        rq, _, _ = DC.git(p, "diff", "--quiet", "HEAD", timeout=400)
        if rq == 0:
            stat_only, dirty = True, []
    clean = rc2 == 0 and not dirty and not untracked and not mid and rc == 0
    # 2026-12-21：HEAD 已在任一远端分支里 + 闲置 ≥ PUSHED_IDLE_H 小时，也算「提交不会丢」（原来只认 HEAD=已合 MR 的 sha，
    #   今天 5 个已推送的干净 worktree 因此一直不被清）
    rp, rb, _ = DC.git(p, "branch", "-r", "--contains", "HEAD", timeout=300)
    pushed = rp == 0 and bool(rb.strip())
    pushed_ok = bool(pushed and idle_h is not None and idle_h >= PUSHED_IDLE_H
                     and not (isinstance(mrs, list) and any(m["state"] == "opened" for m in mrs))
                     and not branch_open_mr(w.get("branch")))
    cond = {
        "1_git干净": clean,
        "2_HEAD=已合/已关MR的sha，或已在远端且闲置够久": mr_ok or pushed_ok,
        "3_6小时内无写入": (idle_h is not None and idle_h >= WT_IDLE_H and not meta["truncated"]),
        "4_无进程占用/无保护": protect is None and not w.get("locked"),
        "5_无有效.keep": not (keep and keep["active"]),
    }
    fails = []
    if rc2 != 0:
        fails.append("git status 失败")
    if mid:
        fails.append("Git 中间态 " + "/".join(mid))
    if dirty:
        fails.append("未提交改动 %d 个（已排除 .githooks），如 %s" % (len(dirty), dirty[0][:70]))
    if untracked:
        fails.append("未跟踪 %d 项，如 %s" % (len(untracked), untracked[0][3:70]))
    if isinstance(mrs, str):
        fails.append("GitLab 查询失败：" + mrs)
    elif pushed and not mr_ok and (idle_h or 0) < PUSHED_IDLE_H:
        fails.append("提交已在远端，但闲置 %s 小时 < %d 小时" % (idle_h, PUSHED_IDLE_H))
    elif not mrs and not pushed:
        fails.append("没有 sha=HEAD 的 MR，HEAD 也不在任何远端分支（有提交只在本地）")
    elif mrs and not mr_ok and not pushed:
        fails.append("MR 还开着：" + ",".join("!%s %s" % (m["iid"], m["state"]) for m in mrs))
    if not cond["3_6小时内无写入"]:
        fails.append("最近写入 %s 小时前%s" % (idle_h, "（遍历超时，按有写入算）" if meta["truncated"] else ""))
    if protect:
        fails.append("保护：" + protect)
    if w.get("locked"):
        fails.append("worktree 被 lock")
    if keep and keep["active"]:
        fails.append(".keep 保留到 %s：%s" % (keep["until"], keep.get("note") or keep["text"][:60]))
    backup_candidate = bool((not clean) and mr_ok and not mid and rc2 == 0 and (dirty or untracked))
    # 2026-12-08 扩范围「先备份再删」：有改动但已闲置够久的 worktree，备份 diff+未跟踪文件后删（分支保留）
    #   MR 已合/已关 → 闲置 ≥ ARCHIVE_IDLE_MR_D 天；完全没有 MR → 闲置 ≥ ARCHIVE_IDLE_NOMR_D 天；MR 还开着 → 永远不动
    idle_d = (idle_h or 0) / 24
    open_mr = isinstance(mrs, list) and any(m["state"] == "opened" for m in mrs)
    if not open_mr and branch_open_mr(w.get("branch")):
        open_mr = True
    a_fails = []
    if clean:
        a_fails.append("本来就干净（走五条件删除）")
    if rc2 != 0 or mid or rc != 0:
        a_fails.append("git 状态异常/中间态")
    if isinstance(mrs, str):
        a_fails.append("GitLab 查询失败")
    if open_mr:
        a_fails.append("有开着的 MR")
    need_d = ARCHIVE_IDLE_MR_D if mr_ok else ARCHIVE_IDLE_NOMR_D
    if meta["truncated"] or idle_h is None or idle_d < need_d:
        a_fails.append("闲置 %.1f 天 < %d 天" % (idle_d, need_d))
    if not cond["4_无进程占用/无保护"]:
        a_fails.append("有保护/占用")
    if not cond["5_无有效.keep"]:
        a_fails.append(".keep 有效")
    if not w.get("branch") and not pushed:
        a_fails.append("detached HEAD 且提交不在远端（删了提交可能丢）")
    r.update(cond=cond, eligible=all(cond.values()), fails=fails, idle_h=idle_h,
             size_gib=round(meta["bytes"] / GB, 2), mrs=mrs, keep=keep,
             dirty_n=len(dirty), untracked_n=len(untracked), stat_only=stat_only, pushed=pushed,
             backup_candidate=backup_candidate,
             archive_eligible=not a_fails, archive_fails=a_fails, archive_need_idle_d=need_d)
    return r


PUSHED_IDLE_H = 24      # HEAD 已在远端分支的干净 worktree：闲置 24 小时可删（分支保留）
ARCHIVE_IDLE_MR_D = 2     # MR 已合/已关但留着改动：闲置 2 天后备份再删
ARCHIVE_IDLE_NOMR_D = 7   # 从没提过 MR：闲置 7 天后备份再删


def branch_open_mr(branch):
    """该分支名下是否有任何开着的 MR（不要求 sha==HEAD）；查不到按「有」处理，宁可不删。"""
    if not branch:
        return False
    try:
        ms = gitlab_get("merge_requests?state=opened&per_page=5&source_branch=" + urllib.parse.quote(branch, safe=""))
        return bool(ms)
    except Exception:
        return True


def unregistered_dirs(reg_paths):
    res = []
    regs = {DC.norm(p) for p in reg_paths}
    for root in WT_ROOTS:
        if not os.path.isdir(root):
            continue
        for e in os.scandir(root):
            if not e.is_dir(follow_symlinks=False) or e.name.startswith("_") or DC.norm(e.path) in regs:
                continue
            m = DC.walk_meta(e.path, deadline=time.time() + 30)
            res.append({"path": e.path, "size_gib": round(m["bytes"] / GB, 2),
                        "idle_h": round((NOW - m["newest"]) / 3600, 1) if m["newest"] else None,
                        "truncated": m["truncated"], "note": "不是 git worktree 登记项＝非本套工具建的，不碰，只列"})
    return res


# ------------------------------------------------------------------ 过程稿
def stage_candidates(ctx, e_free):
    cands, skipped = [], []
    proj = e_free

    def visit(root, dest_root, d, depth):
        nonlocal proj
        try:
            ents = sorted(os.scandir(d), key=lambda x: x.name)
        except OSError as ex:
            skipped.append({"path": d, "why": "读不了 %s" % ex})
            return
        for e in ents:
            try:
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            if DC.is_reparse(st) or not e.is_dir(follow_symlinks=False):
                continue
            m = DC.walk_meta(e.path, deadline=time.time() + 120)
            if not m["newest"]:
                continue
            idle_d = (NOW - m["newest"]) / 86400
            if idle_d < STAGE_IDLE_D:
                if depth < STAGE_MAX_DEPTH:
                    visit(root, dest_root, e.path, depth + 1)
                continue
            dest = os.path.join(dest_root, os.path.relpath(e.path, root))
            c = {"path": e.path, "dest": dest, "size_gib": round(m["bytes"] / GB, 2), "idle_d": round(idle_d, 1)}
            why = None
            if m["truncated"] or m["errors"]:
                why = "遍历不完整"
            elif m["reparse"]:
                why = "里面有目录链接 %d 个，不自动搬" % len(m["reparse"])
            elif m["gits"]:
                why = "里面有 .git"
            elif os.path.lexists(dest):
                why = "E 上目标已存在，不合并"
            else:
                why = ctx.protect_reason(e.path)
                why = ("保护：" + why) if why else None
            if why is None and (proj is None or proj - m["bytes"] / GB < E_KEEP_GIB):
                why = "E 搬完会低于 %.0fG（现 %.1fG，需 %.2fG），只报告" % (E_KEEP_GIB, e_free or -1, m["bytes"] / GB)
            c["move_ok"] = why is None
            c["why"] = why
            if why is None:
                proj -= m["bytes"] / GB
            cands.append(c)

    for root, dest_root in STAGE_ROOTS:
        if os.path.isdir(root):
            visit(root, dest_root, root, 1)
    return cands, skipped


# ------------------------------------------------------------------ 子命令
def repo_git_facts():
    """主仓 .git 体检（2026-12-21：gc.auto=0 时一天能新写 30G）。整理由计划任务 ClaudeRepoMaint 每晚 03:30 跑 x3_repo_maint.py。"""
    rc, o, _ = DC.git(R.X3_REPO, "count-objects", "-v", timeout=300)
    d = dict(l.split(": ", 1) for l in o.splitlines() if ": " in l) if rc == 0 else {}
    r = dict(loose_gib=round(int(d.get("size", 0)) / 2 ** 20, 1), packs=int(d.get("packs", 0)),
             pack_gib=round(int(d.get("size-pack", 0)) / 2 ** 20, 1))
    r["alert"] = r["loose_gib"] > 5 or r["packs"] > 300
    try:
        last = open(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\主仓整理\log.jsonl", encoding="utf8").read().splitlines()[-1]
        j = json.loads(last)
        r["last_maint"] = dict(at=j.get("at"), result=j.get("result"), why=j.get("why"), saved_gib=j.get("saved_gib"))
    except Exception:
        r["last_maint"] = None
    return r


def cmd_facts():
    ctx = make_ctx()
    dv = drives()
    wts = [wt_facts(w, ctx) for w in registered_worktrees()]
    stage, skipped = stage_candidates(ctx, dv["E:"]["free_gib"])
    out({"at": datetime.datetime.now().isoformat(timespec="seconds"), "dry": os.environ.get("DISK_WATCH_DRY") == "1",
         "thresholds": {"yellow_lt_gib": YELLOW_GIB, "red_lt_gib": RED_GIB, "wt_idle_h": WT_IDLE_H,
                        "stage_idle_d": STAGE_IDLE_D, "e_keep_after_move_gib": E_KEEP_GIB},
         "drives": dv,
         "worktrees": wts,
         "repo_git": repo_git_facts(),
         "wt_eligible": [w["path"] for w in wts if w.get("eligible")],
         "wt_backup_candidates": [w["path"] for w in wts if w.get("backup_candidate")],
         "wt_archive_eligible": [w["path"] for w in wts if w.get("archive_eligible")],
         "unregistered_in_wt_roots": unregistered_dirs([w["path"] for w in wts]),
         "stage": stage, "stage_skipped": skipped,
         "ctx_notes": ctx.notes[:10]})


def guard_dry():
    if os.environ.get("DISK_WATCH_DRY") == "1":
        out({"ok": False, "refused": "DRY 模式，不执行"}, 4)


def find_wt(path):
    n = DC.norm(path)
    for w in registered_worktrees():
        if DC.norm(w["path"]) == n:
            return w
    out({"ok": False, "refused": "不是 D/E:\\X3Worktrees 下登记的 worktree：" + path}, 3)


def lock_probe(p):
    tmp = p.rstrip("\\/") + ".__lockprobe"
    try:
        os.rename(p, tmp)
    except OSError as e:
        return "改名探测失败（有进程占用目录内文件）：%s" % e
    try:
        os.rename(tmp, p)
    except OSError as e:
        raise RuntimeError("☠ 探测改名后改不回来：%s → %s：%s，需人工改回" % (tmp, p, e))
    return None


def cmd_wt_remove(path):
    guard_dry()
    w = find_wt(path)
    f = wt_facts(w, make_ctx())
    if not f.get("eligible"):
        out({"ok": False, "refused": "五条件复核不通过", "fails": f.get("fails"), "cond": f.get("cond")}, 3)
    why = lock_probe(w["path"])
    if why:
        out({"ok": False, "refused": why}, 3)
    log = []
    before = {d: free_gib(d) for d in ("C:", "D:", "E:")}
    try:
        DC.remove_worktree(w["path"], R, log)
    except Exception as e:
        out({"ok": False, "error": str(e), "log": log}, 1)
    rc, br, _ = DC.git(R.X3_REPO, "rev-parse", "--verify", "-q", "refs/heads/" + w["branch"]) if w.get("branch") else (0, "", "")
    out({"ok": True, "removed": w["path"], "branch_kept": w.get("branch") or "(detached，无分支)",
         "branch_ref_ok": rc == 0, "head": w["head"][:11], "size_gib": f.get("size_gib"), "mrs": f.get("mrs"),
         "free_before": before, "free_after": {d: free_gib(d) for d in ("C:", "D:", "E:")}, "log": log[-8:]})


def cmd_wt_backup(path):
    guard_dry()
    w = find_wt(path)
    f = wt_facts(w, make_ctx())
    if not f.get("backup_candidate"):
        out({"ok": False, "refused": "不是「有未提交改动且 HEAD=已合并/已关 MR sha」", "fails": f.get("fails")}, 3)
    res = do_backup(w, f)
    if not res.get("ok"):
        out(res, res.pop("_code", 1))
    out(res)


def do_backup(w, f):
    """备份 diff + 未跟踪文件。返回 dict（ok/backup/...）；同内容已备份过也算 ok 并给出位置。E 不够时落 D。"""
    p = w["path"]
    rc, diff, err = DC.run(["git", "-C", p, "diff", "HEAD", "--binary"], timeout=600)
    if rc != 0:
        return {"ok": False, "error": "git diff 失败 " + err[-200:], "_code": 1}
    rc, ut, _ = DC.git(p, "ls-files", "--others", "--exclude-standard", "-z", timeout=400)
    if rc != 0:
        return {"ok": False, "error": "git ls-files 失败", "_code": 1}
    files = [x for x in ut.split("\0") if x and not HOOK_RE.search(x)]
    size = len(diff.encode("utf-8")) + sum(os.path.getsize(os.path.join(p, x)) for x in files
                                           if os.path.isfile(os.path.join(p, x)))
    h = hashlib.sha256(diff.encode("utf-8"))
    for x in sorted(files):
        fp = os.path.join(p, x)
        h.update(("%s|%s" % (x, os.path.getsize(fp) if os.path.isfile(fp) else -1)).encode("utf-8"))
    fp_ = h.hexdigest()
    for root in BACKUP_ROOTS:
        if not os.path.isdir(root):
            continue
        for d in sorted(os.listdir(root)):
            info = os.path.join(root, d, f["name"], "info.json")
            if d.startswith("wt_backup_") and os.path.isfile(info):
                try:
                    if json.load(io.open(info, encoding="utf-8")).get("fingerprint") == fp_:
                        return {"ok": True, "skipped": "同样内容已备份过", "backup": os.path.dirname(info),
                                "fingerprint": fp_}
                except Exception:
                    pass
    root = next((r for r in BACKUP_ROOTS if size / GB + BACKUP_MARGIN_GIB <= (DC.free_gb(r[:2]) or 0)), None)
    if not root:
        return {"ok": False, "refused": "E/D 盘都不够备份（需 %.2fG + 余量 1G）" % (size / GB), "_code": 3}
    dst = os.path.join(root, "wt_backup_" + TODAY.strftime("%Y%m%d"), f["name"])
    os.makedirs(dst, exist_ok=True)
    io.open(os.path.join(dst, "diff.patch"), "w", encoding="utf-8", newline="\n").write(diff)
    with tarfile.open(os.path.join(dst, "untracked.tar"), "w") as tf:
        for x in files:
            fp = os.path.join(p, x)
            if os.path.isfile(fp):
                tf.add(fp, arcname=x)
    info = {"worktree": p, "branch": w.get("branch"), "head": w["head"], "mrs": f.get("mrs"), "fingerprint": fp_,
            "dirty_n": f.get("dirty_n"), "untracked_files": len(files), "bytes": size,
            "at": datetime.datetime.now().isoformat(timespec="seconds"),
            "restore": "git worktree add <新WT> %s；git -C <新WT> apply --binary diff.patch；tar -xf untracked.tar -C <新WT>"
                       % (w.get("branch") or w["head"]),
            "note": "备份；若由 wt-archive-remove 产生，原 worktree 已删、分支保留"}
    json.dump(info, io.open(os.path.join(dst, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 回读校验：patch 字节数一致、tar 能打开且条目数一致
    ok_patch = os.path.getsize(os.path.join(dst, "diff.patch")) == len(diff.encode("utf-8"))
    with tarfile.open(os.path.join(dst, "untracked.tar")) as tf:
        n_tar = len(tf.getnames())
    n_files = sum(1 for x in files if os.path.isfile(os.path.join(p, x)))
    if not ok_patch or n_tar != n_files:
        return {"ok": False, "error": "备份回读校验不一致 patch=%s tar=%d/%d" % (ok_patch, n_tar, n_files),
                "backup": dst, "_code": 1}
    return {"ok": True, "backup": dst, "size_mib": round(size / 1024 ** 2, 1), "untracked_files": len(files),
            "fingerprint": fp_, "worktree_kept": p}


BACKUP_ROOTS = ["E:\\", "D:\\"]


def cmd_wt_archive_remove(path):
    """扩范围（2026-12-08）：有改动、闲置够久、无开着 MR 的 worktree → 备份并回读校验通过后删除，分支保留。"""
    guard_dry()
    w = find_wt(path)
    f = wt_facts(w, make_ctx())
    if not f.get("archive_eligible"):
        out({"ok": False, "refused": "备份后删除条件不满足", "fails": f.get("archive_fails")}, 3)
    why = lock_probe(w["path"])
    if why:
        out({"ok": False, "refused": why}, 3)
    b = do_backup(w, f)
    if not b.get("ok"):
        b["refused_remove"] = "备份没成功，不删"
        out(b, b.pop("_code", 1))
    log = []
    before = {d: free_gib(d) for d in ("C:", "D:", "E:")}
    try:
        DC.remove_worktree(w["path"], R, log)
    except Exception as e:
        out({"ok": False, "error": str(e), "backup": b.get("backup"), "log": log}, 1)
    rc, _, _ = DC.git(R.X3_REPO, "rev-parse", "--verify", "-q", "refs/heads/" + w["branch"]) if w.get("branch") else (0, "", "")
    out({"ok": True, "removed": w["path"], "backup": b.get("backup"), "branch_kept": w.get("branch") or "(detached)",
         "branch_ref_ok": rc == 0, "head": w["head"][:11], "size_gib": f.get("size_gib"), "idle_h": f.get("idle_h"),
         "dirty_n": f.get("dirty_n"), "untracked_n": f.get("untracked_n"), "mrs": f.get("mrs"),
         "free_before": before, "free_after": {d: free_gib(d) for d in ("C:", "D:", "E:")}, "log": log[-8:]})


def cmd_stage_move(path):
    guard_dry()
    src = os.path.normpath(path)
    pair = next(((r, d) for r, d in STAGE_ROOTS if DC.inside(src, r) and DC.norm(src) != DC.norm(r)), None)
    if not pair:
        out({"ok": False, "refused": "不在过程稿根目录下：" + src}, 3)
    if not os.path.isdir(src) or DC.is_reparse(os.lstat(src)):
        out({"ok": False, "refused": "不存在或已是链接"}, 3)
    m = DC.walk_meta(src, deadline=time.time() + 300)
    idle_d = (NOW - m["newest"]) / 86400 if m["newest"] else 0
    if m["truncated"] or m["errors"] or m["reparse"] or m["gits"]:
        out({"ok": False, "refused": "遍历不完整/含链接/含 .git"}, 3)
    if idle_d < STAGE_IDLE_D:
        out({"ok": False, "refused": "%.1f 天内有写入" % idle_d}, 3)
    why = make_ctx().protect_reason(src)
    if why:
        out({"ok": False, "refused": "保护：" + why}, 3)
    dst = os.path.join(pair[1], os.path.relpath(src, pair[0]))
    if os.path.lexists(dst):
        out({"ok": False, "refused": "E 上目标已存在：" + dst}, 3)
    e_free = DC.free_gb("E:") or 0
    if e_free - m["bytes"] / GB < E_KEEP_GIB:
        out({"ok": False, "refused": "E 搬完会低于 %.0fG（现 %.1fG，需 %.2fG）" % (E_KEEP_GIB, e_free, m["bytes"] / GB)}, 3)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    log = []
    try:
        DC.verified_archive(src, dst, R, log)
    except Exception as e:
        out({"ok": False, "error": "搬迁失败（源保留）：%s" % e, "log": log}, 1)
    r = subprocess.run(["cmd", "/c", "mklink", "/J", src, dst], capture_output=True, text=True)
    linked = r.returncode == 0 and os.path.isdir(src) and DC.is_reparse(os.lstat(src))
    out({"ok": linked, "moved": src, "to": dst, "size_gib": round(m["bytes"] / GB, 2), "junction": linked,
         "warn": None if linked else "☠ 已搬到 E 但原位置链接没建成，需人工 mklink /J", "log": log[-3:]},
        0 if linked else 1)


def main():
    if len(sys.argv) < 2:
        out({"error": __doc__}, 2)
    c = sys.argv[1]
    try:
        if c == "facts":
            cmd_facts()
        elif c in ("wt-remove", "wt-backup", "wt-archive-remove", "stage-move") and len(sys.argv) == 3:
            {"wt-remove": cmd_wt_remove, "wt-backup": cmd_wt_backup, "wt-archive-remove": cmd_wt_archive_remove,
             "stage-move": cmd_stage_move}[c](sys.argv[2])
        else:
            out({"error": "未知子命令或参数个数不对"}, 2)
    except SystemExit:
        raise
    except Exception as e:
        out({"ok": False, "error": "%s: %s" % (type(e).__name__, e)}, 1)


if __name__ == "__main__":
    main()
