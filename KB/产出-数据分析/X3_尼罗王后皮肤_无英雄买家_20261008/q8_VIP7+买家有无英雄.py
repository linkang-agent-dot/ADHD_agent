import sys
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
T='v1090.ods_user_asset'
s=f"""WITH v AS (SELECT DISTINCT user_id FROM {T} WHERE reason_id='buy_gift' AND reason_sub_id IN ('20007','20008','20009','20010','20011','20012') AND asset_id='Item_51023' AND change_type='1' AND partition_date>='2024-01-01'),
h AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id LIKE 'Item_50023%' AND change_type='1' AND partition_date>='2024-01-01'),
b AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id='Item_5302301' AND change_type='1' AND reason_id='activity_exchange' AND partition_date>='2026-09-20')
SELECT 'VIP7+买家' g, count(*) n, sum(case when h.user_id is not null then 1 else 0 end) has_hero FROM v LEFT JOIN h ON v.user_id=h.user_id
UNION ALL SELECT '皮肤兑换买家且买过VIP7+', count(*), sum(case when h.user_id is not null then 1 else 0 end) FROM b JOIN v ON b.user_id=v.user_id LEFT JOIN h ON b.user_id=h.user_id"""
for r in execute_sql(s,'TRINO_HF'): print(r)
