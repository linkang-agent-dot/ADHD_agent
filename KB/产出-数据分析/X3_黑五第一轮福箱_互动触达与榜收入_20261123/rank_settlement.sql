SELECT user_id,asset_id,change_count,reason_id,reason_sub_id,created_at
FROM iceberg.v1090.ods_user_asset
WHERE partition_date='2026-11-23'
AND created_at>=TIMESTAMP '2026-11-23 08:00:00'
AND reason_id='Mail' AND reason_sub_id='1000018' AND change_type='1'
AND asset_id IN ('Item_11015','Item_5304711','Item_82043','Item_82044','Item_82045')
ORDER BY user_id,created_at
