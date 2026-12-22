SELECT user_id, server_id, created_at, event_id, reason_id, reason_sub_id, change_type, change_count, balance
FROM iceberg.v1090.ods_user_asset
WHERE partition_date>='2026-11-24' AND user_id IN ('2003684','2669473') AND asset_id='Item_1700'
ORDER BY user_id, created_at
