WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00')
SELECT 1+CAST(floor(date_diff('second',TIMESTAMP '2026-11-25 08:00:00',created_at)/86400.0) AS integer) d,
 count(DISTINCT CASE WHEN asset_id='Item_9201070' AND change_type='2' THEN server_id||'_'||user_id END) fishers,
 sum(CASE WHEN asset_id='Item_9201070' AND change_type='2' THEN try_cast(change_count AS bigint) ELSE 0 END) bait_used,
 sum(CASE WHEN asset_id='Item_9201077' AND change_type='1' THEN try_cast(change_count AS bigint) ELSE 0 END) coins
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00'
 AND server_id IN (SELECT server_id FROM s) AND reason_id='FishingGame' AND asset_id IN ('Item_9201070','Item_9201077') GROUP BY 1 ORDER BY 1
