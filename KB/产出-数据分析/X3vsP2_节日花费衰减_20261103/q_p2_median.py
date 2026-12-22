# -*- coding: utf-8 -*-
"""P2 三节日前 17 天：各分层（节前90天付费）节日花费中位数，给付费面图画「付得起/付不起」中位线。口径同 q_p2.py。→ p2_median.json"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
OUT = os.path.dirname(os.path.abspath(__file__))
FEST = {"音乐节": "2026-09-22", "周年庆": "2026-08-12", "7月节": "2026-07-14"}
TIER = "CASE WHEN pre>=5000 THEN '超R' WHEN pre>=2000 THEN '大R' WHEN pre>=300 THEN '中R' ELSE '小R' END"
res = {}
for name, d0 in FEST.items():
    T0 = f"{d0} 00:00:00"
    sql = f"""WITH f AS (SELECT o.user_id u, sum(o.pay_price) rev FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
  WHERE o.pay_status=1 AND d.iap_type='混合-节日活动'
  AND o.partition_date BETWEEN '{d0}' AND CAST(date(TIMESTAMP '{T0}' + INTERVAL '17' DAY) AS varchar)
  AND o.created_at >= TIMESTAMP '{T0}' AND o.created_at < TIMESTAMP '{T0}' + INTERVAL '17' DAY GROUP BY 1),
p AS (SELECT o.user_id u, sum(o.pay_price) pre FROM v1041.ods_user_order o WHERE o.pay_status=1
  AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{T0}' - INTERVAL '91' DAY) AS varchar) AND '{d0}'
  AND o.created_at >= TIMESTAMP '{T0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{T0}' GROUP BY 1),
x AS (SELECT f.rev, COALESCE(p.pre,0) pre FROM f LEFT JOIN p ON p.u=f.u WHERE f.rev>0)
SELECT {TIER} t, count(*) n, approx_percentile(rev, 0.5) med FROM x GROUP BY 1"""
    res[name] = {r["t"]: {"n": int(r["n"]), "med": float(r["med"])} for r in execute_sql(sql, "TRINO_AWS")}
    print(name, res[name])
json.dump(res, open(os.path.join(OUT, "p2_median.json"), "w", encoding="utf-8"), ensure_ascii=False)
