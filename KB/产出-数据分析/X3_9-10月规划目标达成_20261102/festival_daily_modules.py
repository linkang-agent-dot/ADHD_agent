# -*- coding: utf-8 -*-
r"""节日逐日收入 + 按周模块构成（找哪周需要补付费，2026-11-02）。
用法: python -X utf8 festival_daily_modules.py [起=2026-10-16] [止=2026-11-01] [日报模块=x3_halloween_daily]（周年=x3_anniversary_daily）
口径: 万圣部署服 / 节日礼包=load_festival_packs / 模块=日报 PACK_OVERRIDE；UTC 日；周=从起始日起每 7 天。
"""
import sys, importlib, collections
from datetime import datetime, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
S = sys.argv[1] if len(sys.argv) > 1 else "2026-10-16"
E = sys.argv[2] if len(sys.argv) > 2 else "2026-11-01"
m = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else "x3_halloween_daily")
pack_ids, pack_module = m.load_festival_packs()
fest = "(o.iap_id IN (" + ",".join(f"'{p}'" for p in pack_ids) + ") AND " + m.FEST_TIME_GUARD + ")"
case = m.build_module_case(pack_module)
where = f"o.pay_status=1 AND {m.utc_range_where(S, E)} {m.SERVER_FILTER}"
day = m.query(f"""SELECT CAST(date(o.created_at) AS varchar) d, sum({m.REV_EXPR}) tot, count(distinct o.user_id) tp,
  sum(CASE WHEN {fest} THEN {m.REV_EXPR} ELSE 0 END) fr, count(distinct CASE WHEN {fest} THEN o.user_id END) fp
  FROM v1090.ods_user_order o WHERE {where} GROUP BY 1 ORDER BY 1""", limit=100)
mod = m.query(f"""SELECT CAST(date(o.created_at) AS varchar) d, {case} k, sum({m.REV_EXPR}) r
  FROM v1090.ods_user_order o WHERE {where} AND {fest} GROUP BY 1,2""", limit=3000)
s0 = datetime.strptime(S, "%Y-%m-%d")
wk = lambda d: (datetime.strptime(d, "%Y-%m-%d") - s0).days // 7
print("## 逐日 | 全服收入 | 付费人数 | 节日收入 | 节日占比 | 节日买家 | 当日第一模块")
for r in day:
    top = sorted([x for x in mod if x["d"] == r["d"]], key=lambda x: -float(x["r"]))[:2]
    print(f"{r['d']} W{wk(r['d'])+1} | ${float(r['tot']):,.0f} | {r['tp']} | ${float(r['fr']):,.0f} | {float(r['fr'])/float(r['tot'])*100:.0f}% | {r['fp']} | "
          + " / ".join(f"{x['k']} ${float(x['r']):,.0f}" for x in top))
W = collections.defaultdict(lambda: [0.0, 0.0, 0])
for r in day:
    w = wk(r["d"]); W[w][0] += float(r["tot"]); W[w][1] += float(r["fr"]); W[w][2] += 1
print("\n## 按周 | 天数 | 全服日均 | 节日日均 | 节日占比")
for w in sorted(W):
    t, f, n = W[w]
    print(f"W{w+1} | {n} | ${t/n:,.0f} | ${f/n:,.0f} | {f/t*100:.0f}%")
print("\n## 按周模块（节日日均，前 8）")
MW = collections.defaultdict(collections.Counter)
for x in mod:
    MW[wk(x["d"])][x["k"]] += float(x["r"])
for w in sorted(MW):
    n = W[w][2]
    print(f"W{w+1}: " + " · ".join(f"{k} ${v/n:,.0f}" for k, v in MW[w].most_common(8)))
