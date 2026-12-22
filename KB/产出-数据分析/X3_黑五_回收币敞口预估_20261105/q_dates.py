import sys
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
r = execute_sql("""SELECT asset_id, partition_date, count(DISTINCT user_id) u, sum(change_count) n
 FROM v1090.ods_user_asset WHERE asset_id IN ('Item_1202','Item_1227','Item_1235','Item_1201')
 AND reason_id='item_op_activity_close_item_recycle' AND change_type='2' AND partition_date>='2026-08-01'
 GROUP BY 1,2 ORDER BY 1,2""", 'TRINO_HF')
print(r if isinstance(r,str) else r)
