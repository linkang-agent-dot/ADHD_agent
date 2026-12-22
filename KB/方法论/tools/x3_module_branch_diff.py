# -*- coding: utf-8 -*-
"""只在「弹弹乐相关行」的范围内 diff dev_festival vs qa。
2026-09-23 默认仓已切 C:/x3-project（git show 在仓根跑、路径 gdconfig/tsv/；禁用老仓会被拒）。
用法: python x3_module_branch_diff.py [--repo C:/x3-project] [--out 报告路径]
"""
import subprocess, io, os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
_ap = argparse.ArgumentParser(description='弹弹乐相关行 origin/dev_festival vs origin/qa 范围 diff')
_ap.add_argument('--repo', default=RR.DEFAULT_REPO, help='x3-project 仓根/worktree（默认 %(default)s）')
_ap.add_argument('--out', default=os.path.join(os.environ.get('TEMP', '.'), 'scope_diff.txt'), help='明细输出文件')
_args = _ap.parse_args()
REPO = RR.resolve(_args.repo)
def rows(br, p):
    r = subprocess.run(["git","-C",REPO,"show","%s:%s%s"%(br,RR.TSV,p)], capture_output=True)
    return [l.split("\t") for l in r.stdout.decode("utf-8","replace").splitlines()]

# (表, 取key的函数, 判定是否属于弹弹乐)
SCOPES = [
    ("Shop__ShopItemCfg.tsv",            lambda r: r[0], lambda r: len(r)>1 and r[1] in ("1661","1662") and r[0].isdigit()),
    ("Rank__RankCfg.tsv",                lambda r: r[0], lambda r: r and r[0] in ("2008","2009")),
    ("Rank__RankRewardSlotCfg.tsv",      lambda r: r[0], lambda r: len(r)>1 and r[1] in ("2008","2009") and r[0].isdigit()),
    ("ActvTask__ActvTask.tsv",           lambda r: r[0], lambda r: len(r)>2 and r[2]=="8502" and r[0].isdigit()),
    ("ActvMarble__ActvMarble.tsv",       lambda r: r[0], lambda r: r and r[0]=="8501"),
    ("ActvMarble__ActvMarbleReward.tsv", lambda r: r[0], lambda r: len(r)>1 and r[1].startswith("850") and r[0].isdigit()),
    ("Reward__Reward.tsv",               lambda r: r[0], lambda r: len(r)>1 and (r[1] in [str(x) for x in range(2075,2091)] or r[1] in [str(x) for x in range(850250,850259)])),
]

o = io.open(_args.out,"w",encoding="utf-8")   # 原硬编码到某次会话 scratchpad，已改成 --out
PLAN = []
for path, key, belongs in SCOPES:
    A = {key(r): r for r in rows("origin/dev_festival", path) if belongs(r)}
    B = {key(r): r for r in rows("origin/qa", path) if belongs(r)}
    only_a = sorted(set(A) - set(B)); only_b = sorted(set(B) - set(A))
    diff = sorted(k for k in set(A) & set(B) if A[k] != B[k])
    o.write("\n" + "="*100 + "\n■ %s   dev_festival=%d 行 / qa=%d 行\n" % (path, len(A), len(B)) + "="*100 + "\n")
    if not (only_a or only_b or diff):
        o.write("  ✅ 完全一致\n"); continue
    for k in only_a:
        o.write("  [+新增到qa] %s : %s\n" % (k, "\t".join(A[k])[:150]))
        PLAN.append(("ADD", path, k))
    for k in only_b:
        o.write("  [-从qa删除] %s : %s\n" % (k, "\t".join(B[k])[:150]))
        PLAN.append(("DEL", path, k))
    for k in diff:
        cols = [i for i in range(max(len(A[k]), len(B[k])))
                if (A[k][i] if i < len(A[k]) else "") != (B[k][i] if i < len(B[k]) else "")]
        o.write("  [~改qa]     %s : 列%s\n" % (k, cols))
        for i in cols:
            o.write("        [%d] qa=%-28s -> df=%s\n" % (i, (B[k][i] if i<len(B[k]) else "<无>")[:26], (A[k][i] if i<len(A[k]) else "<无>")[:40]))
        PLAN.append(("MOD", path, k))
o.write("\n\n===== 动作汇总 =====\n")
import collections
c = collections.Counter(x[0] for x in PLAN)
o.write("  新增 %d / 修改 %d / 删除 %d\n" % (c["ADD"], c["MOD"], c["DEL"]))
o.close(); print("ADD=%d MOD=%d DEL=%d" % (c["ADD"], c["MOD"], c["DEL"]))
