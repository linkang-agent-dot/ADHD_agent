"""Read-only warehouse evidence; SQL and unmodified API results retained."""
from pathlib import Path
import sys,json,datetime,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/组件定价_2048'
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
QUERIES={
'x3_discover':('TRINO_HF',"""SELECT iap_id,max(iap_id_name) name,max(iap_price) price,max(iap_type) type
FROM v1090.dim_iap WHERE regexp_like(iap_id_name,'金字塔|柔情海湾|主城|岛屿|月影华裳|赛米拉|黑潮舰长')
GROUP BY 1 ORDER BY 1"""),
'x3_city_sales':('TRINO_HF',"""WITH base AS (
SELECT iap_id,user_id,partition_date,pay_price FROM v1090.ods_user_order
WHERE partition_date BETWEEN '2026-04-08' AND '2026-11-09' AND pay_status=1 AND actual_charge>0
AND iap_id IN ('210617','210921'))
SELECT iap_id,substr(partition_date,1,7) mon,count(*) orders,count(DISTINCT user_id) buyers,
round(sum(pay_price),2) revenue,min(partition_date) first_day,max(partition_date) last_day
FROM base GROUP BY 1,2 ORDER BY 1,2"""),
'p2_component_exchange':('TRINO_AWS',"""SELECT asset_id,reason_id,reason_sub_id,change_type,count(*) events,count(DISTINCT user_id) users,
sum(try_cast(change_count AS bigint)) quantity,min(partition_date) first_day,max(partition_date) last_day
FROM v1041.ods_user_asset WHERE partition_date BETWEEN '2026-06-24' AND '2026-07-01'
AND asset_id IN ('11119595','11119599','11119603','111111018','11112847','11112848','11112849')
AND (reason_id='activity_exchange' OR (asset_id='111111018' AND change_type='1'))
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"""),
}
def main():
 OUT.mkdir(exist_ok=True);(OUT/'sql').mkdir(exist_ok=True);name=sys.argv[1]
 if name in QUERIES:ds,sql=QUERIES[name]
 else:ds='TRINO_HF' if name.startswith('x3_') else 'TRINO_AWS';sql=(OUT/'sql'/(name+'.sql')).read_text('utf8')
 p=OUT/'sql'/(name+'.sql');p.write_text(sql,encoding='utf8');stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
 try:
  result=execute_sql(sql,limit=5000,datasource=ds);assert result['row_count']<5000,'possible truncation'
  result['audit']={'started_utc':stamp,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'datasource':ds,'sql_sha256':hashlib.sha256(sql.encode()).hexdigest(),'sql_file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'hash_scope':'sql_sha256=caller LF UTF8 input; sql_file_sha256=actual stored bytes; wrapper strips outer whitespace before dispatch'};(OUT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8');print(name,result['row_count']);print(json.dumps(result['data'][:30],ensure_ascii=False,default=str))
 except Exception as e:
  (OUT/(name+'_error.json')).write_text(json.dumps({'started_utc':stamp,'error':str(e)},ensure_ascii=False,indent=2),encoding='utf8');raise
if __name__=='__main__':main()
