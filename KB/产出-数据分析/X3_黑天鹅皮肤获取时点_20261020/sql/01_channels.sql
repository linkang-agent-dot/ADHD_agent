SELECT asset_id, reason_id, reason_sub_id, count(*) n, count(distinct user_id) u, min(created_at) mn, max(created_at) mx
FROM iceberg.v1090.ods_user_asset
WHERE asset_id IN ('Item_530592','Item_530593','Item_530594') AND change_type='1'
GROUP BY 1,2,3 ORDER BY 1,2,3
