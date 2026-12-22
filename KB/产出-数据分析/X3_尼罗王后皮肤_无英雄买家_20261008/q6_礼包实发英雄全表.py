import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
sql="""SELECT a.asset_id, d.asset_name, a.reason_sub_id, i.iap_id_name, count(distinct a.user_id) u, min(a.partition_date) mi, max(a.partition_date) ma
FROM v1090.ods_user_asset a
LEFT JOIN v1090.dim_asset d ON d.asset_id=a.asset_id
LEFT JOIN (SELECT DISTINCT cast(iap_id as varchar) iap_id, iap_id_name FROM v1090.dim_iap) i ON i.iap_id=a.reason_sub_id
WHERE a.asset_id LIKE 'Item_50%' AND d.asset_name LIKE '英雄-%' AND a.change_type='1' AND a.reason_id='buy_gift' AND a.partition_date>='2024-01-01'
GROUP BY 1,2,3,4 ORDER BY u DESC LIMIT 80"""
for r in execute_sql(sql,'TRINO_HF'): print(r)
