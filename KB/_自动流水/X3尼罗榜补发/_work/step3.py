# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

rows = json.load(open('tickets_2750.json', encoding='utf-8'))
top100 = rows[:100]
uids = "','".join(r['user_id'] for r in top100)

print("== C 名单内 09-15~09-17 经 Mail 收到三件套 ==")
print(execute_sql(f"""
SELECT user_id, created_at, count(distinct asset_id) kinds,
       array_join(array_agg(distinct asset_id), '|') assets
FROM v1090.ods_user_asset
WHERE server_id='2750' AND change_type='1' AND reason_id='Mail'
  AND asset_id IN ('Item_11014','Item_11024','Item_11034','Item_5302301')
  AND partition_date BETWEEN '2026-09-15' AND '2026-09-17'
  AND user_id IN ('{uids}')
GROUP BY 1,2 HAVING count(distinct asset_id)>=3
ORDER BY 2
""", 'TRINO_HF'))

print("== C2 名单内该窗口全部 Mail 到账（任意件数） ==")
r = execute_sql(f"""
SELECT user_id, asset_id, sum(change_count) amt, count(*) n
FROM v1090.ods_user_asset
WHERE server_id='2750' AND change_type='1' AND reason_id='Mail'
  AND asset_id IN ('Item_11014','Item_11024','Item_11034','Item_5302301')
  AND partition_date BETWEEN '2026-09-15' AND '2026-09-17'
  AND user_id IN ('{uids}')
GROUP BY 1,2 ORDER BY 1,2
""", 'TRINO_HF')
print("rows:", len(r)); print(r[:30])
