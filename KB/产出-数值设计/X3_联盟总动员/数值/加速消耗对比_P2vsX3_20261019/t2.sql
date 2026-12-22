SELECT asset_id, reason_id, count(*) n, count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) qty
FROM v1090.ods_user_asset WHERE partition_date='2026-10-15' AND asset_id LIKE 'Item_110%' AND length(asset_id)=10 AND change_type='2'
GROUP BY 1,2 ORDER BY 1
