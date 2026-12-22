WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00')
SELECT reason_id, change_type, CASE WHEN reason_id IN ('buy_gift','Mail','activity_reward','activity_exchange') THEN reason_sub_id ELSE '' END sub,
 count(*) n,count(DISTINCT server_id||'_'||user_id) users,sum(try_cast(change_count AS bigint)) qty
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00'
 AND server_id IN (SELECT server_id FROM s) AND asset_id='Item_9201070'
GROUP BY 1,2,3 ORDER BY qty DESC
