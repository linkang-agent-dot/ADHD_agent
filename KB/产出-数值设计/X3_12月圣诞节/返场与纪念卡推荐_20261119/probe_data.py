import concurrent.futures
from query_data import run
queries={
 'schema_iap':'SHOW COLUMNS FROM iceberg.v1090.dim_iap',
 'balance_prefixes':"SELECT split_part(asset_id,'_',1) kind,count(*) n,approx_distinct(user_id) users,max(partition_date) latest FROM iceberg.v1090.dl_active_user_asset_balance_d WHERE partition_date BETWEEN '2026-11-17' AND '2026-11-18' GROUP BY 1 ORDER BY n DESC LIMIT 25",
 'asset_freshness':"SELECT max(partition_date) last_partition,max(created_at) last_event FROM iceberg.v1090.ods_user_asset WHERE partition_date>='2026-11-18'",
 'card_claims':"SELECT asset_id,reason_id,reason_sub_id,activity_id,count(distinct user_id) users,sum(try_cast(change_count AS double)) quantity,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-19' AND asset_id IN ('Item_180097','Item_180098','Item_180099','Item_180100') AND change_type='1' GROUP BY 1,2,3,4 ORDER BY asset_id,users DESC",
}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),queries.items()))
