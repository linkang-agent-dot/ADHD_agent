# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

sql = """
SELECT server_id, partition_date, asset_id, count(distinct user_id) users
FROM v1090.ods_user_asset
WHERE change_type='1' AND reason_id='Mail'
  AND server_id IN ('2730','2740','2750')
  AND asset_id IN ('Item_11014','Item_5302301')
  AND partition_date BETWEEN '2026-09-11' AND '2026-09-17'
GROUP BY 1,2,3 ORDER BY 1,2,3
"""
r = execute_sql(sql, 'TRINO_HF')
print(json.dumps(r, ensure_ascii=False, default=str)[:8000])
