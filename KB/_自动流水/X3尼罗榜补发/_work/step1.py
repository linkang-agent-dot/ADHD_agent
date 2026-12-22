# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

sql = """
SELECT user_id, sum(change_count) tickets, min(created_at) first_t, max(created_at) last_t
FROM v1090.ods_user_asset
WHERE server_id='2750' AND asset_id='Item_1128' AND change_type='2' AND reason_id='lucky_wheel'
  AND partition_date BETWEEN '2026-09-06' AND '2026-09-16'
GROUP BY 1 ORDER BY 2 DESC, 4 ASC LIMIT 130
"""
r = execute_sql(sql, 'TRINO_HF')
json.dump(r, open('tickets_2750.json','w',encoding='utf-8'), ensure_ascii=False, default=str, indent=1)
print("rows:", len(r))
for i, x in enumerate(r[:10], 1):
    print(i, x)
print("...")
for i, x in enumerate(r[94:110], 95):
    print(i, x)
