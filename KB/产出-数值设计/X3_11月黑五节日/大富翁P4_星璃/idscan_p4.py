# -*- coding: utf-8 -*-
"""黑五大富翁 P4 星璃：候选 ID 在 5 个 ref 上是否已占用。用法: python idscan_p4.py"""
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
 ("ActvOnline__ActvOnline", 0, ["102818", "101361", "101844", "100656"] + R(102276, 102290)),
 ("ActvVoyage__ActvVoyage", 0, ["2818"]),
 ("ActvVoyage__ActvVoyageOtherReward", 0, R(1395, 1407)),
 ("Pack__Pack", 0, R(2801143, 2801148) + ["130122", "130123"]),
 ("Pack__AchievePack", 0, ["134"]),
 ("ActvPuzzle__ActvPuzzle", 0, ["1844"]),
 ("ActvPuzzle__ActvPuzzleReward", 0, R(1102132, 1102142)),
 ("ActvTask__ActvTask", 0, R(63200, 63299)),
 ("ActvOnline__ActvGroupSchedule", 0, R(10802, 10805)),
 ("ActvOnline__ActvEmbeddedTask", 0, ["23"]),
 ("MemorialCard__MemorialCard", 0, ["100"]),
 ("MemorialCard__MemorialCardLevel", 0, [str(1032000 + i) for i in range(1, 12)]),
 ("Item__Item", 0, ["180100"]),
 ("Reward__Reward", 0, R(16190201, 16190260)),
 ("Reward__Reward", 1, R(1028185, 1028192)),
 ("ActvBattlePassScore__BattlePassScore", 0, ["2277"]),
 ("ActvBattlePassScore__BattlePassScoreReward", 0, R(17901, 17920)),
 ("ActvBattlePassScore__BattlePassScoreReward", 1, ["179"]),
 ("ActvExchange__ActvExchange", 0, ["1361%02d" % i for i in range(100)]),
 ("Dialogue__Dialogue", 0, [f"100{m:02d}{l:02d}" for m in (1, 2) for l in range(1, 7)]),
]
for tab, col, cand in CHK:
    hit = {}
    for r in REFS:
        s = ids(r, tab, col)
        for c in cand:
            if c in s: hit.setdefault(c, []).append(r)
    print(tab, f"col{col}", "全空" if not hit else ("占用:", sorted(hit)[:20]))
