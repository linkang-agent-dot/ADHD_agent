# -*- coding: utf-8 -*-
"""黑五大富翁 P2 克里斯塔尔：候选 ID 在 5 个 ref 上是否已占用。用法: python idscan_p4.py"""
import subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
WT = r"C:\x3-wt-bf202611"
REFS = ["HEAD", "origin/dev", "origin/dev_festival", "origin/qa", "origin/dev_festival_11"]
def ids(ref, tab, col=0):
    try: raw = subprocess.run(["git", "-C", WT, "show", f"{ref}:gdconfig/tsv/{tab}.tsv"], capture_output=True, check=True).stdout.decode("utf-8")
    except subprocess.CalledProcessError: return set()
    return {l.split("\t")[col] for l in raw.split("\n") if len(l.split("\t")) > col}
R = lambda a, b: [str(x) for x in range(a, b + 1)]
CHK = [
 ("ActvOnline__ActvOnline", 0, ["102816", "101359", "101842", "100654", "102269", "102277", "102278"]),
 ("ActvVoyage__ActvVoyage", 0, ["2816"]),
 ("ActvVoyage__ActvVoyageOtherReward", 0, R(1369, 1381)),
 ("Pack__Pack", 0, R(2801131, 2801136) + ["130118", "130119"]),
 ("Pack__AchievePack", 0, ["132"]),
 ("ActvPuzzle__ActvPuzzle", 0, ["1842"]),
 ("ActvPuzzle__ActvPuzzleReward", 0, R(1102110, 1102120)),
 ("ActvTask__ActvTask", 0, R(63000, 63099)),
 ("ActvOnline__ActvGroupSchedule", 0, R(10794, 10797)),
 ("ActvOnline__ActvEmbeddedTask", 0, ["21"]),
 ("MemorialCard__MemorialCard", 0, ["98"]),
 ("MemorialCard__MemorialCardLevel", 0, [str(1030000 + i) for i in range(1, 12)]),
 ("Item__Item", 0, ["180098"]),
 ("Reward__Reward", 0, R(16190101, 16190140)),
 ("Reward__Reward", 1, R(1028169, 1028176)),
 ("ActvBattlePassScore__BattlePassScore", 0, ["2275"]),
 ("ActvBattlePassScore__BattlePassScoreReward", 0, R(17701, 17720)),
 ("ActvBattlePassScore__BattlePassScoreReward", 1, ["177"]),
 ("ActvExchange__ActvExchange", 0, ["1359%02d" % i for i in range(100)]),
 ("Dialogue__Dialogue", 0, [f"98{m:02d}{l:02d}" for m in (1, 2) for l in range(1, 7)]),
]
for tab, col, cand in CHK:
    hit = {}
    for r in REFS:
        s = ids(r, tab, col)
        for c in cand:
            if c in s: hit.setdefault(c, []).append(r)
    print(tab, f"col{col}", "全空" if not hit else ("占用:", sorted(hit)[:20]))
