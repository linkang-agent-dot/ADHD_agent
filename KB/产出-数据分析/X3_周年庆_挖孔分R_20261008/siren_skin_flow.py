import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as m
sv=m.SERVER_FILTER.replace("o.server_id","server_id")
q=f"""SELECT asset_id, change_type, reason_id, CASE WHEN 1=1 {sv} THEN 'in96' ELSE 'other' END seg,
 count(*) n, count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) qty, min(created_at) f, max(created_at) l
FROM v1090.ods_user_asset WHERE asset_id IN ('Item_54001','Item_54002','Item_180092') AND partition_date >= '2026-08-20'
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"""
for r in execute_sql(q,'TRINO_HF'): print(r)
