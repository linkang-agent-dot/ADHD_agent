WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00')
SELECT cast(date(a.created_at) as varchar) day,a.asset_id,a.change_type,a.reason_id,count(DISTINCT a.user_id) users,sum(a.change_count) qty
FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
WHERE a.partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND a.asset_id IN ('Item_1278','Item_1279')
 AND a.created_at<TIMESTAMP '2026-11-30 00:00:00' GROUP BY 1,2,3,4 ORDER BY 1,2,3,4