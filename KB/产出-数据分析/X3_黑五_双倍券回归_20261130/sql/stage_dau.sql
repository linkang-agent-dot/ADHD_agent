WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00')
SELECT cast(date(l.created_at) as varchar) day,count(DISTINCT l.user_id) dau FROM iceberg.v1090.ods_user_login l JOIN srv ON l.server_id=srv.server_id
WHERE l.partition_date BETWEEN '2026-10-23' AND '2026-11-30' AND l.created_at>=TIMESTAMP '2026-10-24 08:00:00' AND l.created_at<TIMESTAMP '2026-11-30 00:00:00' GROUP BY 1 ORDER BY 1