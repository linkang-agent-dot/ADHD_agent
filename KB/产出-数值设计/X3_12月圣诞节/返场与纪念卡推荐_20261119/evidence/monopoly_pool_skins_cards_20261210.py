import sys,json
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
items="','".join(['Item_5300601','Item_5302301','Item_530202','Item_5303602','Item_5304502','Item_5302201','Item_5300901','Item_5304402','Item_5303401','Item_5303701','Item_5304701','Item_5304003','Item_5301703'])
Q={
'skin_ex':f"""SELECT asset_id,count(distinct user_id) users,min(partition_date) d0,max(partition_date) d1 FROM iceberg.v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-06-01' AND '2026-12-10' AND reason_id='activity_exchange' AND change_type='1' AND asset_id IN ('{items}')
AND CAST(server_id AS integer) BETWEEN 1000 AND 9997 GROUP BY 1 ORDER BY users DESC""",
'card_buy':"""SELECT asset_id,reason_id,count(distinct user_id) users,min(partition_date) d0,max(partition_date) d1 FROM iceberg.v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-06-01' AND '2026-12-10' AND change_type='1' AND asset_id LIKE 'Card_%'
AND regexp_like(asset_id,'^Card_(8[5-9]|9[0-9]|100)$') AND CAST(server_id AS integer) BETWEEN 1000 AND 9997 GROUP BY 1,2 ORDER BY 1,3 DESC""",
}
out={}
for k,s in Q.items():
    try: out[k]=execute_sql(s,'TRINO_HF')
    except Exception as e: out[k]='ERR '+str(e)[:300]
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
