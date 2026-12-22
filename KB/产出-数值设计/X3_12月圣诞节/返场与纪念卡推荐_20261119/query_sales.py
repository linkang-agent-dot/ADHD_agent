import concurrent.futures
from query_data import run
Q={
 'card_asset_keys':"SELECT asset_id,count(distinct user_id) users,max(asset_level) max_level FROM iceberg.v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-11-18' AND asset_id LIKE 'Card_%' GROUP BY 1 ORDER BY users DESC LIMIT 35",
 'skin_sales_daily':"""SELECT iap_id,partition_date,pay_status,count(distinct user_id) buyers,count(distinct order_id) orders,sum(pay_price) usd,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2025-11-01' AND '2026-11-19' AND iap_id IN ('19218','19244','19245','19246','19357','19358','19359','19360','19361','2020004','2020005','2020006','2020007','2020008','2020009','2020010','2020018','2020019','2020020','2020021','2020022','2020023','2020024') GROUP BY 1,2,3 ORDER BY partition_date,iap_id""",
 'card_direct_sales':"""SELECT iap_id,count(distinct user_id) buyers,count(distinct order_id) orders,sum(pay_price) usd,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND pay_status='1' AND iap_id IN ('2801128','2801129','2801130') GROUP BY 1 ORDER BY 1""",
 'phase_log_keys':"SELECT activity_id,activity_type,reason_id,count(distinct user_id) users FROM iceberg.v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND activity_type='28' GROUP BY 1,2,3 ORDER BY users DESC LIMIT 25",
}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),Q.items()))
