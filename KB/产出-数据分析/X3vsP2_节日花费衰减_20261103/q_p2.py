# -*- coding: utf-8 -*-
"""P2 最近几个节日（不含万圣）开场后前 17 天：节日花费(iap_type='混合-节日活动', pay_price) × 节前 90 天全游戏付费分层，
SQL 内聚合成 层 × 花费区间 人数（避开 5 万行截断）。created_at 北京时间。产出 p2.json。运行：python -X utf8 q_p2.py"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
OUT = os.path.dirname(os.path.abspath(__file__))
FEST = {"音乐节": "2026-09-22", "周年庆": "2026-08-12", "7月节": "2026-07-14"}   # 起始日见 P2_近一年节日收入_模块拆分_20261028.md
DAYS = 17
TIER = "CASE WHEN pre>=5000 THEN '超R' WHEN pre>=2000 THEN '大R' WHEN pre>=300 THEN '中R' ELSE '小R' END"
EDGES = [0, 50, 100, 200, 300, 400, 500, 800, 1300]
BAND = "CASE " + " ".join(f"WHEN rev<{b} THEN {i}" for i, b in enumerate(EDGES[1:])) + f" ELSE {len(EDGES)-1} END"
res = {}
for name, d0 in FEST.items():
    T0 = f"{d0} 00:00:00"
    sql = f"""WITH f AS (SELECT o.user_id u, sum(o.pay_price) rev FROM v1041.ods_user_order o
  JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
  WHERE o.pay_status=1 AND d.iap_type='混合-节日活动'
  AND o.partition_date BETWEEN '{d0}' AND CAST(date(TIMESTAMP '{T0}' + INTERVAL '{DAYS}' DAY) AS varchar)
  AND o.created_at >= TIMESTAMP '{T0}' AND o.created_at < TIMESTAMP '{T0}' + INTERVAL '{DAYS}' DAY GROUP BY 1),
p AS (SELECT o.user_id u, sum(o.pay_price) pre FROM v1041.ods_user_order o WHERE o.pay_status=1
  AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{T0}' - INTERVAL '91' DAY) AS varchar) AND '{d0}'
  AND o.created_at >= TIMESTAMP '{T0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{T0}' GROUP BY 1),
x AS (SELECT f.rev, COALESCE(p.pre,0) pre FROM f LEFT JOIN p ON p.u=f.u WHERE f.rev>0)
SELECT {TIER} t, {BAND} b, count(*) n, round(sum(rev),0) s FROM x GROUP BY 1,2"""
    rows = execute_sql(sql, "TRINO_AWS") or []
    res[name] = rows; print(name, len(rows), sum(int(r["n"]) for r in rows))
json.dump({"days": DAYS, "edges": EDGES, "fest": FEST, "data": res}, open(os.path.join(OUT, "p2.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
