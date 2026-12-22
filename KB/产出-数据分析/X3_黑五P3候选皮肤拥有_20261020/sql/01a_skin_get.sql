SELECT asset_id, user_id, min(created_at) t_get, min_by(reason_id, created_at) reason
FROM iceberg.v1090.ods_user_asset
WHERE asset_id IN ('Item_5304002','Item_5304003','Item_5302802','Item_5302801','Item_530311','Item_5303201','Item_5303503')
  AND change_type='1'
GROUP BY 1,2
