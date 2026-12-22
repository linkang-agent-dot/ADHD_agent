import sys
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
for a in ['Item_1202','Item_230015','Item_1243']:
    r = execute_sql(f"""SELECT reason_id, change_type, count(DISTINCT user_id) u, sum(change_count) n, min(partition_date) d0, max(partition_date) d1
     FROM v1090.ods_user_asset WHERE asset_id='{a}' AND partition_date>='2026-07-01' GROUP BY 1,2 ORDER BY n DESC LIMIT 30""", 'TRINO_HF')
    print('==',a); [print(x) for x in (r or [])]
