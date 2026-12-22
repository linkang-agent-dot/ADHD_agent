import sys,json
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
ids=['19244','19245','19246','19374','19375','19376','19377','19378','19379','19408','19409','19410','19411','19412','19413']
s="""SELECT iap_id,count(distinct user_id) buyers,round(sum(pay_price),2) usd,min(partition_date) d0,max(partition_date) d1
FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-07-01' AND '2026-12-10' AND pay_status=1
AND CAST(server_id AS integer) BETWEEN 1000 AND 9997 AND iap_id IN ('%s') GROUP BY 1 ORDER BY 1""" % "','".join(ids)
r=execute_sql(s,'TRINO_HF')
json.dump(r,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for x in r: print(x['iap_id'],x['buyers'],x['usd'],x['d0'],x['d1'])
