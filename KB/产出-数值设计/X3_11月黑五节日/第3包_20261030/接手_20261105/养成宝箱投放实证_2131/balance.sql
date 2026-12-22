WITH d AS (SELECT max(partition_date) pd FROM v1090.dl_active_user_asset_balance_d
 WHERE partition_date BETWEEN '2026-11-03' AND '2026-11-05'),
 u AS (SELECT asset_id,user_id,max(balance) n,max(partition_date) pd
 FROM v1090.dl_active_user_asset_balance_d
 WHERE partition_date=(SELECT pd FROM d)
 AND asset_id IN ('Item_4302','Item_9201004','Item_8501003','Item_165905',
 'Item_166006','Item_166002','Item_166003','Item_166004','Item_166005','Item_19003')
 AND balance>0 GROUP BY 1,2)
SELECT asset_id,max(pd) snapshot_date,count(*) holders,sum(n) quantity,
 avg(n) avg_quantity,approx_percentile(n,0.5) p50,approx_percentile(n,0.9) p90,max(n) max_quantity
FROM u GROUP BY 1 ORDER BY asset_id
