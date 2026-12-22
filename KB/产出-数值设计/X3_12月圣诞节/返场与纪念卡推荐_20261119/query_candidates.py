import concurrent.futures
from query_data import run
Q={
 'iap_candidates':"SELECT iap_id,iap_id_name,iap_price,iap_type,note FROM iceberg.v1090.dim_iap WHERE regexp_like(iap_id_name,'糖杖|永恒誓约|月影华裳|鎏金纪年|战斧女王|初雪精灵|朔北雪刃') OR iap_id IN ('2020004','2020005','2020006','2020007','2020008','2020009') ORDER BY iap_id",
 'skin_gain_windows':"SELECT asset_id,reason_id,reason_sub_id,substr(partition_date,1,7) month,count(distinct user_id) users,count(*) events,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2025-11-01' AND '2026-11-19' AND asset_id IN ('Item_5303001','Item_5301702','Item_53036','Item_5304302','Item_5302201','Item_5305102','Item_5305202') AND change_type='1' GROUP BY 1,2,3,4 ORDER BY asset_id,month,users DESC",
 'ownership_snapshot':"SELECT asset_id,count(distinct user_id) users,max(balance) max_balance FROM iceberg.v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-11-18' AND asset_id IN ('Card_1030','Card_1017','Card_1034','Card_1043','Card_1022','Card_1051','Card_1052','HeroSkin_103001','HeroSkin_101702','HeroSkin_103402','HeroSkin_104302','HeroSkin_102201','HeroSkin_105102','HeroSkin_105202','MemorialCard_97','MemorialCard_98','MemorialCard_99','MemorialCard_100') GROUP BY 1 ORDER BY 1",
 'card_claims_dedup':"SELECT asset_id,count(distinct user_id) claimants,count(*) events,sum(try_cast(change_count AS double)) quantity FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND asset_id IN ('Item_180097','Item_180098','Item_180099','Item_180100') AND change_type='1' GROUP BY 1",
 'voyage_phase_activity':"SELECT activity_id,activity_type,reason_id,count(distinct user_id) users,min(created_at) first_at,max(created_at) last_at FROM iceberg.v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND activity_id IN ('102815','102816','102817','102818') GROUP BY 1,2,3 ORDER BY 1,3",
}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(lambda kv:run(*kv),Q.items()))
