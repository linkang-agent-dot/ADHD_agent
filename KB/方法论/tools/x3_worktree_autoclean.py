# -*- coding: utf-8 -*-
"""每小时自动清理 x3-project 的闲置 worktree（计划任务 ClaudeWorktreeAutoClean 调用）。

判定全靠 x3_worktree_triage.py --json（中间态 / 真实改动 / 内容在不在远端），本脚本只加三道闸：
 1. **闲置闸**：worktree 的 HEAD 与 logs/HEAD 最近改动都要超过 IDLE_MIN 分钟才删。
    只看 HEAD 会漏（2026-10-09 实测 regatta 的 HEAD 25 小时没动，logs/HEAD 40 分钟前还在动），
    不看 index（体检自己跑 git status 就会刷新它）。
 2. **被忽略文件抢救**：`worktree remove --force` 会把 .gitignore 掉的文件一起删（2026-10-09 preorder
    丢了几个 _tmp_*.py）。删之前把小的 ignored 文件（排除 Library/Temp/obj 等构建产物）复制到 BACKUP_DIR。
 3. **只删不猜**：判定失败 / 必须保留的一律不动；~/.config/superpowers/worktrees 下 .git 丢了的孤儿目录
    只报告不删（要先跟远端逐文件比对，见 memory reference_x3_worktree_cleanup）。

用法：python x3_worktree_autoclean.py [--dry-run]
产出：KB/_自动流水/worktree清理/worktree清理_latest.md + 追加日志 autoclean_log.txt
"""
import subprocess, sys, os, io, json, time, shutil, argparse, datetime

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = r"C:\x3-project"
IDLE_MIN = 120
LOW_DISK_GB = 15
ORPHAN_ROOT = os.path.expanduser(r"~\.config\superpowers\worktrees")
OUT_DIR = r"C:\ADHD_agent\KB\_自动流水\worktree清理"
BACKUP_DIR = r"C:\ADHD_agent\_worktree_autoclean_backup"
BACKUP_MAX_MB = 50
# 被忽略但不值得备份的构建/缓存产物
IGNORED_SKIP = ("/Library/", "/Temp/", "/Logs/", "/obj/", "/bin/", "/.vs/", "/UserSettings/",
                "__pycache__", "/node_modules/", "/Build/", "/.gradle/", ".meta")

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()

os.makedirs(OUT_DIR, exist_ok=True)
now = time.time()
stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
report = ["# worktree 自动清理 %s%s" % (stamp, "（dry-run）" if args.dry_run else ""), ""]


def git(cwd, *a):
    p = subprocess.run(["git", "-C", cwd] + list(a), capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def free_gb():
    return shutil.disk_usage("C:\\").free / 1024 ** 3


def idle_minutes(wt):
    rc, gd, _ = git(wt, "rev-parse", "--absolute-git-dir")
    if rc != 0:
        return None
    gd = gd.strip()
    ts = [os.path.getmtime(f) for f in (os.path.join(gd, "HEAD"), os.path.join(gd, "logs", "HEAD"))
          if os.path.exists(f)]
    return (now - max(ts)) / 60 if ts else None


def rescue_ignored(wt, name):
    """把小的 ignored 文件备份出来；返回 (备份数, 跳过原因或 None)。"""
    rc, out, _ = git(wt, "status", "--porcelain", "--ignored", "-uall")
    if rc != 0:
        return 0, "status 失败"
    files = []
    for l in out.splitlines():
        if not l.startswith("!! "):
            continue
        rel = l[3:].strip().strip('"')
        if any(s in "/" + rel for s in IGNORED_SKIP):
            continue
        fp = os.path.join(wt, rel)
        if os.path.isfile(fp):
            files.append((rel, fp, os.path.getsize(fp)))
    if not files:
        return 0, None
    total = sum(f[2] for f in files) / 1024 ** 2
    if total > BACKUP_MAX_MB:
        return 0, "ignored 文件 %.0fMB 超过 %dMB，不敢自动删" % (total, BACKUP_MAX_MB)
    if args.dry_run:
        return len(files), None
    dst_root = os.path.join(BACKUP_DIR, datetime.datetime.now().strftime("%Y%m%d_%H%M_") + name)
    for rel, fp, _ in files:
        d = os.path.join(dst_root, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(fp, d)
    return len(files), None


before = free_gb()
p = subprocess.run([sys.executable, os.path.join(HERE, "x3_worktree_triage.py"), "--repo", REPO, "--json"],
                   capture_output=True)
try:
    tri = json.loads(p.stdout.decode("utf-8", "replace"))
except Exception:
    tri = None

deleted, skipped = [], []
if tri is None:
    report.append("❌ 体检失败，本轮不删：`%s`" % p.stderr.decode("utf-8", "replace")[-300:])
else:
    for r in tri["safe"] + tri["safe_remote"]:
        wt, name = r["p"], os.path.basename(r["p"].rstrip("/\\"))
        idle = idle_minutes(wt)
        if idle is None or idle < IDLE_MIN:
            skipped.append("%s（%s，闲置 %s 分钟 < %d，可能有 agent 在用）" % (
                name, r["b"], "?" if idle is None else int(idle), IDLE_MIN))
            continue
        n, why = rescue_ignored(wt, name)
        if why:
            skipped.append("%s（%s）" % (name, why)); continue
        if args.dry_run:
            deleted.append("%s（%s，%.2fGB，需备份 ignored %d 个）[dry-run 未删]" % (name, r["b"], r["gb"], n)); continue
        git(REPO, "worktree", "remove", "--force", wt)
        rc, lst, _ = git(REPO, "worktree", "list", "--porcelain")
        if wt.replace("\\", "/").lower() in lst.replace("\\", "/").lower():
            skipped.append("%s（worktree remove 失败）" % name); continue
        if os.path.exists(wt):
            skipped.append("%s（已解除 worktree 注册，但目录残留，未另行删除；需单独核查）" % name)
            continue
        deleted.append("%s（%s，%.2fGB，备份 ignored %d 个）" % (name, r["b"], r["gb"], n))
    if not args.dry_run:
        git(REPO, "worktree", "prune")
    keep = ["%s（%s）" % (os.path.basename(r["p"]), r["b"]) for r in tri["keep"]] + \
           ["%s（判定失败：%s）" % (os.path.basename(e["p"]), e["e"]) for e in tri["err"]]

orphans = []
if os.path.isdir(ORPHAN_ROOT):
    for repo_dir in os.listdir(ORPHAN_ROOT):
        for n in os.listdir(os.path.join(ORPHAN_ROOT, repo_dir)):
            d = os.path.join(ORPHAN_ROOT, repo_dir, n)
            looks_wt = os.path.exists(os.path.join(d, ".git")) or \
                (os.path.isdir(os.path.join(d, "client")) and os.path.isdir(os.path.join(d, "server")))
            if os.path.isdir(d) and looks_wt and git(d, "rev-parse", "--absolute-git-dir")[0] != 0:
                orphans.append(d)

after = free_gb()
report += ["C 盘可用：%.1fG → %.1fG" % (before, after), "",
           "## %s（%d）" % ("预览可移除" if args.dry_run else "已删除", len(deleted))] + ["- " + x for x in deleted or ["无"]]
report += ["", "## 可删但这轮跳过（%d）" % len(skipped)] + ["- " + x for x in skipped or ["无"]]
if tri is not None:
    report += ["", "## 必须保留（%d）" % len(keep)] + ["- " + x for x in keep or ["无"]]
report += ["", "## .git 已丢的孤儿目录（只报不删，%d）" % len(orphans)] + ["- " + x for x in orphans or ["无"]]

report_name = "worktree清理_preview_latest.md" if args.dry_run else "worktree清理_latest.md"
log_name = "autoclean_preview_log.txt" if args.dry_run else "autoclean_log.txt"
with io.open(os.path.join(OUT_DIR, report_name), "w", encoding="utf-8") as f:
    f.write("\n".join(report) + "\n")
with io.open(os.path.join(OUT_DIR, log_name), "a", encoding="utf-8") as f:
    f.write("%s free %.1f->%.1fG deleted=%d skipped=%d orphans=%d %s\n" % (
        stamp, before, after, len(deleted), len(skipped), len(orphans), "; ".join(deleted)))
print("\n".join(report))

# 只在有事时弹气泡：删了东西 / 盘快满 / 有孤儿大目录
msg = []
if deleted and not args.dry_run:
    msg.append("自动删了 %d 个闲置 worktree，C 盘 %.0fG→%.0fG" % (len(deleted), before, after))
if after < LOW_DISK_GB:
    msg.append("⚠ C 盘只剩 %.1fG" % after)
if orphans:
    msg.append("有 %d 个孤儿 worktree 目录待人工处理" % len(orphans))
if msg and not args.dry_run:
    ps = ("Add-Type -AssemblyName System.Windows.Forms;$n=New-Object System.Windows.Forms.NotifyIcon;"
          "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
          "$n.ShowBalloonTip(10000,'worktree 自动清理','%s',[System.Windows.Forms.ToolTipIcon]::Info);"
          "Start-Sleep 11;$n.Dispose()") % "；".join(msg).replace("'", "")
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])
