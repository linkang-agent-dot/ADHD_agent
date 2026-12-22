# -*- coding: utf-8 -*-
"""X3 万圣节日付费玩家：节日花费(同 q20_hw 口径) + 节前 90 天全游戏付费。产出 x3.json。
运行：python -X utf8 q_x3.py"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = os.path.dirname(os.path.abspath(__file__))
T0, T1 = m.LAUNCH_TS, "2026-11-02 08:00:00"
ids, _ = m.load_festival_packs()
inl = lambda a: ",".join(f"'{x}'" for x in a)
sql = f"""WITH f AS (SELECT o.user_id u, sum({m.REV_EXPR}) rev FROM v1090.ods_user_order o
  WHERE o.pay_status=1 AND {m.ts_where(T0, T1)} {m.SERVER_FILTER} AND o.iap_id IN ({inl(ids)}) GROUP BY 1),
p AS (SELECT o.user_id u, sum(CASE WHEN lower(o.currency_type)='usd' AND o.currency_type='usd' THEN o.actual_charge ELSE o.pay_price END) pre
  FROM v1090.ods_user_order o WHERE o.pay_status=1
  AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{T0}' - INTERVAL '91' DAY) AS varchar) AND '{T0[:10]}'
  AND o.created_at >= TIMESTAMP '{T0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{T0}' GROUP BY 1)
SELECT f.u, round(f.rev,2) rev, round(COALESCE(p.pre,0),2) pre FROM f LEFT JOIN p ON p.u=f.u"""
rows = m.query(sql, 20000); assert len(rows) < 20000
json.dump({"window_bj": [T0, T1], "rows": rows}, open(os.path.join(OUT, "x3.json"), "w", encoding="utf-8"), default=str)
print(len(rows))
