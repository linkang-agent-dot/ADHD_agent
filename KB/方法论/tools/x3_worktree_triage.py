# -*- coding: utf-8 -*-
"""清 worktree 前一条命令体检全部。

三查：**中间态 / staged / HEAD 在不在远端**，输出「可安全删除 / 必须保留 / 判定失败」三档 + 体积 + 合计可回收。

☠ 四个坑（都实测踩过，见 memory reference_x3_worktree_cleanup）：
 1. **做到一半的 cherry-pick / rebase / merge，「独有提交」可能正好是 0** ⇒ 只看「祖先+dirty」会**误判可删**。
    ⇒ 必须先查 CHERRY_PICK_HEAD / MERGE_HEAD / REVERT_HEAD / rebase-merge / rebase-apply / .merge_file_*。
 2. **满屏 `D ` staged = sparse 残骸**，在那种 worktree 里 `git add -A` 会真提交 9.6 万个删除 ⇒ 单独标红警告。
 3. 判「内容在不在远端」用 `git log base..HEAD | wc -l` 是**假绿灯**：git 报错时输出 0 行会被当成安全。
    ⇒ 用 `merge-base --is-ancestor` **看退出码**，三分 rc=0 安全 / rc=1 保留 / rc>1 判定失败（绝不当安全）。
 4. `git-hooks/{post-checkout,post-commit,post-merge,pre-push}` 恒显 `M` 是 install_hooks 的**常驻正常态**，
    不剔掉会把一堆本可回收的 worktree 误判「必须保留」（实测少回收 3.5 GB）。

用法：  python x3_worktree_triage.py [主仓路径|--repo 主仓路径]   默认 C:/x3-project
（2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
"""
import subprocess, sys, os, io, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

_ap = argparse.ArgumentParser(description='清 worktree 前体检（只读）')
_ap.add_argument('repo_pos', nargs='?', default=None, metavar='主仓路径', help='同 --repo（兼容旧用法）')
_ap.add_argument('--repo', default=None, help='主仓（默认 %s）' % RR.DEFAULT_REPO)
_ap.add_argument('--json', action='store_true', help='只输出 JSON（给 x3_worktree_autoclean.py 用）')
_args = _ap.parse_args()
REPO = RR.resolve(_args.repo or _args.repo_pos)   # 拒老仓（2026-09-22 起连查询都不许）
BASES = ["origin/dev_festival", "origin/qa", "origin/dev", "origin/master"]
# gdconfig 用 git-hooks/，x3-project 用 .githooks/ —— 只写一个会把另一个仓的 13 个 worktree
# 全误判成「必须保留」（2026-09-02 实测）。两个都要在。
HOOK_NOISE = ("git-hooks/", ".githooks/")
MID_FILES = ["CHERRY_PICK_HEAD", "MERGE_HEAD", "REVERT_HEAD", "BISECT_LOG"]
MID_DIRS = ["rebase-merge", "rebase-apply"]


def git(cwd, *a):
    p = subprocess.run(["git", "-C", cwd] + list(a), capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def gitdir(wt):
    rc, out, _ = git(wt, "rev-parse", "--absolute-git-dir")
    return out.strip() if rc == 0 else None


def midstate(wt, untracked):
    """坑1：中间态检测。返回原因列表，非空 = 绝不可删。"""
    reasons = []
    gd = gitdir(wt)
    if gd:
        for f in MID_FILES:
            if os.path.exists(os.path.join(gd, f)):
                reasons.append(f + " 存在（操作做到一半）")
        for d in MID_DIRS:
            if os.path.isdir(os.path.join(gd, d)):
                reasons.append(d + "/ 存在（rebase 进行中）")
    if any(".merge_file_" in l for l in untracked):
        reasons.append(".merge_file_* 残骸（合并驱动跑过，可能半途）")
    return reasons


def size_gb(p):
    try:
        t = 0
        for dp, _, fs in os.walk(p):
            for f in fs:
                fp = os.path.join(dp, f)
                if os.path.exists(fp):
                    t += os.path.getsize(fp)
        return t / (1024.0 ** 3)
    except Exception:
        return -1.0


rc, out, _ = git(REPO, "worktree", "list", "--porcelain")
if rc != 0:
    sys.exit("读不到 worktree 列表: " + REPO)

wts, cur = [], None
for line in out.splitlines():
    if line.startswith("worktree "):
        cur = {"path": line[9:]}
    elif line.startswith("branch ") and cur:
        cur["branch"] = line[7:].replace("refs/heads/", "")
        wts.append(cur); cur = None
    elif line.startswith("detached") and cur:
        cur["branch"] = "(detached)"; wts.append(cur); cur = None

SAFE, SAFE2, KEEP, ERR = [], [], [], []
for w in wts:
    p, b = w["path"], w.get("branch", "?")
    if os.path.normpath(p).lower() == os.path.normpath(REPO).lower():
        continue
    rc1, so1, se1 = git(p, "status", "--porcelain")
    if rc1 != 0:
        ERR.append((b, p, "status 失败: " + se1.strip()[:80])); continue

    lines = [l for l in so1.splitlines() if l.strip()]
    untracked = [l for l in lines if l.startswith("??")]
    real = [l for l in lines if not any(h in l for h in HOOK_NOISE) and ".merge_file_" not in l]
    staged_del = [l for l in lines if l.startswith("D ")]          # 坑2
    mids = midstate(p, untracked)                                  # 坑1

    contained, why, failed = False, "", False
    for base in BASES:                                             # 坑3
        rc2, _, se2 = git(p, "merge-base", "--is-ancestor", "HEAD", base)
        if rc2 == 0:
            contained, why = True, base; break
        if rc2 not in (0, 1):
            ERR.append((b, p, "ancestor 判定失败: " + se2.strip()[:80])); failed = True; break
    if failed:
        continue

    # 坑5(2026-09-08补)：BASES 只有 4 条主线，跟 feature 分支的 worktree 一律判成
    # 「有远端没有的独有提交」→ 误判必须保留。真判据是 memory 三步判定第2步：
    # 「内容在不在**远端任一分支**」。`--not --remotes=origin` 一步排除 origin 下所有远端分支，
    # 剩下的才是仅本地提交。实测两仓各多回收 6 个 worktree（含一个 11GB）。
    only_local = None
    if not contained and not mids and len(real) == 0:
        rc5, so5, se5 = git(p, "log", "--format=%H", "HEAD", "--not", "--remotes=origin")
        if rc5 == 0:
            only_local = [h for h in so5.split() if h.strip()]

    rec = {"b": b, "p": p, "dirty": len(real), "why": why, "gb": round(size_gb(p), 2),
           "mid": mids, "sparse": len(staged_del), "only_local": only_local}
    if not mids and len(real) == 0 and contained:
        SAFE.append(rec)
    elif only_local is not None and len(only_local) == 0:
        SAFE2.append(rec)
    else:
        KEEP.append(rec)

if _args.json:
    import json
    print(json.dumps({"repo": REPO, "safe": SAFE, "safe_remote": SAFE2, "keep": KEEP,
                      "err": [{"b": b, "p": p, "e": e} for b, p, e in ERR]}, ensure_ascii=False))
    sys.exit(0)

W = 108
print("=" * W); print("可安全删除（无中间态 + 无真实未提交改动 + 内容在远端任一分支）"); print("=" * W)
tot = 0.0
for r in SAFE:
    print("  %-46s %5.2fGB  已含于 %s" % (r["b"], r["gb"], r["why"])); print("     " + r["p"])
    tot += max(r["gb"], 0)
for r in SAFE2:
    print("  %-46s %5.2fGB  提交已在远端分支(非主线)，删本地零损失" % (r["b"], r["gb"]))
    print("     " + r["p"])
    tot += max(r["gb"], 0)
print("  → 合计可回收 %.2f GB" % tot)

print(); print("=" * W); print("必须保留"); print("=" * W)
for r in KEEP:
    tag = []
    if r["mid"]:    tag.append("[中间态] " + "；".join(r["mid"]))
    if r["dirty"]:  tag.append("未提交=%d" % r["dirty"])
    if not r["why"]: tag.append("仅本地独有提交 %d 笔" % len(r.get("only_local") or []) if r.get("only_local") else "有远端没有的独有提交")
    if r["sparse"] > 100: tag.append("[!]staged删除%d条(疑sparse残骸,别在里面 git add -A)" % r["sparse"])
    print("  %-46s %5.2fGB  %s" % (r["b"], r["gb"], " | ".join(tag))); print("     " + r["p"])

if ERR:
    print(); print("=" * W); print("[判定失败] 一律不动"); print("=" * W)
    for b, p, e in ERR:
        print("  %-46s %s" % (b, e)); print("     " + p)

print()
print("SAFE=%d(主线) +%d(远端分支) KEEP=%d ERR=%d 可回收=%.2fGB" % (len(SAFE), len(SAFE2), len(KEEP), len(ERR), tot))
print("删除命令： git -C %s worktree remove --force <路径>" % REPO)
print("remove 失败时： Remove-Item -Recurse -Force <路径> 然后 git worktree prune")
