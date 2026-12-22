from pathlib import Path
from datetime import datetime, timedelta
import json, sys, subprocess, csv, io
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,'C:/ADHD_agent/.agents/skills/ai-to-sql/scripts')
from query_trino import execute_sql
CUTOFF=datetime.fromisoformat('2026-12-02 08:15:00')
SHA='005dc53e66c1a30774144e8707f077236f943bc0'
DEV='a204ed8dcd3fffa31b2ba4238661bd8e58fa7f96'
repo='C:/x3-project'
def git(*args):
    return subprocess.check_output(['git','-C',repo,*args]).decode('utf-8-sig')
def tsv(name,ref=SHA):
    rows=list(csv.reader(io.StringIO(git('show',f'{ref}:gdconfig/tsv/{name}.tsv')),delimiter='\t'))
    i=next(i for i,r in enumerate(rows) if r and r[0]=='ID')
    return {r[0]:dict(zip(rows[i],r)) | {'_remark':r[1]} for r in rows[i+1:] if r and r[0].isdigit() and len(r)>1}
servers=json.loads((ROOT/'sql/servers.json').read_text('utf-8-sig'))['data']
cfg=tsv('Server__Server')
for rec in servers:
    n=int(rec['server_id']); t=datetime.fromisoformat(rec['t0'])
    assert rec['server_id'] in cfg
    rec.update(cohort='historic' if n<=2890 else 'complete' if n<=3050 else 'recent',full=max(0,min(33,(CUTOFF-t).days)))
assert len(servers)==62
sv=[x for x in servers if x['full']]
def write(name,data):
    (ROOT/'sql'/f'{name}.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
v=',\n'.join("('%s', TIMESTAMP '%s', %s, '%s')"%(x['server_id'],x['t0'],x['full'],x['cohort']) for x in sv)
s=f"WITH s(server_id,t0,ndays,cohort) AS (VALUES {v})"
part="partition_date BETWEEN '2026-07-27' AND '2026-12-02'"
age="1+CAST(floor(date_diff('millisecond',s.t0,f.created_at)/86400000.0) AS integer)"
window="f.created_at >= s.t0 AND f.created_at < date_add('day',s.ndays,s.t0)"
order_from=f"""FROM v1090.ods_user_order f JOIN s ON s.server_id=f.server_id
WHERE {part} AND {window} AND pay_status=1 AND actual_charge>0 AND pay_price>0"""
money="upper(coalesce(currency_type,''))"
o=f"""o AS (SELECT f.server_id,s.cohort,{age} d,user_id,iap_id, {money} cur, pay_price, shop_type, try_cast(pay_channel as integer) channel, order_id {order_from})"""
uids="concat(server_id,'_',user_id)"
stage="""CASE WHEN d<=3 THEN 1 WHEN d<=7 THEN 2 WHEN d<=13 THEN 3 WHEN d<=15 THEN 4 WHEN d<=18 THEN 5 WHEN d<=21 THEN 6 WHEN d<=27 THEN 7 WHEN d<=32 THEN 8 ELSE 9 END"""
cash="cur NOT IN ('TOKEN','GIFT','')"
queries={
'orders_daily':s+','+o+f""" SELECT server_id,d,count(DISTINCT user_id) buyers, count(*) orders,
sum(pay_price) rev, sum(if(cur='TOKEN',pay_price,0)) token,
sum(if({cash},pay_price,0)) direct, count(DISTINCT if({cash},user_id,NULL)) direct_buyers
FROM o GROUP BY 1,2 ORDER BY 1,2""",
'login_daily':s+f""" SELECT f.server_id,{age} d,count(DISTINCT user_id) dau
FROM v1090.ods_user_login f JOIN s ON s.server_id=f.server_id WHERE {part} AND {window} GROUP BY 1,2 ORDER BY 1,2""",
'first_daily':s+','+o+f""", u AS (SELECT server_id,user_id,min(d) first_day,min(if({cash},d,NULL)) first_cash,
min_by(iap_id, concat(lpad(cast(d as varchar),2,'0'),coalesce(order_id,''))) first_iap
FROM o WHERE user_id IS NOT NULL GROUP BY 1,2)
SELECT server_id,first_day d,count(*) first_buyers FROM u GROUP BY 1,2 ORDER BY 1,2""",
'stage_window':s+','+o+f""" SELECT cohort,{stage} stage,count(DISTINCT {uids}) buyers, count(*) orders,sum(pay_price) rev,
count(DISTINCT if({cash},{uids},null)) direct_buyers
FROM o GROUP BY 1,2 ORDER BY 1,2""",
'channel':s+','+o+""" SELECT cohort,cur,channel,shop_type,count(*) orders,sum(pay_price) rev,
count(DISTINCT order_id) distinct_order_ids,count_if(order_id IS NULL or order_id='') no_id 
FROM o GROUP BY 1,2,3,4 ORDER BY 1,6 DESC""",
'activity':s+f""", a AS (
SELECT f.server_id, s.cohort, try(json_extract_scalar(attribute1,'$.activityCfgID')) cfg,
CAST(activity_start_time AS varchar) st,CAST(activity_end_time AS varchar) en,count(DISTINCT user_id) u
FROM v1090.ods_user_activity f JOIN s ON s.server_id=f.server_id
WHERE {part} AND activity_type='0' AND activity_start_time >= s.t0 - INTERVAL '2' DAY
AND activity_start_time < date_add('day',s.ndays,s.t0) AND f.created_at < TIMESTAMP '2026-12-02 08:15:00'
GROUP BY 1,2,3,4,5) SELECT * FROM a WHERE cfg IS NOT NULL ORDER BY 1,3,4""",
'dim_iap':"""SELECT iap_id,max_by(iap_id_name,row(coalesce(etl_time,TIMESTAMP '2000-01-01 00:00:00'),coalesce(iap_id_name,''))) name,max_by(iap_type,etl_time) line,max_by(iap_type2,etl_time) form,max_by(iap_type3,etl_time) scene,max_by(iap_type4,etl_time) family,count(*) dim_rows FROM v1090.dim_iap GROUP BY 1""",
'freshness':"""SELECT 'order' src,partition_date,count(*) n,cast(max(created_at) as varchar) max_ts FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-29' AND '2026-12-02' GROUP BY 1,2 UNION ALL
SELECT 'login',partition_date,count(*),cast(max(created_at) as varchar) FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-29' AND '2026-12-02' GROUP BY 1,2 ORDER BY 1,2""",
}
for cohort in ['historic','complete','recent']:
    queries['sku_'+cohort]=s+','+o+f""" SELECT d,iap_id,count(DISTINCT {uids}) buyers,count(*) orders,sum(pay_price) rev,sum(if(cur='TOKEN',pay_price,0)) token
FROM o WHERE cohort='{cohort}' GROUP BY 1,2 ORDER BY 1,5 DESC"""
def run(name):
    sql=queries[name]
    (ROOT/'sql'/f'{name}.sql').write_text(sql+'\n',encoding='utf-8')
    lim=75000
    result=execute_sql(sql,lim,'TRINO_HF')
    assert result['row_count']<min(lim,50000), name
    assert result['row_count']>0, name
    write(name,result['data'])
    print(name,result['row_count'],flush=True)
if __name__=='__main__':
    write('eligible_servers',servers)
    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(run,sys.argv[1:] or [k for k in queries if k!='activity']))
