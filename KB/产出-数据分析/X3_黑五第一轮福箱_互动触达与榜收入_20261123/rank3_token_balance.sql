SELECT user_id,created_at,asset_id,change_type,change_count,balance,reason_id,reason_sub_id
FROM iceberg.v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-23'
AND user_id='1687265' AND asset_id='Item_1230'
ORDER BY created_at
