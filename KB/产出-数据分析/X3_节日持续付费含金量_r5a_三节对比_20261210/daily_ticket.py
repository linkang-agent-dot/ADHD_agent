"""大R单日花费结构 + 周内主坑集中度检验（12-10，结论梳理「八·修订」的依据）→ daily_ticket_output.txt
① 周内收入第一的玩法占比 与 周 ARPC 的 Spearman（P2 0.26 / X3 -0.38 → 集中度假设不成立）
② 各深坑玩法里，大R（全窗口周均付费 ≥$500）在付费那天的花费：最常见金额 / P50 / P90 / 最高。福箱 $85/$185 vs 挖孔 $1 → 问题在卖的东西，不在付费能力"""
import json, os, collections
from port_check import MAP, spear
HERE = os.path.dirname(os.path.abspath(__file__)); L = []
ws = json.load(open(os.path.join(HERE, "week_structure.json"), encoding="utf-8"))
for proj in ("P2", "X3"):
    xs = [x for k, v in ws.items() if k.startswith(proj) for x in v]
    L.append(f"{proj} 周数 {len(xs)} ρ(头部玩法占比, 周ARPC) = {spear([x['top_forms'][0][1] for x in xs], [x['arpc'] for x in xs]):.2f}")
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); xm = json.load(open(os.path.join(HERE, "raw_md.json"), encoding="utf-8"))
for fn in ("周年", "万圣", "黑五"):
    tot = collections.Counter(); nd = xr[fn]["meta"]["days"]
    for r in xr[fn]["orders"]: tot[r["uid"]] += float(r["a"])
    for f, fm in MAP.items():
        if fn not in fm: continue
        per = collections.defaultdict(collections.Counter)
        for r in xm[fn]:
            if r["ln"] in fm[fn]:
                for x in r["s"].split(","):
                    d, a = x.split(":"); per[r["uid"]][int(d)] += float(a)
        days = sorted(round(a) for u, dd in per.items() if tot[u] / nd * 7 >= 500 for a in dd.values() if a > 0)
        if len(days) < 30: continue
        n = len(days); c = collections.Counter(days)
        L.append(f"{fn} {f}：大R付费日 {n} · 最常见 " + ", ".join(f"${k}({v/n:.0%})" for k, v in c.most_common(4)) + f" · P50 ${days[n//2]} · P90 ${days[int(n*.9)]} · 最高 ${days[-1]}")
open(os.path.join(HERE, "daily_ticket_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
