SELECT reason_sub_id, TRY_CAST(change_count AS bigint) q, count(*) n
FROM iceberg.v1090.ods_user_asset WHERE asset_id='Item_1067' AND change_type='2' AND reason_id='lucky_wheel' AND reason_sub_id IN ('1001','1002','1011')
GROUP BY 1,2 ORDER BY 1,2
