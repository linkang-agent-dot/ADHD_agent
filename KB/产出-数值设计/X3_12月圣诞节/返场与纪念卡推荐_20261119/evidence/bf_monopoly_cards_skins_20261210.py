import sys,json
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
Q={
'card_packs':"""SELECT iap_id,count(distinct user_id) buyers,count(distinct order_id) orders,round(sum(pay_price),2) usd,min(partition_date) d0,max(partition_date) d1
FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-15' AND '2026-12-10' AND pay_status=1 AND CAST(server_id AS integer) BETWEEN 1000 AND 9997
AND iap_id IN (%s) GROUP BY 1 ORDER BY 1""" % ','.join("'%d'"%i for i in range(2801120,2801149)),
'skin_get':"""SELECT asset_id,change_type,reason_id,count(distinct user_id) users,min(partition_date) d0,max(partition_date) d1
FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-15' AND '2026-12-10'
AND (asset_id LIKE '%104701%' OR asset_id LIKE '%104003%' OR asset_id LIKE '%101703%' OR asset_id LIKE '%5304701%' OR asset_id LIKE '%5304003%' OR asset_id LIKE '%5301703%') GROUP BY 1,2,3 ORDER BY 1,4 DESC LIMIT 60""",
}
out={}
for k,s in Q.items():
    try: out[k]=execute_sql(s,'TRINO_HF')
    except Exception as e: out[k]='ERR '+str(e)[:300]
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
print('ok')
