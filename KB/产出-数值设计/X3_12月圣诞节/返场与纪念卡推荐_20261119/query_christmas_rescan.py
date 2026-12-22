import concurrent.futures
from query_data import run
Q={
 'christmas_rescan_iap':"SELECT iap_id,iap_id_name,iap_price,iap_type,note FROM iceberg.v1090.dim_iap WHERE iap_id IN ('210516','210518','2023005','2023006','2023007','2023008')",
 'christmas_rescan_sales':"""SELECT iap_id,substr(partition_date,1,7) month,count(distinct user_id) buyers,count(*) payment_events,sum(pay_price) usd,min(created_at) first_at,max(created_at) last_at FROM (SELECT DISTINCT user_id,order_id,created_at,iap_id,pay_price,partition_date FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2025-12-01' AND '2026-11-19' AND created_at<TIMESTAMP '2026-11-19 16:00:00' AND try_cast(server_id AS bigint) BETWEEN 1000 AND 9997 AND pay_status=1 AND pay_price>0 AND iap_id IN ('210516','210518','2023005','2023006','2023007','2023008')) GROUP BY 1,2 ORDER BY month,iap_id""",
 'christmas_rescan_gains':"SELECT asset_id,reason_id,reason_sub_id,substr(partition_date,1,7) month,count(distinct user_id) users,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2025-12-01' AND '2026-11-19' AND created_at<TIMESTAMP '2026-11-19 16:00:00' AND try_cast(server_id AS bigint) BETWEEN 1000 AND 9997 AND asset_id IN ('Item_5303001','Item_5303901','HeroSkin_103901') AND change_type='1' GROUP BY 1,2,3,4 ORDER BY asset_id,month",
 'christmas_rescan_hero':"""WITH active AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-12' AND '2026-11-18' AND try_cast(server_id AS bigint) BETWEEN 1000 AND 9997), h AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_hero WHERE partition_date BETWEEN '2024-01-01' AND '2026-11-18' AND hero_id IN ('1039','10391')) SELECT count(*) owners,(SELECT count(*) FROM active) active_players FROM h JOIN active a ON h.user_id=a.user_id""",
}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),Q.items()))
