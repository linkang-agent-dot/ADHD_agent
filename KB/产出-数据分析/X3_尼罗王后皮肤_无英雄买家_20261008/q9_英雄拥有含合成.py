import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
def run(n,s):
    print('=====',n)
    for r in execute_sql(s,'TRINO_HF')[:30]: print(r)
T='v1090.ods_user_asset'
run('51023_consume_reasons',f"""SELECT reason_id, count(distinct user_id) u, count(*) n FROM {T} WHERE asset_id='Item_51023' AND change_type='2' AND partition_date>='2024-01-01' GROUP BY 1 ORDER BY 2 DESC""")
run('buyers_hero_v2',f"""WITH b AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id='Item_5302301' AND change_type='1' AND reason_id='activity_exchange' AND partition_date>='2026-09-20'),
h1 AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id LIKE 'Item_50023%' AND change_type='1' AND partition_date>='2024-01-01'),
h2 AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id='Item_51023' AND change_type='2' AND lower(reason_id) LIKE '%fusion%' AND partition_date>='2024-01-01')
SELECT count(*) buyers, sum(case when h1.user_id is not null then 1 else 0 end) via_item, sum(case when h2.user_id is not null then 1 else 0 end) via_fusion,
 sum(case when h1.user_id is not null or h2.user_id is not null then 1 else 0 end) has_hero
FROM b LEFT JOIN h1 ON b.user_id=h1.user_id LEFT JOIN h2 ON b.user_id=h2.user_id""")
