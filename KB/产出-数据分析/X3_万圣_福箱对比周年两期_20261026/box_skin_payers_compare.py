# -*- coding: utf-8 -*-
r"""拿传说皮的人付了多少：周年池1（≥5000 次给传说）vs 万圣（本服前 3 给传说）（2026-11-02）。
用法: python -X utf8 box_skin_payers_compare.py   （读同目录 box3_raw.json）
"""
import json, os, statistics as st
from collections import defaultdict
raw = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "box3_raw.json"), encoding="utf-8"))


def winners_local(d):
    by = defaultdict(list)
    for o in d["opens"]:
        by[o["sid"]].append(o)
    w = []
    for lst in by.values():
        w += sorted([o for o in lst if o["opens"] >= 2500], key=lambda o: -o["opens"])[:3]
    return w


cases = [("周年池1 凌霜（≥5000 次给传说）", raw["周年池1·凌霜"], lambda d: [o for o in d["opens"] if o["opens"] >= 5000]),
         ("周年池2 柳柳（≥5000 次给传说）", raw["周年池2·柳柳"], lambda d: [o for o in d["opens"] if o["opens"] >= 5000]),
         ("万圣 夜玫瑰（本服前3给传说）", raw["万圣·夜玫瑰"], winners_local)]
print("期 | 天数 | 服 | 拿皮人数 | 花费中位 | 均值 | 合计 | 每服每天 | 占福箱收入 | 福箱收入 | <$400 / $400-800 / $800-1500 / ≥$1500 | 开箱中位")
for name, d, f in cases:
    sp = {r["user_id"]: r["total"] for r in d["buy"]}
    w = f(d); s = [sp.get(o["user_id"], 0) for o in w]; tot = sum(sp.values())
    b = [sum(1 for v in s if lo <= v < hi) for lo, hi in [(0, 400), (400, 800), (800, 1500), (1500, 1e9)]]
    days = len(d["daily"]); ns = int(d["n_srv"])
    print(f"{name} | {days} | {ns} | {len(w)} | ${st.median(s):,.0f} | ${st.mean(s):,.0f} | ${sum(s):,.0f} | ${sum(s)/ns/days:,.1f} | {sum(s)/tot*100:.0f}% | ${tot:,.0f} | {' / '.join(map(str, b))} | {st.median([o['opens'] for o in w]):.0f}")
