"""单模块细拆（12-10 老虎机案）：逐日收入 / 付费人数 / 新增付费、付费天数分布、R 档贡献、子线占比、大R第 k 个付费日人均花费（判断「越付越多」还是「首日冲完就走」）。
用法：python -X utf8 module_dive.py 黑五 老虎机 [对照：黑五 节日皮肤GACHA ...]  形式名见 port_check.MAP → module_dive_output.txt"""
import json, os, sys, collections
from port_check import MAP
HERE = os.path.dirname(os.path.abspath(__file__))
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); xm = json.load(open(os.path.join(HERE, "raw_md.json"), encoding="utf-8"))
args = sys.argv[1:] or ["黑五", "老虎机", "黑五", "节日皮肤GACHA", "万圣", "节日皮肤GACHA", "黑五", "钓鱼", "黑五", "挖孔"]; L = []
for fn, f in zip(args[::2], args[1::2]):
    tot = collections.Counter(); nd = xr[fn]["meta"]["days"]
    for r in xr[fn]["orders"]: tot[r["uid"]] += float(r["a"])
    tier = lambda u: "大R" if tot[u] / nd * 7 >= 500 else "中R" if tot[u] / nd * 7 >= 100 else "小R"
    per = collections.defaultdict(collections.Counter); sub = collections.Counter()
    for r in xm[fn]:
        if r["ln"] in MAP[f][fn]:
            for x in r["s"].split(","):
                d, a = x.split(":"); per[r["uid"]][int(d)] += float(a); sub[r["ln"]] += float(a)
    R = sum(sum(d.values()) for d in per.values()); o = min(d for dd in per.values() for d in dd); last = max(d for dd in per.values() for d in dd)
    L.append(f"== {fn} {f}：买家 {len(per)} · 收入 ${R:.0f} · 第 {o}–{last} 天 · 子线 " + " / ".join(f"{m} {v/R:.0%}" for m, v in sub.items()))
    seen = set(); row = []
    for d in range(o, last + 1):
        ps = {u for u, dd in per.items() if dd.get(d, 0) > 0}; new = ps - seen; seen |= ps
        row.append(f"D{d-o+1} ${sum(dd.get(d,0) for dd in per.values()):.0f}/{len(ps)}人(新{len(new)})")
    L.append("  逐日：" + " · ".join(row))
    for t in ("大R", "中R", "小R"):
        us = [dd for u, dd in per.items() if tier(u) == t]
        if us: L.append(f"  {t}：{len(us)} 人 · 收入占 {sum(sum(d.values()) for d in us)/R:.0%} · 人均付费天 {sum(len(d) for d in us)/len(us):.2f} · 人均 ${sum(sum(d.values()) for d in us)/len(us):.0f}")
    big = [dd for u, dd in per.items() if tier(u) == "大R" and len(dd) >= 3]; ks = collections.defaultdict(list)
    for dd in big:
        for k, d in enumerate(sorted(dd), 1): ks[min(k, 5)].append(dd[d])
    gaps = [b - a for dd in big for a, b in zip(sorted(dd), sorted(dd)[1:])]
    if big: L.append(f"  付费≥3天的大R {len(big)} 人，第 k 个付费日人均：" + " / ".join(f"k{k}{'+' if k==5 else ''} ${sum(v)/len(v):.0f}" for k, v in sorted(ks.items())) + f" · 连续天占 {sum(g==1 for g in gaps)/len(gaps):.0%}")
open(os.path.join(HERE, "module_dive_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
