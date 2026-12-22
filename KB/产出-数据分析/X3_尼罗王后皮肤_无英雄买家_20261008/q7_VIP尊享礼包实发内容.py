import sys
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
s="""SELECT a.reason_sub_id, a.asset_id, d.asset_name, count(distinct a.user_id) u, max(a.partition_date) ma
FROM v1090.ods_user_asset a LEFT JOIN v1090.dim_asset d ON d.asset_id=a.asset_id
WHERE a.reason_id='buy_gift' AND a.reason_sub_id IN ('20001','20002','20003','20004','20005','20006','20007','20008','20009','20010','20011','20012')
 AND a.change_type='1' AND a.partition_date>='2024-01-01' AND (d.asset_name LIKE '英雄%' OR d.asset_name LIKE '信物%' OR d.asset_name LIKE '%宝箱%')
GROUP BY 1,2,3 ORDER BY 1,4 DESC"""
for r in execute_sql(s,'TRINO_HF'): print(r)
