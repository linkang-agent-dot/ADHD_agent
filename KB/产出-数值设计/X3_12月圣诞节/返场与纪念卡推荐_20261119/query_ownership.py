import concurrent.futures
from query_data import run
Q={
 'hero_ownership_active':"""WITH active AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-12' AND '2026-11-18' AND try_cast(server_id AS bigint) BETWEEN 1000 AND 9997),
 hero AS (SELECT DISTINCT user_id,hero_id FROM iceberg.v1090.ods_user_hero WHERE partition_date BETWEEN '2024-01-01' AND '2026-11-18' AND hero_id IN ('1030','1017','1034','1043','1022','1051','1052'))
 SELECT hero_id,count(distinct h.user_id) owners,(SELECT count(*) FROM active) active_players FROM hero h JOIN active a ON h.user_id=a.user_id GROUP BY 1 ORDER BY 1""",
 'card_paid_buyers_dedup':"SELECT count(distinct user_id) buyers,count(*) payment_events,sum(pay_price) usd FROM (SELECT DISTINCT user_id,order_id,created_at,iap_id,pay_price FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND pay_status=1 AND iap_id IN ('2801128','2801129','2801130'))",
 'p1_claim_payer_overlap':"""WITH claims AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND asset_id='Item_180097' AND change_type='1'),
 buyers AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND pay_status=1 AND iap_id IN ('2801128','2801129','2801130'))
 SELECT count(*) claimants,count(b.user_id) direct_paying_claimants FROM claims c LEFT JOIN buyers b ON c.user_id=b.user_id""",
}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),Q.items()))
