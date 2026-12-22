# -*- coding: utf-8 -*-
"""x3_mr_conflict_check.py -- 本地实算「这个 MR 到底有没有冲突」（只读，不落工作区）

☠ 存在意义＝两个判据都容易错（2026-09-09 一天内两处踩，详见 memory workflow_x3_protected_branch_mr）：

 ① `git merge-tree` **冲突时 exit code 也是 0**。
    无冲突 = stdout 只有一行 tree OID；有冲突 = 第2行起是冲突文件列表。
    按 returncode 判分支 => 有冲突也会报"可以干净合并"，方向完全反。
 ② GitLab 的 `merge_status`/`has_conflicts` 可能陈旧（`created_at == updated_at` = 一次没算过）。
 ③ ☠ 但 gdconfig 里更常见的是另一种：**它算了，只是服务端跑不了 `tsv3way` merge driver**。
    Text__Text(8万+key)/Reward 这类大 tsv 靠本地 `scripts/tsv_merge_pro.py` 才合得上，
    服务端没这个 driver 必撞 => `merge_error="Rebase failed. Please rebase locally"`。
    这种情况**关了重开/点 Rebase 都没用**，唯一解＝本地 rebase 后强推分支（让 MR 变 fast-forward）。
    用 merge_error 区分 ② 和 ③。

用法：
  # 按分支算
  python x3_mr_conflict_check.py --source feature/xxx --target dev_festival
  # 按 MR 号算（自动取 source/target，并对比 GitLab 自己的结论 + 判断它有多旧）
  python x3_mr_conflict_check.py --mr 2084
  # 默认 --repo C:/x3-project --project x3（2026-09-23 起；老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许），
  #  配置已并入 x3-project，MR 都在 x3 项目 2859；传 x3-project/gdconfig 会自动回退到仓根，
  #  否则 git 读到的是嵌套的老仓 checkout）

输出：两边改动面 / 两边都改过的文件 / 冲突文件列表 / GitLab 结论对照。
退出码：0=无冲突 1=有冲突 2=出错。
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

PROJECTS = {"gdconfig": 4454, "config": 4454, "x3": 2859, "x3-project": 2859}
API = "https://git.tap4fun.com/api/v4"


def run(repo, *a):
    return subprocess.run(a, cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def api_get(pid, path):
    tok = os.environ.get("GITLAB_TAP4FUN_TOKEN")
    if not tok:
        return None
    req = urllib.request.Request("%s/projects/%d/%s" % (API, pid, path),
                                 headers={"PRIVATE-TOKEN": tok})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print("  (GitLab API %s: %s)" % (e.code, e.read().decode("utf-8", "replace")[:120]))
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根或 worktree 根（默认 C:/x3-project；老仓一律拒绝）")
    ap.add_argument("--project", default="x3", help="GitLab 项目（默认 x3=2859）")
    ap.add_argument("--mr", type=int, help="MR iid；给了就自动取 source/target 并对照 GitLab 结论")
    ap.add_argument("--source")
    ap.add_argument("--target")
    a = ap.parse_args()
    a.repo = RR.resolve(a.repo)
    print("仓根: %s" % a.repo)

    pid = PROJECTS.get(a.project, None)
    src, dst = a.source, a.target
    gl = None

    if a.mr:
        if pid is None:
            sys.exit("未知 project: " + a.project)
        gl = api_get(pid, "merge_requests/%d" % a.mr)
        if not gl:
            sys.exit("拿不到 MR !%d（检查 GITLAB_TAP4FUN_TOKEN）" % a.mr)
        src, dst = gl["source_branch"], gl["target_branch"]
        print("MR !%d  %s -> %s" % (a.mr, src, dst))
    if not src or not dst:
        sys.exit("要么给 --mr，要么同时给 --source/--target")

    S, D = "origin/" + src, "origin/" + dst
    run(a.repo, "git", "fetch", "origin", dst, src, "-q")
    for ref in (S, D):
        sha = run(a.repo, "git", "rev-parse", "--short", ref).stdout.strip()
        if not sha:
            sys.exit("读不到 %s（分支名对吗？）" % ref)
        print("  %-58s %s" % (ref, sha))
    base = run(a.repo, "git", "merge-base", S, D).stdout.strip()
    print("  merge-base %s" % base[:12])

    def numstat(rng):
        return [l for l in run(a.repo, "git", "diff", "--numstat", rng).stdout.split("\n") if l.strip()]

    src_l = numstat(D + "..." + S)
    dst_l = numstat(base + ".." + D)
    print("\n  source 相对 target 改动: %d 个文件" % len(src_l))
    for l in src_l[:20]:
        print("     " + l)
    print("  target 分叉后改动: %d 个文件" % len(dst_l))
    overlap = sorted(set(l.split("\t")[-1] for l in src_l) & set(l.split("\t")[-1] for l in dst_l))
    print("  两边都改过: %d %s" % (len(overlap), overlap if overlap else ""))

    # ★ 正确判据：看输出行数 / CONFLICT 行，不是 exit code
    r1 = run(a.repo, "git", "merge-tree", "--write-tree", "--name-only", D, S)
    lines = [l for l in (r1.stdout or "").split("\n") if l.strip()]
    conflicts = lines[1:] if lines else []
    r2 = run(a.repo, "git", "merge-tree", "--write-tree", D, S)
    msgs = [l.strip() for l in (r2.stdout or "").split("\n") if "CONFLICT" in l]

    print("\n=== 实算结果 (exit=%d，注意 exit 不是判据) ===" % r1.returncode)
    if conflicts:
        print("  ❌ 有冲突，%d 个文件：" % len(conflicts))
        for f in conflicts:
            print("     " + f)
        for m in msgs[:10]:
            print("     " + m)
    else:
        print("  ✅ 无冲突（输出只有 tree OID，无冲突文件列表）")

    if gl:
        same = gl.get("created_at") == gl.get("updated_at")
        print("\n=== GitLab 自己的结论（对照） ===")
        print("  merge_status          = %s" % gl.get("merge_status"))
        print("  detailed_merge_status = %s" % gl.get("detailed_merge_status"))
        print("  has_conflicts         = %s" % gl.get("has_conflicts"))
        print("  created/updated       = %s / %s%s"
              % (gl.get("created_at"), gl.get("updated_at"),
                 "   ⚠️ 相同=后台一次没算过，字段不可信" if same else ""))
        gl_bad = gl.get("has_conflicts") or gl.get("merge_status") == "cannot_be_merged"
        if bool(conflicts) != bool(gl_bad):
            print("  ⚠️ 与本地实算不一致。两种可能：")
            print("     a) GitLab 后台还没算（created_at==updated_at 即是）")
            print("     b) 它算了但环境不同 —— gdconfig 的大 tsv 靠本地 tsv3way merge driver 才能合，")
            print("        服务端没这个 driver 必撞，会报 merge_error='Rebase failed. Please rebase locally'。")
            print("     => 查 merge_error 区分。若是 b)，关了重开/点 Rebase 都没用，只能本地 rebase 后强推。")

    return 1 if conflicts else 0


if __name__ == "__main__":
    sys.exit(main())
