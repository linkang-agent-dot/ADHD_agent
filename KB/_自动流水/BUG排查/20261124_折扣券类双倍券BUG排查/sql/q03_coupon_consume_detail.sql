SELECT created_at, server_id, user_id, asset_id, change_type, change_count, balance, reason_id, reason_sub_id, event_id
FROM iceberg.v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-24'
  AND asset_id IN ('Item_1277','Item_999998') AND change_type='2'
ORDER BY created_at
