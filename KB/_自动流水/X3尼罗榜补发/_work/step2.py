# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql

# A. 时区/边界自检：抽奖流水的最晚时间（确认无结算后记录混入）
print("== A 抽奖时间边界 ==")
print(execute_sql("""
SELECT max(created_at) max_t, count(*) n
FROM v1090.ods_user_asset
WHERE server_id='2750' AND asset_id='Item_1128' AND change_type='2' AND reason_id='lucky_wheel'
  AND partition_date BETWEEN '2026-09-06' AND '2026-09-17'
""", 'TRINO_HF'))

print("== A2 09-16 当天逐小时 ==")
print(execute_sql("""
SELECT substr(cast(created_at as varchar),1,13) h, count(*) n
FROM v1090.ods_user_asset
WHERE server_id='2750' AND asset_id='Item_1128' AND change_type='2' AND reason_id='lucky_wheel'
  AND partition_date='2026-09-16'
GROUP BY 1 ORDER BY 1
""", 'TRINO_HF'))

# B. 名单内谁已自己抽中过皮肤
print("== B 已拥有皮肤 5302301 ==")
print(execute_sql("""
SELECT user_id, reason_id, change_type, created_at FROM v1090.ods_user_asset
WHERE server_id='2750' AND asset_id='Item_5302301' AND change_type='1' AND partition_date>='2026-09-01'
ORDER BY created_at
""", 'TRINO_HF'))
