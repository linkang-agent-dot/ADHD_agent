SELECT asset_id, count(distinct user_id) u FROM iceberg.v1090.ods_user_asset WHERE asset_id IN ('Item_5303201','Item_530311') AND change_type='1' GROUP BY 1
