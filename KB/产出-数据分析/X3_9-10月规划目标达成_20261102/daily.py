# -*- coding: utf-8 -*-
"""逐日序列（北京日 partition_date，成熟服 1000–1870）：总付费人数/大盘/节日收入/节日买家（A=白名单×时间窗，B=当前 dim_iap 节日标记）。
先各自按日聚合再关联（禁多表 JOIN）。产出 daily.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
FC = fest_case()
D0, D1 = "2026-04-01", "2026-11-02"
sql = f"""
WITH dim AS (SELECT DISTINCT iap_id FROM v1090.dim_iap WHERE iap_type3='节日活动' OR iap_type4='节日礼包'),
o AS (SELECT o.partition_date d, o.user_id uid, o.iap_id, {USD} r, {FC} fa
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '{D0}' AND '{D1}' AND {SF})
SELECT d, count(distinct uid) payers, round(sum(r),2) total,
  round(sum(CASE WHEN fa IS NOT NULL THEN r ELSE 0 END),2) fest_a, count(distinct CASE WHEN fa IS NOT NULL THEN uid END) fb_a,
  round(sum(CASE WHEN dim.iap_id IS NOT NULL THEN r ELSE 0 END),2) fest_b, count(distinct CASE WHEN dim.iap_id IS NOT NULL THEN uid END) fb_b,
  count(distinct o.iap_id) n_iap
FROM o LEFT JOIN dim ON o.iap_id=dim.iap_id GROUP BY d ORDER BY d"""
rows = q(sql)
assert len(rows) > 200, len(rows)
json.dump(rows, open(os.path.join(HERE, "daily.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0, default=str)
print(len(rows), rows[0], rows[-1])
