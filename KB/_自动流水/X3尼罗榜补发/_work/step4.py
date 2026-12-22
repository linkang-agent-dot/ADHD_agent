# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

rows = json.load(open('tickets_2750.json', encoding='utf-8'))
rank = {r['user_id']: (i+1, r['tickets']) for i, r in enumerate(rows)}
print("2678864 rank/tickets:", rank.get('2678864'))

print("== 2678864 该窗口明细 ==")
print(execute_sql("""
SELECT asset_id, change_count, created_at, reason_id
FROM v1090.ods_user_asset
WHERE server_id='2750' AND user_id='2678864' AND change_type='1' AND reason_id='Mail'
  AND partition_date BETWEEN '2026-09-14' AND '2026-09-17'
ORDER BY created_at, asset_id
""", 'TRINO_HF'))

print("== 全服 09-16 08:00 前后 Mail 三件套同秒（是否有任何结算迹象） ==")
print(execute_sql("""
SELECT created_at, count(distinct user_id) users, count(distinct asset_id) kinds
FROM v1090.ods_user_asset
WHERE server_id='2750' AND change_type='1' AND reason_id='Mail'
  AND asset_id IN ('Item_11014','Item_11024','Item_11034')
  AND partition_date='2026-09-16'
GROUP BY 1 ORDER BY 1
""", 'TRINO_HF'))
