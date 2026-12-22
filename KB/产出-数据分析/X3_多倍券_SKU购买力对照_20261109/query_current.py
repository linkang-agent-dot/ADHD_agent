"""Reproducible, read-only Datain 1090 queries. All prices are USD pay_price."""
import concurrent.futures
import json
import os
from pathlib import Path
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
from get_game_info import get_game_info

ROOT = Path(__file__).resolve().parent
CASE = Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\扩白名单与定向跳转_20261109')
proposal = json.loads((CASE/'sku_proposal.json').read_text(encoding='utf-8'))
IDS = [x for ids in proposal['recommended_first_wave'].values() for x in ids]
TARGET = ','.join("'"+x+"'" for x in IDS)
BASE = """SELECT * FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
AND pay_status=1 AND actual_charge>0"""
WINDOWS = f"""WITH src AS ({BASE}), w AS (
SELECT '30d' AS window, * FROM src UNION ALL
SELECT '7d' AS window, * FROM src WHERE partition_date>='2026-11-02')"""

JOBS = {
'daily': f"""WITH src AS ({BASE}) SELECT partition_date,count(*) orders,
count(distinct order_id) distinct_orders,count(distinct user_id) payers,
round(sum(pay_price),2) gmv FROM src GROUP BY 1 ORDER BY 1""",
'sku_metrics': WINDOWS+""", u AS (
SELECT window,iap_id,user_id,count(*) orders, sum(pay_price) gmv,
count(distinct partition_date) days FROM w GROUP BY 1,2,3)
SELECT window,iap_id,sum(orders) orders,count(*) buyers,round(sum(gmv),2) gmv,
count_if(orders>1) repeat_buyers,max(orders) max_user_orders,
round(max(gmv),2) max_user_gmv,round(avg(days),4) average_buying_days
FROM u GROUP BY 1,2 ORDER BY 1,gmv DESC""",
'overview': WINDOWS+f""" SELECT window,count(*) orders,count(distinct order_id) distinct_orders,
count(distinct user_id) payers,count(distinct server_id) servers,round(sum(pay_price),2) gmv,
count_if(iap_id IN ({TARGET})) selected_orders,
count(distinct CASE WHEN iap_id IN ({TARGET}) THEN user_id END) selected_buyers,
round(sum(CASE WHEN iap_id IN ({TARGET}) THEN pay_price ELSE 0 END),2) selected_gmv
FROM w GROUP BY 1 ORDER BY 1""",
'prices': f"""WITH src AS ({BASE}) SELECT iap_id,round(pay_price,2) price,
count(*) orders,count(distinct order_id) distinct_orders,count(distinct user_id) buyers,
round(sum(pay_price),2) gmv,cast(min(created_at) as varchar) first_sale,
cast(max(created_at) as varchar) last_sale,count(distinct server_id) servers
FROM src GROUP BY 1,2 ORDER BY 1,2""",
}

def query(name, sql):
    (ROOT/(name+'.sql')).write_text(sql, encoding='utf-8')
    start=time.time()
    result=execute_sql(sql, limit=1000000, datasource='TRINO_HF')
    assert result['row_count']<1000000
    result.update(queried_at=time.strftime('%Y-%m-%d %H:%M:%S'), datasource='TRINO_HF',
                  seconds=round(time.time()-start,2),game_cd=1090)
    (ROOT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(name,result['row_count'],flush=True)

if __name__=='__main__':
    info=get_game_info()
    (ROOT/'permissions.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    assert any(str(g.get('game_cd'))=='1090' and g.get('datasource')=='TRINO_HF' for g in info['games']), 'X3 permission/environment mismatch'
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(query,n,s) for n,s in JOBS.items()]
        for f in concurrent.futures.as_completed(futures): f.result()
