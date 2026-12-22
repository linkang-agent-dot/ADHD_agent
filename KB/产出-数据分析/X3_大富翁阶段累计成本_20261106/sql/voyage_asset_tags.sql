SELECT activity_id,event_start_time,attribute1,attribute5,count(*) AS events,
       min(created_at) AS first_at,max(created_at) AS last_at
FROM iceberg.v1090.ods_user_asset
WHERE partition_date='2026-10-27'
 AND asset_id IN ('Item_1057','Item_1058') AND change_type='2'
 AND reason_id='activity_voyage'
GROUP BY activity_id,event_start_time,attribute1,attribute5
ORDER BY events DESC LIMIT 15
