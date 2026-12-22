SELECT asset_id, cast(date(created_at) as varchar) day, change_type, reason_id, count(*) events, count(distinct user_id) users, count(distinct server_id) servers, sum(change_count) quantity, min(created_at) first_event, max(created_at) last_event
FROM iceberg.v1090.ods_user_asset
WHERE partition_date >= '2026-09-01' AND asset_id IN ('Item_1277','Item_1278','Item_1279','Item_999998')
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4
