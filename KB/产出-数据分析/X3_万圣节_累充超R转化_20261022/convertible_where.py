# -*- coding: utf-8 -*-
"""可转化人群（万圣1期 节日花费$100-299 且节日外≥$300 的超R/大R）的节日外钱花在哪（2026-11-02）。
用法: python -X utf8 convertible_where.py [gt_280h.json]   口径: 窗口=gt meta 的万圣窗口(UTC 10-16 07:46 ~ 10-27 23:46)，排除累充白名单(=节日礼包)，按 dim_iap.iap_type/iap_type2 归类
"""
import json, os, sys, collections
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "gt_280h.json"), encoding="utf-8"))
grp = {}
for r in g["万圣"]:
    if (r["rev"] or 0) > 0 and r["rlevel"] in ("chaoR", "daR") and 100 <= (r["wrev"] or 0) < 300 and r["rev"] - (r["frev"] or 0) >= 300:
        grp[r["user_id"]] = r["rlevel"]
ids = ",".join(f"'{u}'" for u in grp)
sql = f"""SELECT o.user_id, COALESCE(d.iap_type,'未知') t1, COALESCE(d.iap_type2,'未知') t2,
  sum(CASE WHEN o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END) rev, count(*) n
FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-10-16' AND '2026-10-28'
  AND o.created_at >= TIMESTAMP '2026-10-16 15:46:00' AND o.created_at < TIMESTAMP '2026-10-28 07:46:00'
  AND o.user_id IN ({ids}) AND COALESCE(d.iap_type,'') NOT LIKE '%节日%'
GROUP BY 1,2,3"""
rows = execute_sql(sql, "TRINO_HF") or []
for lvl, lab in [("chaoR", "超R"), ("daR", "大R"), (None, "合计")]:
    c1, c2, buyers = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    for r in rows:
        if lvl and grp.get(r["user_id"]) != lvl: continue
        c1[r["t1"]] += float(r["rev"]); c2[(r["t1"], r["t2"])] += float(r["rev"]); buyers[r["t1"]].add(r["user_id"])
    tot = sum(c1.values()); n = sum(1 for v in grp.values() if lvl is None or v == lvl)
    print(f"\n## {lab}（{n} 人，节日外 ${tot:,.0f}）\n大类 | 金额 | 占比 | 买过人数")
    for k, v in c1.most_common(10): print(f"{k} | ${v:,.0f} | {v/tot*100:.0f}% | {len(buyers[k])}")
    print("细类前 10 | 金额 | 占比")
    for (a, b), v in c2.most_common(10): print(f"{a}/{b} | ${v:,.0f} | {v/tot*100:.0f}%")
