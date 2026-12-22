# -*- coding: utf-8 -*-
"""提 MR 前：我方分支新增的 ID 和目标分支（自分叉后）新增的 ID 有没有撞号。

为什么要它（2026-10-10 万圣节日总累充 !3305 实证）：早上全分支查过空号，下午别人先合进 dev_festival
占了同一段 Reward 行 ⇒ GitLab 报冲突。git 只会在「同位置插行」时报冲突，**不同位置插同号行会静默合进去**，
所以提 MR 前必须按表对一遍「我方新增 ∩ 对方新增」。撞了按「谁后合谁让号」改自己的。

用法：
  python x3_new_id_collision_check.py --src origin/<我的分支> [--dst origin/dev_festival] [--repo C:/x3-project]
         [--tables Reward__Reward:0 Reward__Reward:1 ActvOnline__ActvOnline:0 ...]
默认表集 = 常用会新建行的表（col0=ID；Reward 另查 col1 组号；ActvOnline 另查 col4 ContentID）。
退出码：0 无撞号 / 1 有撞号
"""
import argparse, csv, io, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT = ["Reward__Reward:0", "Reward__Reward:1", "ActvOnline__ActvOnline:0", "ActvOnline__ActvOnline:4",
           "ActvTask__ActvTask:0", "Pack__Pack:0", "Item__Item:0", "Emoticons__Emoticons:0",
           "ActvBattlePassScore__BattlePassScore:0", "ActvBattlePassScore__BattlePassScoreReward:0",
           "ActvBattlePassScore__BattlePassScoreReward:1", "ActvLogin__ActvLogin:0", "Hero__HeroSkin:0",
           "ActvOnline__ActvGroupSchedule:0", "RuleTips__RuleTips:0"]


def col(repo, ref, table, c):
    p = subprocess.run(["git", "-C", repo, "show", f"{ref}:gdconfig/tsv/{table}.tsv"], capture_output=True)
    if p.returncode:
        return None
    return {r[c] for r in csv.reader(io.StringIO(p.stdout.decode("utf-8", "replace")), delimiter="\t")
            if len(r) > c and r[c]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", default="origin/dev_festival")
    ap.add_argument("--repo", default="C:/x3-project")
    ap.add_argument("--tables", nargs="*", default=DEFAULT)
    a = ap.parse_args()
    mb = subprocess.run(["git", "-C", a.repo, "merge-base", a.src, a.dst], capture_output=True, text=True).stdout.strip()
    print("merge-base", mb[:11], "|", a.src, "vs", a.dst)
    bad = 0
    for tc in a.tables:
        t, c = tc.split(":"); c = int(c)
        base, mine, theirs = col(a.repo, mb, t, c), col(a.repo, a.src, t, c), col(a.repo, a.dst, t, c)
        if base is None or mine is None or theirs is None:
            print(f"  {t}[{c}] 跳过（某侧无此表）"); continue
        m, th = mine - base, theirs - base
        hit = sorted(m & th)
        if m:
            print(f"  {'❌' if hit else '✅'} {t}[{c}] 我方+{len(m)} 对方+{len(th)} 撞号={hit[:20]}")
        bad += len(hit)
    print("撞号合计", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
