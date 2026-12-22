# -*- coding: utf-8 -*-
"""X3 Reward 表合并后「双向丢行审计」：base / 我方 / 上游 / 合并结果 四份对比。

为什么需要：Reward 表第 1 列 col0(seq) 是**两边都会重用/重编**的行号，
用它当主键判「行还在不在」必漏；业务主键是 (RewardID, ItemID)。
X3 的 tsv 合并驱动遇到 row_add_conflict 会**保留一边、静默丢掉另一边**（2026-09-21 实摔：
上游新增的 4 行航海奖励被整批吃掉，push 能过、列检查能过，只有这个审计能抓到）。

用法：python x3_reward_merge_audit.py [<worktree>|--repo <x3-project worktree>]（默认 C:/x3-project，上游固定 origin/dev_festival）
（2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
输出输出「我方/上游 各自的新增·改动·删除
在合并结果里是否都体现」+「凭空多出来的行」。判据：三项全空 = 通过。

## 没有本地 worktree 时怎么审（2026-09-22 实践：走 API 提的 MR + C 盘满建不了 worktree）
本脚本要 `git -C WT`，但配置改动现在常走 `x3_config_api_commit.py`（零 checkout）。
这时**判据照搬、取数换成 API**，四份内容这样拿：

    c = GET /repository/commits/<合并提交sha>        # parent_ids[0]=目标分支(df)、[1]=源分支(我方)
    api.get(PATH, ref=parent0)  -> 合并前的 df
    api.get(PATH, ref=parent1)  -> 我的分支
    api.get(PATH, ref=merge_sha)-> 合并结果
    （base 用 merge-base，或直接用 parent0 做「上游有没有被伤」这一问，更直接）

主键仍然是 **(RewardID, ItemID)**，不是 col0 —— col0 会被两边重用/重编，拿它判丢行必漏。

☠ **判据有个陷阱：「替换类」改动会让旧业务键合法消失**。
比如把某行的 ItemID 从 `1143` 改成 `8501001`，业务键就从 `(组,1143)` 变成 `(组,8501001)`，
于是「合并前 df 有、结果里没了」的集合**不是空的**，而应当**恰好等于你主动替换掉的那些键**。
写死 `assert not lost_df` 会误报（2026-09-22 就这么自己吓自己一次）。正确判据：

    lost_df   == 你主动替换掉的键集合      # 只丢这些，多一个都是误伤上游
    lost_mine == []                        # 我的改动没被吃
    ghost     == []                        # 没有凭空多出来的行
    diff(结果 vs 合并前df) 恰好 = 你的改动  # 替换=旧键消失+新键出现
    len(结果行数) == len(合并前df行数)      # 纯改值时行数必须不变
"""
import io
import csv
import sys
import subprocess

sys.stdout.reconfigure(encoding='utf-8')
import os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
_ap = argparse.ArgumentParser(description='Reward 合并后双向丢行审计（HEAD vs origin/dev_festival vs 工作区结果）')
_ap.add_argument('wt', nargs='?', default=None, help='同 --repo（兼容旧用法）')
_ap.add_argument('--repo', default=None, help='x3-project 仓根/worktree（默认 %s）' % RR.DEFAULT_REPO)
_args = _ap.parse_args()
WT = RR.resolve(_args.repo or _args.wt)   # 拒老仓；git 必须在仓根跑
REL = RR.TSV + 'Reward__Reward.tsv'


def git(*a):
    return subprocess.run(['git', '-C', WT, *a], capture_output=True).stdout


BASE = git('merge-base', 'HEAD', 'origin/dev_festival').decode().strip()
print('merge-base =', BASE[:10])


def load(text):
    rows = list(csv.reader(io.StringIO(text), delimiter='\t'))
    hi = [i for i, r in enumerate(rows[:8]) if 'RewardID' in r][0]
    h = {n: j for j, n in enumerate(rows[hi]) if n}
    out = {}
    for r in rows[hi + 1:]:
        if len(r) > h['ItemID'] and r[h['RewardID']].strip().isdigit():
            body = tuple(c.strip() for i, c in enumerate(r) if i not in (0, 11))
            out[(r[h['RewardID']].strip(), r[h['ItemID']].strip())] = body
    return out


B = load(git('show', '%s:%s' % (BASE, REL)).decode('utf-8'))
M = load(git('show', 'HEAD:%s' % REL).decode('utf-8'))          # 我方（tiamat）
U = load(git('show', 'origin/dev_festival:%s' % REL).decode('utf-8'))   # 上游
R = load(io.open(os.path.join(WT, *REL.split('/')), encoding='utf-8').read())   # 合并结果
print('行数 base=%d 我方=%d 上游=%d 合并后=%d' % (len(B), len(M), len(U), len(R)))


def side(name, S):
    added = {k: v for k, v in S.items() if k not in B}
    changed = {k: v for k, v in S.items() if k in B and B[k] != v}
    deleted = {k for k in B if k not in S}
    lost_add = [k for k in added if k not in R]
    lost_chg = [k for k in changed if R.get(k) != changed[k]]
    undead = [k for k in deleted if k in R]
    print('\n【%s】新增 %d / 改动 %d / 删除 %d' % (name, len(added), len(changed), len(deleted)))
    print('  合并后丢了的新增：%s' % (lost_add[:12] or '无'))
    print('  合并后没生效的改动：%s' % (lost_chg[:12] or '无'))
    print('  删了又活过来的：%s' % (undead[:12] or '无'))
    return lost_add, lost_chg, undead


a1 = side('我方 tiamat', M)
a2 = side('上游 dev_festival', U)
extra = [k for k in R if k not in M and k not in U]
print('\n合并结果里两边都没有的凭空行：%s' % (extra[:10] or '无'))
ok = not any(x for grp in (a1, a2) for x in grp) and not extra
print('\n==== %s ====' % ('审计通过：双向无丢行' if ok else '★有问题，逐条看上面'))
