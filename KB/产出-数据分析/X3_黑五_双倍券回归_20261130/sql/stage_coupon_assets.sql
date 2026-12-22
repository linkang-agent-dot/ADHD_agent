WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00'), ast AS (SELECT a.user_id,a.server_id,a.created_at,a.change_type,a.reason_id,a.reason_sub_id,a.change_count
 FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '2026-11-21' AND '2026-12-02' AND a.asset_id='Item_3740000')
SELECT cast(date(created_at) as varchar) day,change_type,reason_id,reason_sub_id,count(*) ev,count(DISTINCT user_id) users,sum(change_count) qty
FROM ast GROUP BY 1,2,3,4 ORDER BY 1,2,3,4