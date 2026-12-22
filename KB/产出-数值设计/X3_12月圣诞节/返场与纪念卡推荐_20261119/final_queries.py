import concurrent.futures
from query_data import run,ROOT
names=['skin_sales_windows','card_direct_sales','card_paid_buyers_dedup','p1_claim_payer_overlap','card_claims_dedup']
scope="try_cast(server_id AS bigint) BETWEEN 1000 AND 9997 AND created_at < TIMESTAMP '2026-11-19 16:00:00' AND "
queries={}
for name in names:
    sql=(ROOT/(name+'.sql')).read_text(encoding='utf-8')
    if "created_at < TIMESTAMP '2026-11-19 16:00:00'" not in sql:
        for table in ['ods_user_order','ods_user_asset']:
            sql=sql.replace('FROM iceberg.v1090.'+table+' WHERE','FROM iceberg.v1090.'+table+' WHERE '+scope)
    if name.startswith('card') or name=='p1_claim_payer_overlap':
        if 'pay_price>0' not in sql:sql=sql.replace('pay_status=1','pay_status=1 AND pay_price>0')
    queries[name]=sql
queries['sales_window_active']="""WITH ranges(label,s,e) AS (VALUES ('9月','2026-09-01','2026-09-30'),('10月完整月','2026-10-01','2026-10-31'),('11月截至19日','2026-11-01','2026-11-19'))
 SELECT r.label,count(distinct l.user_id) active_players FROM iceberg.v1090.ods_user_login l JOIN ranges r ON l.partition_date BETWEEN r.s AND r.e WHERE l.partition_date BETWEEN '2026-09-01' AND '2026-11-19' AND try_cast(l.server_id AS bigint) BETWEEN 1000 AND 9997 AND l.created_at<TIMESTAMP '2026-11-19 16:00:00' GROUP BY 1"""
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),queries.items()))
