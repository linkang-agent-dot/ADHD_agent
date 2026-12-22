import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
q = """SELECT partition_date, change_type, count(*) c, count(distinct user_id) u FROM v1090.ods_user_asset
WHERE partition_date>='2026-11-13' AND asset_id='CustomCard_2330002' GROUP BY 1,2 ORDER BY 1,2"""
for r in execute_sql(q, "TRINO_HF"): print(r)
