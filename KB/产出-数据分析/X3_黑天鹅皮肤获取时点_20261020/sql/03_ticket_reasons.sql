SELECT change_type, reason_id, count(*) n, count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) qty, min(partition_date) mn, max(partition_date) mx
FROM iceberg.v1090.ods_user_asset WHERE asset_id='Item_1067'
GROUP BY 1,2 ORDER BY 1,3 DESC
