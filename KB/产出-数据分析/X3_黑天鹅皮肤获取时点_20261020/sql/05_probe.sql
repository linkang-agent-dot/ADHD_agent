SELECT reason_sub_id, count(*) n, count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) qty
FROM iceberg.v1090.ods_user_asset WHERE asset_id='Item_1067' AND partition_date>='2026-09-01' AND change_type='2' AND reason_id='lucky_wheel'
GROUP BY 1 ORDER BY 2 DESC LIMIT 30
