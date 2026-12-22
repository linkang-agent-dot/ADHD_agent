import concurrent.futures
from query_data import run
Q={
 'daily_types':"SELECT snapshot_type,count(*) n,substr(min(snapshot_value),1,700) example FROM iceberg.v1090.ods_user_daily WHERE partition_date='2026-11-18' GROUP BY 1 ORDER BY n DESC",
 'hero_events_types':"SELECT hero_id,change_type,count(distinct user_id) users,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_hero WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-18' AND hero_id IN ('1030','1017','1034','1043','1022','1051','1052') GROUP BY 1,2 ORDER BY 1,2",
 'skin_sales_windows':"""WITH ranges(label,s,e) AS (VALUES ('返场早期','2026-04-16','2026-04-30'),('9月','2026-09-01','2026-09-30'),('10月完整月','2026-10-01','2026-10-31'),('11月截至19日','2026-11-01','2026-11-19')),
 sales AS (SELECT DISTINCT user_id,order_id,created_at,iap_id,pay_price,partition_date FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-04-16' AND '2026-11-19' AND pay_status=1 AND pay_price>0 AND iap_id IN ('19218','19244','19245','19246','19357','2020004','2020005','2020006','2020007','2020008','2020010','2020018','2020019','2020020','2020021','2020022','2020024')),
 mapped AS (SELECT *,CASE WHEN iap_id IN ('2020004','2020005','2020006','2020007','2020008','2020010') THEN '103001' WHEN iap_id IN ('2020018','2020019','2020020','2020021','2020022','2020024') THEN '102201' WHEN iap_id='19218' THEN '105102' WHEN iap_id='19357' THEN '105202' ELSE '103402' END skin_id FROM sales)
 SELECT r.label,r.s,r.e,skin_id,count(distinct user_id) buyers,count(*) payment_events,sum(pay_price) usd,min(created_at) observed_first,max(created_at) observed_last FROM mapped m JOIN ranges r ON m.partition_date BETWEEN r.s AND r.e GROUP BY 1,2,3,4 ORDER BY r.s,skin_id""",
 'card_direct_sales':"SELECT iap_id,count(distinct user_id) buyers,count(*) payment_events,sum(pay_price) usd,min(created_at) first_at,max(created_at) last_at FROM (SELECT DISTINCT user_id,order_id,created_at,iap_id,pay_price FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND pay_status=1 AND iap_id IN ('2801128','2801129','2801130')) GROUP BY 1 ORDER BY 1",
}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),Q.items()))
