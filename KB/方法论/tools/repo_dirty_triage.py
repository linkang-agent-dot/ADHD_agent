# -*- coding: utf-8 -*-
"""
repo_dirty_triage.py —— 多 worktree 脏仓库盘点：本地有什么、远端有没有、能不能安全 pull。

用法:
    python repo_dirty_triage.py <repo_path> [--base origin/dev_festival] [--fetch] [--full]

三层判据（见 memory/workflow_repo_dirty_triage.md）:
  L1 提交层  : 每个 worktree 相对 base 的 behind/ahead。ahead=0 => 没有未推送提交
               （本地分支名没推 ≠ 内容没进远端，别用分支名判断）
  L2 工作区层: 每个已改文件的 blob 与 base 同路径 blob 比对
               same=远端已有同内容(可丢) / older=远端更新(本地是旧快照,可丢) / newer=本地是真活(必须留)
  L3 未跟踪层: untracked 文件若已在 base 的 tree 里 => pull 会 "would be overwritten"，硬阻塞
  另: git status 报 M 但 git diff --name-only 为空 = CRLF 幻影，不是真改动
"""
import subprocess, sys, os, argparse

try:  # Windows 控制台默认 GBK，中文/emoji 会 UnicodeEncodeError
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
from collections import defaultdict

GEN_MARKS = ("CfgProtos", "ProtoGen", "AllTableDataMd5", "tableResInfo", ".bytes")


def git(repo, *args, ok_fail=False):
    p = subprocess.run(["git", "-C", repo] + list(args),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0 and not ok_fail:
        return ""
    return p.stdout


def worktrees(repo):
    out, cur, res = git(repo, "worktree", "list", "--porcelain"), {}, []
    for line in out.splitlines():
        if line.startswith("worktree "):
            if cur:
                res.append(cur)
            cur = {"path": line[9:], "branch": None, "detached": False}
        elif line.startswith("branch "):
            cur["branch"] = line[7:].replace("refs/heads/", "")
        elif line.startswith("detached"):
            cur["detached"] = True
    if cur:
        res.append(cur)
    return res


def counts(repo, base, ref):
    out = git(repo, "rev-list", "--left-right", "--count", "%s...%s" % (base, ref))
    try:
        b, a = out.split()
        return int(b), int(a)
    except Exception:
        return None, None


def layer1(repo, base):
    print("=" * 78)
    print("L1 提交层 —— 有没有未推送的提交 (base=%s)" % base)
    print("=" * 78)
    risky = []
    for wt in worktrees(repo):
        p, br = wt["path"], wt["branch"]
        head = git(repo, "-C", p, "rev-parse", "HEAD").strip() if wt["detached"] else br
        ref = git(p, "rev-parse", "HEAD").strip() if wt["detached"] else br
        b, a = counts(repo, base, ref) if ref else (None, None)
        on_remote = bool(git(repo, "show-ref", "--verify", "--quiet",
                             "refs/remotes/origin/%s" % br, ok_fail=True) is not None
                         and subprocess.run(["git", "-C", repo, "show-ref", "--verify", "--quiet",
                                             "refs/remotes/origin/%s" % br]).returncode == 0) if br else False
        st = git(p, "status", "--porcelain")
        nlines = [l for l in st.splitlines() if l.strip()]
        untr = len([l for l in nlines if l.startswith("??")])
        # CRLF 幻影检测
        mod_status = len([l for l in nlines if not l.startswith("??")])
        mod_diff = len([l for l in git(p, "diff", "--name-only").splitlines() if l.strip()])
        ghost = mod_status > 0 and mod_diff == 0
        tag = "已推" if on_remote else ("detached" if wt["detached"] else "分支名未推")
        print("\n---- %s" % p)
        print("     分支: %-55s [%s]" % (br or "(detached)", tag))
        # ★ 真·未推送量：只认「任何远端分支都没有」的提交。
        # 2026-09-08 修：原来只拿单一 base 算 ahead，qa 系分支跟 dev_festival 比会虚高到 55~60,
        # 满屏假「有未推送提交」；--not --remotes=origin 一步排除所有远端分支才是真判据。
        only_local = 0
        if ref:
            ol = git(p, "log", "--format=%H", ref, "--not", "--remotes=origin")
            only_local = len([l for l in ol.splitlines() if l.strip()])
        if b is not None:
            flag = "  ⚠️有真·未推送提交" if only_local else ""
            note_a = "" if only_local == a else "  (领先里 %d 个其实已在别的远端分支上)" % (a - only_local)
            print("     vs base: 落后 %-6d 领先 %-4d 真本地 %-4d%s%s"
                  % (b, a, only_local, flag, note_a))
            if only_local:
                risky.append((p, br, only_local))
                # ☠ 别加 --no-merges：merge commit 也是仅本地成果，
                # 过滤掉会把「合好待推的 worktree」误判成可删（memory 有实证）
                for c in git(p, "log", "--format=       %ad %s", "--date=short",
                             ref, "--not", "--remotes=origin").splitlines()[:8]:
                    print(c)
        note = "  (纯 CRLF 幻影，git diff 为空)" if ghost else ""
        print("     工作区: %d 处改动 / %d 未跟踪%s" % (mod_status, untr, note))
    return risky


def layer2(repo, base, full=False):
    print("\n" + "=" * 78)
    print("L2 工作区层 —— 已改文件 vs 远端 blob")
    print("=" * 78)
    files = [f for f in git(repo, "diff", "--name-only").splitlines() if f.strip()]
    if not files:
        print("  (无已改文件)")
        return
    buckets = defaultdict(list)
    for f in files:
        rh = git(repo, "rev-parse", "%s:%s" % (base, f), ok_fail=True).strip()
        if not rh:
            buckets["remote_missing"].append(f)
            continue
        lh = ""
        if os.path.exists(os.path.join(repo, f)):
            lh = git(repo, "hash-object", "--", f).strip()
        if lh == rh:
            buckets["same"].append(f)
        else:
            d = git(repo, "log", "-1", "--format=%ad", "--date=short", base, "--", f).strip()
            buckets["differ"].append((f, d))
    print("  与远端内容一致(可直接丢弃): %d" % len(buckets["same"]))
    print("  远端没有此路径            : %d" % len(buckets["remote_missing"]))
    print("  内容不一致(需逐个决策)    : %d" % len(buckets["differ"]))
    hand = [(f, d) for f, d in buckets["differ"] if not any(m in f for m in GEN_MARKS)]
    print("\n  --- 其中非生成物(%d 个) 远端最后改动日期 ---" % len(hand))
    for f, d in (hand if full else hand[:30]):
        print("    %s  %s" % (d or "  ??  ", f))
    if not full and len(hand) > 30:
        print("    ... 另 %d 个，加 --full 看全部" % (len(hand) - 30))
    print("\n  判读: 远端日期 >= 本地这批活的日期 => 本地多半是旧快照，可丢；反之才是真活。")


def layer3(repo, base):
    print("\n" + "=" * 78)
    print("L3 未跟踪层 —— pull 硬阻塞项")
    print("=" * 78)
    remote = set(git(repo, "ls-tree", "-r", "--name-only", base).splitlines())
    untracked = [l[3:].strip('"') for l in git(repo, "status", "--porcelain").splitlines()
                 if l.startswith("??")]
    block = [f for f in untracked if f in remote]
    local_only = [f for f in untracked if f not in remote]
    print("  未跟踪总数: %d" % len(untracked))
    print("  ⛔ 远端已存在同路径 => pull 会报 'would be overwritten': %d" % len(block))
    for f in block[:20]:
        print("      %s" % f)
    if len(block) > 20:
        print("      ... 另 %d 个" % (len(block) - 20))
    print("\n  ✅ 真·本地独有(远端没有): %d" % len(local_only))
    for f in local_only[:40]:
        print("      %s" % f)
    if len(local_only) > 40:
        print("      ... 另 %d 个" % (len(local_only) - 40))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--base", default="origin/dev_festival")
    ap.add_argument("--fetch", action="store_true", help="先 git fetch origin --prune")
    ap.add_argument("--full", action="store_true", help="L2 列全部非生成物")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    if a.fetch:
        print("fetching ...")
        subprocess.run(["git", "-C", repo, "fetch", "origin", "--prune"])
    print("\n仓库: %s\nbase: %s" % (repo, a.base))
    layer1(repo, a.base)
    layer2(repo, a.base, a.full)
    layer3(repo, a.base)
    print("\n完成。判据说明见 memory/workflow_repo_dirty_triage.md")


if __name__ == "__main__":
    main()
