import sys,json
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
ids="','".join('Item_1800%02d'%i for i in range(85,101))
s=f"""SELECT asset_id,count(distinct user_id) users,count(distinct CASE WHEN reason_id='buy_gift' THEN user_id END) payers,min(partition_date) d0,max(partition_date) d1
FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-06-01' AND '2026-12-10' AND change_type='1' AND asset_id IN ('{ids}')
AND CAST(server_id AS integer) BETWEEN 1000 AND 9997 GROUP BY 1 ORDER BY 1"""
r=execute_sql(s,'TRINO_HF')
json.dump(r,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for x in r: print(x['asset_id'],x['users'],x['payers'],x['d0'],x['d1'])
