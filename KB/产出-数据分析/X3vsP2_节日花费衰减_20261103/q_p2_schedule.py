# -*- coding: utf-8 -*-
"""P2 三节日（7月节/周年庆/音乐节）全窗口：按礼包名(去 schema 后缀)×节日第几天 的收入/买家，用于还原玩法排期（甘特热力图）。
同时给超R(节前90天≥$5k)收入。iap_type='混合-节日活动'，pay_price，北京时间。运行：python -X utf8 q_p2_schedule.py → p2_schedule.json"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
OUT = os.path.dirname(os.path.abspath(__file__))
FEST = {"7月节": ("2026-07-14", 22), "周年庆": ("2026-08-12", 36), "音乐节": ("2026-09-22", 22)}
res = {}
for name, (d0, n) in FEST.items():
    T0 = f"{d0} 00:00:00"
    sql = f"""WITH p AS (SELECT o.user_id u FROM v1041.ods_user_order o WHERE o.pay_status=1
  AND o.partition_date BETWEEN CAST(date(TIMESTAMP '{T0}' - INTERVAL '91' DAY) AS varchar) AND '{d0}'
  AND o.created_at >= TIMESTAMP '{T0}' - INTERVAL '90' DAY AND o.created_at < TIMESTAMP '{T0}' GROUP BY 1 HAVING sum(o.pay_price)>=5000)
SELECT d.iap_type2 m, regexp_replace(regexp_replace(d.iap_id_name,'-?schema.*$',''),'[-_ ]?[0-9]+$','') nm,
  date_diff('day', date(TIMESTAMP '{T0}'), date(o.created_at)) dd,
  round(sum(o.pay_price),0) s, count(distinct o.user_id) b,
  round(sum(CASE WHEN p.u IS NOT NULL THEN o.pay_price ELSE 0 END),0) sc
FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id LEFT JOIN p ON p.u=o.user_id
WHERE o.pay_status=1 AND d.iap_type='混合-节日活动'
  AND o.partition_date BETWEEN '{d0}' AND CAST(date(TIMESTAMP '{T0}' + INTERVAL '{n}' DAY) AS varchar)
  AND o.created_at >= TIMESTAMP '{T0}' AND o.created_at < TIMESTAMP '{T0}' + INTERVAL '{n}' DAY
GROUP BY 1,2,3"""
    rows = execute_sql(sql, "TRINO_AWS") or []
    res[name] = {"d0": d0, "days": n, "rows": rows}; print(name, len(rows))
json.dump(res, open(os.path.join(OUT, "p2_schedule.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
