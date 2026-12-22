import sys, json, os, concurrent.futures, subprocess
sys.stdout.reconfigure(encoding='utf-8')
if not os.environ.get('DATAIN_API_KEY'):
    try:
        import winreg
        k=winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment')
        os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
    except Exception as e: print('no key in registry',type(e).__name__)
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
B="FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0"
CARDS="'30001','30002','30003','30004','30005','30006','30007','30008','30009','30010','30011','30012','30013','30014'"
Q={
'cards30d':f"SELECT iap_id,round(min(pay_price),2) pmin,round(max(pay_price),2) pmax,count(*) orders,count(distinct user_id) buyers,round(sum(pay_price),2) gmv {B} AND partition_date BETWEEN '2026-10-14' AND '2026-11-12' AND iap_id IN ({CARDS}) GROUP BY 1 ORDER BY 1",
'bands':f"""WITH u AS (SELECT user_id,sum(pay_price) s,
 max(CASE WHEN iap_id='30001' THEN 1 ELSE 0 END) m1,max(CASE WHEN iap_id='30005' THEN 1 ELSE 0 END) m5,
 max(CASE WHEN iap_id IN ('30001','30005') THEN 1 ELSE 0 END) anym,
 max(CASE WHEN iap_id IN ({CARDS}) THEN 1 ELSE 0 END) anycard
 {B} AND partition_date BETWEEN '2026-10-14' AND '2026-11-12' GROUP BY 1)
SELECT CASE WHEN s<10 THEN 'a <10' WHEN s<50 THEN 'b 10-50' WHEN s<200 THEN 'c 50-200' WHEN s<500 THEN 'd 200-500' WHEN s<1000 THEN 'e 500-1000' ELSE 'f 1000+' END band,
 count(*) payers,sum(m1) m1,sum(m5) m5,sum(anym) anym,sum(anycard) anycard,round(sum(s),0) gmv FROM u GROUP BY 1 ORDER BY 1""",
'trend':f"""SELECT substr(partition_date,1,7) mth,count(distinct user_id) payers,
 count(distinct CASE WHEN iap_id='30001' THEN user_id END) m1,count(distinct CASE WHEN iap_id='30005' THEN user_id END) m5,
 count(distinct CASE WHEN iap_id IN ('30001','30005') THEN user_id END) anym,
 round(sum(CASE WHEN iap_id IN ({CARDS}) THEN pay_price ELSE 0 END),0) card_gmv, round(sum(pay_price),0) gmv
 {B} AND partition_date BETWEEN '2026-05-01' AND '2026-11-12' GROUP BY 1 ORDER BY 1""",
'renew':f"""WITH p AS (SELECT DISTINCT user_id {B} AND iap_id='30001' AND partition_date BETWEEN '2026-09-14' AND '2026-10-13'),
 c AS (SELECT DISTINCT user_id {B} AND iap_id='30001' AND partition_date BETWEEN '2026-10-14' AND '2026-11-12'),
 a AS (SELECT DISTINCT user_id {B} AND partition_date BETWEEN '2026-10-14' AND '2026-11-12')
 SELECT (SELECT count(*) FROM p) prev_buyers,(SELECT count(*) FROM p JOIN c USING(user_id)) renewed,(SELECT count(*) FROM p JOIN a USING(user_id)) prev_still_paying,(SELECT count(*) FROM c) cur_buyers""",
}
def run(n):
    r=execute_sql(Q[n],limit=100000,datasource='TRINO_HF'); return n,r
out={}
with concurrent.futures.ThreadPoolExecutor(4) as ex:
    for n,r in ex.map(run,Q): out[n]=r
json.dump(out,open('sub_rate.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for n,r in out.items():
    print('==',n,r.get('row_count'))
    rows=r.get('rows') or r.get('data') or r
    print(json.dumps(rows,ensure_ascii=False,default=str)[:2500])
