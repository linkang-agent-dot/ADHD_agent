import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
q = """SELECT created_at, asset_id, change_type, reason_id, reason_sub_id, change_count, balance
FROM v1090.ods_user_asset
WHERE partition_date='2026-11-16' AND user_id='2297979'
 AND created_at BETWEEN TIMESTAMP '2026-11-16 08:31:00' AND TIMESTAMP '2026-11-16 08:34:00' ORDER BY created_at"""
for r in execute_sql(q, "TRINO_HF"): print(str(r['created_at'])[:19], r['asset_id'], r['change_type'], r['reason_id'], r['reason_sub_id'], r['change_count'], r['balance'])
