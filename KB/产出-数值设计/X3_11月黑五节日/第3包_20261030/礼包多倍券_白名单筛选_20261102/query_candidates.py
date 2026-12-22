"""Read-only coupon shortlist queries. No source/config mutations."""
import sys,os,json,time,subprocess,argparse,concurrent.futures
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
OUT=Path(__file__).resolve().parent
def query(name,sql):
    (OUT/(name+'.sql')).write_text(sql,encoding='utf-8')
    t=time.time(); result=execute_sql(sql,limit=1000000,datasource='TRINO_HF')
    assert result['row_count']<1000000
    result.update(query=name,datasource='TRINO_HF',queried_at=time.strftime('%Y-%m-%d %H:%M:%S'),seconds=round(time.time()-t,2))
    (OUT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(name,result['row_count'],json.dumps(result['data'][:2],ensure_ascii=False,default=str),flush=True)
    return result['data']
def main():
    jobs={
    'order_schema':'SHOW COLUMNS FROM iceberg.v1090.ods_user_order',
    'login_schema':'SHOW COLUMNS FROM iceberg.v1090.dl_user_login_sum',
    'basic_schema':'SHOW COLUMNS FROM iceberg.v1090.dl_user_basic_info_d',
    'new_schema':'SHOW COLUMNS FROM iceberg.v1090.dl_new_user',
    'iap_dictionary':'SELECT * FROM iceberg.v1090.dim_iap',
    'sales30':"""SELECT iap_id,round(pay_price,2) price,count(*) orders,count(distinct order_id) distinct_orders,
      count(distinct user_id) buyers,round(sum(pay_price),2) gmv,cast(min(created_at) as varchar) first_sale,
      cast(max(created_at) as varchar) last_sale FROM iceberg.v1090.ods_user_order
      WHERE partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND pay_status=1 AND actual_charge>0
      GROUP BY 1,2 ORDER BY gmv DESC""",
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
      for f in concurrent.futures.as_completed([pool.submit(query,k,v) for k,v in jobs.items()]): f.result()
if __name__=='__main__':main()
