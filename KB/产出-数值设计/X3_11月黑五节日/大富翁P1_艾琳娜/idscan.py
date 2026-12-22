# -*- coding: utf-8 -*-
"""查候选 ID 在 5 个 ref 上是否已占用（首列）。用法: python idscan.py"""
import subprocess, sys, csv, io
sys.stdout.reconfigure(encoding="utf-8")
WT = r"C:\x3-wt-bf202611"
REFS = ["HEAD", "origin/dev", "origin/dev_festival", "origin/qa", "origin/dev_festival_11"]
def ids(ref, tab, col=0):
    try: raw = subprocess.run(["git", "-C", WT, "show", f"{ref}:gdconfig/tsv/{tab}.tsv"], capture_output=True, check=True).stdout.decode("utf-8")
    except subprocess.CalledProcessError: return set()
    out = set()
    for l in raw.split("\n"):
        p = l.split("\t")
        if len(p) > col: out.add(p[col])
    return out
CHK = {  # 表: [候选]
 "ActvOnline__ActvOnline": [str(x) for x in list(range(102815, 102819)) + list(range(101358, 101362)) + list(range(101841, 101845)) + list(range(100653, 100657)) + [103911]],
 "ActvVoyage__ActvVoyage": [str(x) for x in range(2815, 2819)],
 "ActvVoyage__ActvVoyageOtherReward": [str(x) for x in range(1356, 1356 + 52)],
 "Pack__Pack": [str(x) for x in range(2801125, 2801149)],
 "Pack__AchievePack": [str(x) for x in range(117, 121)],
 "ActvPuzzle__ActvPuzzle": [str(x) for x in range(1841, 1845)],
 "ActvPuzzle__ActvPuzzleReward": [str(x) for x in range(1102099, 1102099 + 44)],
 "ActvTask__ActvTask": [str(x) for x in range(62911, 63215)],
 "ActvOnline__ActvGroupSchedule": [str(x) for x in range(10777, 10800)],
 "ActvOnline__ActvEmbeddedTask": [str(x) for x in range(14, 20)],
 "MemorialCard__MemorialCard": [str(x) for x in range(97, 101)],
 "Item__Item": [str(x) for x in range(180097, 180101)],
 "Reward__Reward": [str(x) for x in range(16190001, 16190200)],
}
for tab, cand in CHK.items():
    hit = {}
    for r in REFS:
        s = ids(r, tab)
        for c in cand:
            if c in s: hit.setdefault(c, []).append(r)
    print(tab, "占用:" if hit else "全空", {k: v for k, v in list(hit.items())[:12]})
# 奖励组号 / 卡等级组 / 阶段奖组 用第 2 列
for tab, col, cand in [("Reward__Reward", 1, [str(x) for x in list(range(1028161, 1028190))]),
                       ("MemorialCard__MemorialCardLevel", 0, [str(x * 1000 + i) for x in range(1029, 1033) for i in range(1, 12)]),
                       ("ActvExchange__ActvExchange", 0, [str(c) + "%02d" % i for c in range(1358, 1362) for i in range(0, 100)])]:
    hit = set()
    for r in REFS:
        s = ids(r, tab, col); hit |= {c for c in cand if c in s}
    print(tab, f"col{col}", "全空" if not hit else sorted(hit)[:20])
